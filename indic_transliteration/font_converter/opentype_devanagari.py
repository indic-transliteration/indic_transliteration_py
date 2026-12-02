"""Decode OpenType Devanagari PUA / visual-order presentation glyphs to logical Unicode.

Useful for PDFs printed via pdfFactory Pro, Word/Uniscribe, Acrobat Distiller, or
XeTeX using OpenType Devanagari fonts (such as ``Sanskrit2003.ttf``) whose shaped
presentation glyphs are emitted as Private Use Area (PUA) codepoints and visual-order
marks (pre-base ``ि``, post-cluster ``rphf`` repha, ``blwf`` rakar/vattu).

``fontTools`` is imported lazily inside :func:`build_opentype_devanagari_pua_map`
so this module can be imported cleanly without optional extras.
"""

from __future__ import annotations

import functools
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from indic_transliteration.font_converter import Converter

# Internal sentinels used during Devanagari GSUB inversion & visual reordering.
_REPH_SENTINEL = "\ue000"
_VATTU_SENTINEL = "\ue001"

# Devanagari character classes for visual-to-logical reordering.
_DEVA_CONS = r"[\u0915-\u0939\u0958-\u095f]\u093c?"
_DEVA_CLUSTER = rf"(?:{_DEVA_CONS}\u094d)*{_DEVA_CONS}"
_DEVA_MATRAS = r"[\u093e-\u094c\u0962\u0963]"

_RE_IMATRA_ANY = re.compile(
  rf"\u093f(?P<reph>{_REPH_SENTINEL})?(?P<mark>[\u0901\u0902])?(?P<cluster>{_DEVA_CLUSTER})"
)
_RE_REPH = re.compile(rf"({_DEVA_CLUSTER}(?:\u094d|{_DEVA_MATRAS}*)){_REPH_SENTINEL}")


def strip_subset_prefix(font_name: str) -> str:
  """Strip a 6-letter PDF subset tag like ``BCLJQA+Sanskrit2003`` -> ``Sanskrit2003``."""
  if "+" in font_name:
    prefix, rest = font_name.split("+", 1)
    if len(prefix) == 6 and prefix.isalpha():
      return rest
  return font_name


def normalize_font_family(font_name: str) -> str:
  """Normalize a PDF font name to its base family without subset tag or style suffix."""
  base = strip_subset_prefix(font_name)
  for sep in (",", "-", "_"):
    if sep in base:
      head, tail = base.split(sep, 1)
      if any(s in tail.lower() for s in ("bold", "italic", "regular", "oblique", "mt", "ps")):
        base = head
  return base.strip()


def _default_font_search_dirs() -> List[Path]:
  dirs = [
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path.home() / ".local/share/fonts",
    Path.home() / ".fonts",
  ]
  return [d for d in dirs if d.is_dir()]


@functools.lru_cache(maxsize=64)
def find_system_font(
  font_name: str,
  extra_dirs: Tuple[str, ...] = (),
) -> Optional[str]:
  """Locate a ``.ttf``/``.otf`` file on disk matching a font name."""
  target = re.sub(r"[^a-z0-9]", "", normalize_font_family(font_name).lower())
  if not target:
    return None
  search_dirs = [Path(d) for d in extra_dirs if Path(d).is_dir()] + _default_font_search_dirs()
  exact_match = None
  partial_match = None
  for root in search_dirs:
    for dirpath, _, filenames in os.walk(root):
      for fname in filenames:
        if not fname.lower().endswith((".ttf", ".otf")):
          continue
        stem = re.sub(r"[^a-z0-9]", "", Path(fname).stem.lower())
        if stem == target:
          exact_match = os.path.join(dirpath, fname)
          break
        if target in stem and partial_match is None:
          partial_match = os.path.join(dirpath, fname)
      if exact_match:
        break
    if exact_match:
      break
  return exact_match or partial_match


