"""OpenType Devanagari visual reordering (Rust `_core`) + `fontTools` GSUB inversion glue."""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

_REPH_SENTINEL = "\ue000"
_VATTU_SENTINEL = "\ue001"
ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP: Dict[str, str] = dict(_CONSTS["ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP"])


def strip_subset_prefix(font_name: str) -> str:
  return _core.fc_strip_subset_prefix(font_name)


def normalize_font_family(font_name: str) -> str:
  return _core.fc_normalize_font_family(font_name)


def find_system_font(
  font_name: str,
  extra_dirs: Tuple[str, ...] = (),
) -> Optional[str]:
  return _core.fc_find_system_font(font_name, list(extra_dirs))


def decode_devanagari_visual(text: str, pua_map: Optional[Dict[str, str]] = None) -> str:
  return _core.fc_decode_devanagari_visual(text, pua_map)


def decode_arial_unicode_devanagari(text: str) -> str:
  return _core.fc_decode_arial_unicode_devanagari(text)


def flattened_glyf_signature(tt, glyph_name: str) -> Optional[Tuple]:
  """Return a deterministic flattened vector-outline signature for a TrueType glyph."""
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
  lookups = gsub.LookupList.Lookup
  delete_lookups: Dict[int, set] = {}
  for li, lkp in enumerate(lookups):
    ltype = lkp.LookupType
    deleted = set()
    for raw_st in lkp.SubTable:
      st = raw_st.ExtSubTable if ltype == 7 else raw_st
      eff_type = st.LookupType if ltype == 7 else ltype
      if eff_type == 2:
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
  """Invert an OpenType Devanagari ``TTFont``'s ``cmap`` + ``GSUB`` tables."""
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
          if eff_type == 4:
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
          elif eff_type == 1:
            if absorbed_mark_g is not None:
              if absorbed_mark_g not in g2u:
                continue
              mark_u = g2u[absorbed_mark_g]
              for src, dst in st.mapping.items():
                if dst not in g2u and src in g2u:
                  combined = g2u[src] + mark_u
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
  from fontTools.ttLib import TTFont

  tt = tt_or_path if isinstance(tt_or_path, TTFont) else TTFont(tt_or_path)
  g2u = _build_gsub_glyph_to_unicode(tt, extra_gid_map=extra_gid_map)
  return {
    gid: g2u[gn]
    for gid, gn in enumerate(tt.getGlyphOrder())
    if gn in g2u
  }


def build_opentype_devanagari_glyph_map(font_path: str) -> Tuple[Dict[str, str], Dict[Tuple, str]]:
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
  from fontTools.ttLib import TTFont

  tt = TTFont(font_path)
  cmap = tt.getBestCmap() or {}
  g2u = _build_gsub_glyph_to_unicode(tt)

  return {
    chr(cp): g2u[gn]
    for cp, gn in cmap.items()
    if 0xE000 <= cp <= 0xF8FF and gn in g2u
  }


class OpenTypeDevanagariConverter(Converter):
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