def flattened_glyf_signature(tt, glyph_name: str) -> Optional[Tuple]:
  """Return a deterministic flattened vector-outline signature for a TrueType glyph.

  Flattens composite glyphs via ``getCoordinates(glyf)`` so subsetted PDF TrueType
  fonts (whose ``name``/``GSUB`` tables were stripped and renamed e.g. ``TT2F6t00``)
  can be matched bit-for-bit against an installed reference OpenType font.
  Returns ``None`` for empty glyphs (such as space).
  """
  if "glyf" not in tt:
    return None
  glyf = tt["glyf"]
  if glyph_name not in glyf:
    return None
  glyph = glyf[glyph_name]
  if glyph.numberOfContours == 0:
    return None
  coords, end_pts, _ = glyph.getCoordinates(glyf)
  return (tuple(end_pts), tuple((int(round(x)), int(round(y))) for x, y in coords))


def _collect_absorbed_mark_lookups(gsub) -> Dict[int, str]:
  """Detect ``SingleSubst`` helper lookups invoked alongside a mark-deletion lookup.

  Windows OpenType Devanāgarī fonts (such as ``Arial Unicode MS``) implement
  ``ि`` + ``ं``/``ँ``/``र्``/``र्ं`` ligatures via a ``ContextSubst`` (type 5) or
  ``ChainContextSubst`` (type 6) rule that (a) replaces pre-base ``ि`` via a
  ``SingleSubst`` lookup ``L_sub`` and (b) deletes the trailing mark glyph via a
  ``MultipleSubst`` (type 2) lookup ``L_del`` mapping the mark glyph to ``[]``.
  Returns ``{L_sub_index: deleted_mark_glyph_name}``.
  """
  lookups = gsub.LookupList.Lookup
  delete_lookups: Dict[int, set] = {}
  for li, lkp in enumerate(lookups):
    ltype = lkp.LookupType
    deleted = set()
    for raw_st in lkp.SubTable:
      st = raw_st.ExtSubTable if ltype == 7 else raw_st
      eff_type = st.LookupType if ltype == 7 else ltype
      if eff_type == 2:  # MultipleSubst
        for src, dsts in st.mapping.items():
          if not dsts:
            deleted.add(src)
    if deleted:
      delete_lookups[li] = deleted

  if not delete_lookups:
    return {}

  absorbed: Dict[int, str] = {}
  for lkp in lookups:
    ltype = lkp.LookupType
    for raw_st in lkp.SubTable:
      st = raw_st.ExtSubTable if ltype == 7 else raw_st
      eff_type = st.LookupType if ltype == 7 else ltype
      if eff_type not in (5, 6):
        continue
      fmt = getattr(st, "Format", None)
      if fmt == 1:
        cov = list(getattr(getattr(st, "Coverage", None), "glyphs", []))
        rsets = getattr(st, "SubRuleSet", None) or getattr(st, "ChainSubRuleSet", []) or []
        for first_g, rset in zip(cov, rsets):
          if not rset:
            continue
          rules = getattr(rset, "SubRule", None) or getattr(rset, "ChainSubRule", []) or []
          for rule in rules:
            seq_glyphs = [[first_g]] + [[g] for g in (getattr(rule, "Input", None) or [])]
            _record_absorbed_pair(rule.SubstLookupRecord, seq_glyphs, delete_lookups, absorbed)
      elif fmt == 2:
        cd = getattr(st, "ClassDef", None) or getattr(st, "InputClassDef", None)
        c2g: Dict[int, List[str]] = {}
        if cd:
          for g, c in cd.classDefs.items():
            c2g.setdefault(c, []).append(g)
        rsets = getattr(st, "SubClassSet", None) or getattr(st, "ChainSubClassSet", []) or []
        for ci, rset in enumerate(rsets):
          if not rset:
            continue
          rules = getattr(rset, "SubClassRule", None) or getattr(rset, "ChainSubClassRule", []) or []
          for rule in rules:
            cls_seq = [ci] + list(getattr(rule, "Class", None) or getattr(rule, "Input", None) or [])
            seq_glyphs = [c2g.get(c, []) for c in cls_seq]
            _record_absorbed_pair(rule.SubstLookupRecord, seq_glyphs, delete_lookups, absorbed)
      elif fmt == 3:
        covs = getattr(st, "Coverage", None) or getattr(st, "InputCoverage", None) or []
        if not isinstance(covs, list):
          covs = [covs]
        seq_glyphs = [list(c.glyphs) for c in covs]
        _record_absorbed_pair(getattr(st, "SubstLookupRecord", []), seq_glyphs, delete_lookups, absorbed)
  return absorbed


def _record_absorbed_pair(
  recs,
  seq_glyphs: List[List[str]],
  delete_lookups: Dict[int, set],
  absorbed: Dict[int, str],
) -> None:
  if not recs or len(recs) < 2:
    return
  del_marks = []
  sub_lookups = []
  for r in recs:
    li = r.LookupListIndex
    pos = r.SequenceIndex
    if li in delete_lookups:
      if 0 <= pos < len(seq_glyphs):
        matched = [g for g in seq_glyphs[pos] if g in delete_lookups[li]]
        if len(matched) == 1:
          del_marks.append((pos, matched[0]))
    else:
      sub_lookups.append((pos, li))
  if len(sub_lookups) == 1 and len(del_marks) == 1:
    sub_pos, sub_li = sub_lookups[0]
    del_pos, mark_g = del_marks[0]
    if del_pos > sub_pos and sub_li not in absorbed:
      absorbed[sub_li] = mark_g


def _build_gsub_glyph_to_unicode(
  tt,
  extra_gid_map: Optional[Dict[int, str]] = None,
) -> Dict[str, str]:
  """Invert an OpenType Devanagari ``TTFont``'s ``cmap`` + ``GSUB`` tables.

  Handles both direct lookups and ``LookupType == 7`` (``ExtensionSubst``, used
  by pan-Indic fonts such as ``Nirmala UI``), interpolates subsetted single-slot
  Devanāgarī ``cmap`` gaps (e.g. ``ञ`` stripped when only used inside ``ज्ञ``/``ञ्च``),
  and optionally merges ``extra_gid_map`` pooled from sibling PDF font subsets.
  """
  cmap = tt.getBestCmap() or {}
  gorder = tt.getGlyphOrder()
  g2u: Dict[str, str] = {}
  for cp, gn in cmap.items():
    if 0xE000 <= cp <= 0xF8FF:
      continue
    if gn not in g2u or (0x0900 <= cp <= 0x097F):
      g2u[gn] = chr(cp)

  if extra_gid_map:
    for gid, ch in extra_gid_map.items():
      if 0 <= gid < len(gorder) and gorder[gid] not in g2u:
        g2u[gorder[gid]] = ch

  # Recover base Devanagari characters (U+0905..U+0939) stripped from a PDF
  # subset's cmap when they sit strictly between contiguous GID neighbors
  # (e.g. gid(झ)=k-1 and gid(ट)=k+1 => gid(k)=ञ).
  gid_to_cp: Dict[int, int] = {}
  for gid, gn in enumerate(gorder):
    val = g2u.get(gn)
    if val and len(val) == 1:
      cp = ord(val)
      if 0x0904 <= cp <= 0x093A:
        gid_to_cp[gid] = cp
  for gid in range(1, len(gorder) - 1):
    gn = gorder[gid]
    if gn in g2u:
      continue
    prev_cp = gid_to_cp.get(gid - 1)
    next_cp = gid_to_cp.get(gid + 1)
    if prev_cp is not None and next_cp is not None and next_cp - prev_cp == 2:
      g2u[gn] = chr(prev_cp + 1)

  if "GSUB" in tt:
    gsub = tt["GSUB"].table
    lkp_feats: Dict[int, set] = {}
    if gsub.ScriptList and gsub.FeatureList:
      for sr in gsub.ScriptList.ScriptRecord:
        if sr.ScriptTag in ("dev2", "deva"):
          lang_systems = [sr.Script.DefaultLangSys] + [
            lr.LangSys for lr in sr.Script.LangSysRecord
          ]
          for ls in lang_systems:
            if ls is None:
              continue
            for fi in ls.FeatureIndex:
              fr = gsub.FeatureList.FeatureRecord[fi]
              for idx in fr.Feature.LookupListIndex:
                lkp_feats.setdefault(idx, set()).add(fr.FeatureTag)
    if not lkp_feats and gsub.FeatureList:
      for fr in gsub.FeatureList.FeatureRecord:
        for idx in fr.Feature.LookupListIndex:
          lkp_feats.setdefault(idx, set()).add(fr.FeatureTag)

    absorbed_marks = _collect_absorbed_mark_lookups(gsub)

    for _ in range(12):
      changed = 0
      for idx, lkp in enumerate(gsub.LookupList.Lookup):
        feats = lkp_feats.get(idx, set())
        ltype = lkp.LookupType
        absorbed_mark_g = absorbed_marks.get(idx)
        for raw_st in lkp.SubTable:
          st = raw_st.ExtSubTable if ltype == 7 else raw_st
          eff_type = st.LookupType if ltype == 7 else ltype
          if eff_type == 4:  # LigatureSubst
            for first, ligs in st.ligatures.items():
              for lig in ligs:
                dst = lig.LigGlyph
                if dst in g2u:
                  continue
                first_u = g2u.get(first)
                if "rphf" in feats and first_u in ("र", "\u094d"):
                  g2u[dst] = _REPH_SENTINEL
                  changed += 1
                  continue
                if "blwf" in feats and first_u in ("र", "\u094d"):
                  g2u[dst] = _VATTU_SENTINEL
                  changed += 1
                  continue
                seq = [first] + list(lig.Component)
                if all(g in g2u for g in seq):
                  parts = [g2u[g] for g in seq]
                  if _VATTU_SENTINEL in parts:
                    res = ""
                    for p in parts:
                      if p == _VATTU_SENTINEL:
                        res += "र\u094d" if res.endswith("\u094d") else "\u094dर"
                      else:
                        res += p
                    g2u[dst] = res
                  else:
                    g2u[dst] = "".join(parts)
                  changed += 1
          elif eff_type == 1:  # SingleSubst
            if absorbed_mark_g is not None:
              if absorbed_mark_g not in g2u:
                continue
              mark_u = g2u[absorbed_mark_g]
              for src, dst in st.mapping.items():
                if dst not in g2u and src in g2u:
                  combined = g2u[src] + mark_u
                  # Normalize sentinel order so _REPH_SENTINEL precedes anusvara/candrabindu after ि
                  if "\u093f" in combined and _REPH_SENTINEL in combined:
                    combined = re.sub(
                      rf"([\u0901\u0902]){_REPH_SENTINEL}",
                      rf"{_REPH_SENTINEL}\1",
                      combined,
                    )
                  g2u[dst] = combined
                  changed += 1
            else:
              for src, dst in st.mapping.items():
                if dst not in g2u and src in g2u:
                  g2u[dst] = g2u[src]
                  changed += 1
      if not changed:
        break
  return g2u


def build_opentype_devanagari_gid_map(
  tt_or_path,
  extra_gid_map: Optional[Dict[int, str]] = None,
) -> Dict[int, str]:
  """Build a ``{gid: logical_unicode_or_sentinel}`` map from a ``TTFont`` or path.

  Useful for ``Type0 /Identity-H`` PDF subsets (such as Microsoft ``Nirmala UI``)
  whose ``/ToUnicode`` CMap is corrupted while the embedded TrueType ``cmap`` and
  ``GSUB`` tables remain intact.
  """
  from fontTools.ttLib import TTFont

  tt = tt_or_path if isinstance(tt_or_path, TTFont) else TTFont(tt_or_path)
  g2u = _build_gsub_glyph_to_unicode(tt, extra_gid_map=extra_gid_map)
  return {
    gid: g2u[gn]
    for gid, gn in enumerate(tt.getGlyphOrder())
    if gn in g2u
  }


def build_opentype_devanagari_glyph_map(font_path: str) -> Tuple[Dict[str, str], Dict[Tuple, str]]:
  """Build ``(glyph_name -> unicode, flat_glyf_outline -> unicode)`` maps for a font.

  Useful for decoding anonymized Adobe Distiller / Word PDF TrueType subsets
  (e.g. ``RFBWYX+TT2F6t00`` from ``Sanskrit2003.ttf``) whose ``ToUnicode`` CMaps
  were omitted or mangled while preserving the original vector outlines.
  """
  from fontTools.ttLib import TTFont

  tt = TTFont(font_path)
  g2u = _build_gsub_glyph_to_unicode(tt)
  sig2u: Dict[Tuple, str] = {}
  for gn in tt.getGlyphOrder():
    if gn in g2u:
      sig = flattened_glyf_signature(tt, gn)
      if sig is not None and sig not in sig2u:
        sig2u[sig] = g2u[gn]
  return g2u, sig2u


def build_opentype_devanagari_pua_map(font_path: str) -> Dict[str, str]:
  """Invert an OpenType Devanagari font's ``GSUB`` table to map PUA chars -> Unicode.

  Reads the font's ``cmap`` and ``GSUB`` tables (via ``fontTools``) and resolves
  ``nukt``, ``akhn``, ``rphf``, ``blwf``, ``half``, ``vatu``, ``pres``, ``blws``,
  ``abvs``, ``psts``, and ``SingleSubst`` lookups to produce a character mapping
  ``{pua_char: logical_devanagari_or_sentinel}`` suitable for
  :func:`decode_devanagari_visual`.
  """
  from fontTools.ttLib import TTFont

  tt = TTFont(font_path)
  cmap = tt.getBestCmap() or {}
  g2u = _build_gsub_glyph_to_unicode(tt)

  return {
    chr(cp): g2u[gn]
    for cp, gn in cmap.items()
    if 0xE000 <= cp <= 0xF8FF and gn in g2u
  }


def decode_devanagari_visual(text: str, pua_map: Optional[Dict[str, str]] = None) -> str:
  """Decode PUA Devanagari glyphs and reorder visual marks to logical Unicode."""
  if pua_map:
    text = text.translate(str.maketrans(pua_map))
  if _VATTU_SENTINEL in text:
    text = text.replace(_VATTU_SENTINEL, "\u094dर")

  # Single-pass reordering of pre-base i-matra (including combined rzi/ziM/rziM)
  # so an already-reordered ि is never matched again against the next syllable.
  if "\u093f" in text:
    def _reorder_imatra(m: re.Match) -> str:
      prefix = "र\u094d" if m.group("reph") else ""
      mark = m.group("mark") or ""
      return f"{prefix}{m.group('cluster')}\u093f{mark}"

    text = _RE_IMATRA_ANY.sub(_reorder_imatra, text)

  if _REPH_SENTINEL in text:
    text = _RE_REPH.sub("र\u094d\\1", text)

  return text


# Microsoft Arial Unicode MS Devanagari shaped-ligature GIDs (0x1B43..0x1CF6) emitted
# as Balinese/Lepcha/Ol-Chiki/Vedic Unicode chars when PDF ToUnicode CMaps omit CIDs.
ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP: Dict[str, str] = {
  # Half-consonants and core conjuncts (0x1B43..0x1B6F)
  "\u1b43": "क्ष",
  "\u1b4d": "क्",
  "\u1b4e": "ख्",
  "\u1b52": "च्",
  "\u1b53": "छ्",
  "\u1b54": "ज्",
  "\u1b56": "ञ्",
  "\u1b57": "ट्",
  "\u1b59": "ड्",
  "\u1b5b": "ण्",
  "\u1b5c": "त्",
  "\u1b5e": "द्",
  "\u1b5f": "ध्",
  "\u1b63": "ब्",
  "\u1b64": "भ्",
  "\u1b66": "य्",
  "\u1b68": "ल्",
  "\u1b6b": "श्",
  "\u1b6c": "ष्",
  "\u1b6f": "क्ष्",
  # Rakar (-ra) ligatures (0x1B93..0x1BB3)
  "\u1b93": "क्र",
  "\u1b95": "ग्र",
  "\u1b96": "घ्र",
  "\u1b99": "छ्र",
  "\u1ba2": "त्र",
  "\u1ba4": "द्र",
  "\u1ba7": "प्र",
  "\u1ba9": "ब्र",
  "\u1bab": "म्र",
  "\u1bb0": "श्र",
  "\u1bb2": "स्र",
  "\u1bb3": "ह्र",
  # Shaped ligatures, matra+reph combinations, and matra variants (0x1C2B..0x1CF6)
  "\u1c2b": "छ्रू",
  "\u1c5f": "हु",
  "\u1c61": "हृ",
  "\u1c67": "रु",
  "\u1c68": "रू",
  "\u1c6b": "त्त",
  "\u1c6c": "त्त्",
  "\u1c6d": "ीं",
  "\u1c6e": "ी" + _REPH_SENTINEL,
  "\u1c77": "े" + _REPH_SENTINEL,
  "\u1c79": "ैं",
  "\u1c7a": "ै" + _REPH_SENTINEL,
  "\u1c80": "ो" + _REPH_SENTINEL,
  "\u1c83": "ो" + _REPH_SENTINEL,
  "\u1c86": "ौ" + _REPH_SENTINEL,
  "\u1c88": _REPH_SENTINEL + "ं",
  "\u1c90": "ॐ",
  "\u1ca4": "क्व",
  "\u1ca5": "क्क",
  "\u1ca6": "क्त",
  "\u1ca8": "ग्न",
  "\u1cac": "च्च",
  "\u1caf": "ज्ज",
  "\u1cb1": "ञ्च",
  "\u1cc0": "त्न",
  "\u1cc3": "द्घ",
  "\u1cc4": "द्ग",
  "\u1cc7": "द्व",
  "\u1cc8": "द्व्य",
  "\u1cca": "द्भ",
  "\u1ccc": "द्भ्य",
  "\u1ccd": "द्ध",
  "\u1cce": "द्भ्",
  "\u1ccf": "द्द्व",
  "\u1cd1": "द्म",
  "\u1cd2": "द्य",
  "\u1cd6": "न्न",
  "\u1cd9": "प्त",
  "\u1cdc": "म्न",
  "\u1cde": "व्य",
  "\u1cdf": "श्च",
  "\u1ce1": "श्व",
  "\u1ce3": "श्ल",
  "\u1ce5": "ष्ट",
  "\u1ce7": "ष्ठ",
  "\u1ce9": "स्न",
  "\u1ceb": "स्त्र",
  "\u1cec": "ह्म",
  "\u1ced": "ह्य",
  "\u1cef": "\u093f",
  "\u1cf0": "\u093f",
  "\u1cf1": "\u0940",
  "\u1cf2": "\u093f",
  "\u1cf6": "\u093f" + _REPH_SENTINEL,
}


def decode_arial_unicode_devanagari(text: str) -> str:
  """Decode ``ArialUnicodeMS`` PDF-extracted Devanagari with unmapped ``0x1B43..0x1CF6`` GIDs."""
  if not text:
    return text
  return decode_devanagari_visual(text, ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP)


class OpenTypeDevanagariConverter(Converter):
  """Converter for OpenType Devanagari PUA/visual-order text (e.g. ``Sanskrit2003``)."""

  def __init__(
    self,
    font_path: Optional[str] = None,
    font_name: Optional[str] = None,
    pua_map: Optional[Dict[str, str]] = None,
    extra_dirs: Tuple[str, ...] = (),
  ):
    if pua_map is not None:
      self.pua_map = dict(pua_map)
    else:
      resolved = font_path or (find_system_font(font_name, extra_dirs) if font_name else None)
      self.pua_map = build_opentype_devanagari_pua_map(resolved) if resolved else {}

  def convert(self, text: str) -> str:
    return decode_devanagari_visual(text, self.pua_map or None)
