"""Pure-Python converter for Anu-family Telugu legacy fonts (``Priyaanka`` et al.).

Data tables live in ``indic_transliteration/font_converter/data/anu_telugu.toml``.

PROVENANCE
----------
Seed table: the validated Unicode -> Anu7 byte table embedded in
https://www.sakithewanderer.com/assets/telugu-unicode-converter.js
(``VOWELS`` / ``CONSONANTS{base,matras}`` / ``EXTENSIONS`` /
``SPECIAL_LIGATURES`` / ``TRIPLE_RA_PREFIX`` / ``NO_COMPACT_VATTU``;
``Priyaanka`` uses the default (non-ra-reversed) profile, i.e. ra-vattu
extension bytes PRECEDE their base: ``[231, base]`` = base + virama + ra).

Every entry was verified empirically against the embedded Type1 fonts of
``telugu-srinivasacharya.pdf`` (PageMaker 7.0; ``Priyaanka``,
``PriyaankaBold``, ``AnupamaMedium``, ``AnupamaExtraBold``,
``Pudukottai``, ``GowthamiThin``) by decoding 793873 bytes of extracted
text and scoring the normalized Telugu-script runs against Drive-OCR
reference text (used ONLY as a check reference, never as content):

* ``U+0C17`` GA second byte ``163 -> 183`` (base, ``-u``, ``-uu`` forms).
  The seed ``[62,163]`` never occurs in the book; ``[62,183]`` occurs
  6113x (e.g. the running head ``...sangrahamu``). KA keeps 163.
* Byte ``143`` = vowel sign VOCALIC R (``U+0C43``); attaches to the
  pending cluster (also after vattus, e.g. ``str`` clusters).
* Byte ``237`` = vowel sign AI (``U+0C48``) AFTER a vattu (post-vattu
  ai-stroke); replaces a visual-carrier ``e``/``ee`` on the host base
  (e.g. ``de`` + va-vattu + 237 = ``dvai``). Plain-base ai stays fused
  in the seed tokens (``...213``).
* Byte ``252`` = subscript SSA (virama + SSA) used ONLY after RA (the
  font keeps a dedicated rsa conjunct); seed ``EXT_SSA`` (140) is used
  elsewhere. Both decode identically; the host matra rides to the end.
* Byte ``108`` = syllable ``SRI`` (sa + virama + ra + ii) ligature.
* Byte ``39`` (apostrophe position) = VISARGA (``U+0C03``).
* Bytes ``187``/``181`` = low/high SINGLE quotes (U+201A/U+2019; rendered
  shapes verified from the embedded PriyaankaBold CFF: ``/ordfeminine``
  low-comma, ``/mu`` high-comma). Always doubled in the byte stream (the
  compositor types the single-quote key twice for doubles).
* Byte ``246`` = danda U+0964 (``246 246`` renders as double danda).
* Byte ``96`` = hyphen (rendered shape verified: ``/grave`` short bar).
* Byte ``209`` (em-dash position) = em-dash (clause-final punctuation).

Pudukottai sorts-font mappings (single-glyph spans; verified positionally):
* Byte ``99`` = AVAGRAHA (``U+0C3D``). The embedded Pudukottai subset
  contains only glyphs ``c``/``w``. 144/146 book occurrences sit at valid
  Sanskrit elision sites (``so'yam``, ``pranavo'pi``, ``taya'vasthita``);
  the rendered S-curl matches DTP avagraha style. Two loose uses
  (compound boundary, pre-citation) reproduce the print as-is.
* Byte ``119`` = LLLA (``U+0C34``, Tamil za). Single occurrence: the Tamil
  quote "tiruvAymoziki" (mo + w + i-stroke + ki); Anu7 has no LLLA base
  (no U+0C34 entry) and renders Tamil ra with EXT_RRA, so the compositor
  sorts in Pudukottai-w for za. Reference OCR misreads it as rra.
* Byte ``236`` = short-i stroke (``U+0C3F``) as a standalone fallback.
  It is fused inside seed tokens (ka/Na-type ``...236`` forms, always
  consumed by longest match); standalone uses are sorts-font companions
  (mo + za + i-stroke) or split clusters.

GAPS (seed table has no entry; unattested in the validation book, bytes
pass through as the extracted char): independent NGA/NYA/RRA bases
(U+0C19/0C1E/0C31), independent VOCALIC R/RR/L, dependent VOCALIC RR
(U+0C44), candrabindu, Telugu digits, nukta.

PDF text of these fonts extracts as MacRoman (explicit ``/ToUnicode``
for ``PriyaankaBold``/``AnupamaMedium``, MacRoman-Encoding fallback for
the rest), so legacy byte N <-> extracted ``chr(N).encode('mac_roman')``
(with ``0xDB <-> U+00A4`` and ``0xBD <-> U+2126`` predating modern
MacRoman). ASCII bytes (digits, punctuation, spaces) pass through, so
page numbers and ``(6.4.22)``-style citations survive decoding.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  load_font_data,
  matches_font_family,
)

_DATA = load_font_data("anu_telugu")

ANU_TELUGU_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])

VIRAMA = "\u0c4d"
_RA = 3120

# bytes-tuple -> ("vowel", cp) | ("base", cons, matra|None|"virama")
_BASE_TOKENS: Dict[Tuple[int, ...], tuple] = {}
for _cp, _entry in _DATA["consonants"].items():
  _cp = int(_cp)
  _BASE_TOKENS[tuple(_entry["base"])] = ("base", _cp, None)
  for _mcp, _b in _entry.items():
    if _mcp == "base":
      continue
    _mcp = int(_mcp)
    _BASE_TOKENS[tuple(_b)] = ("base", _cp, "virama" if _mcp == 3149 else _mcp)
for _cp, _b in _DATA["vowels"].items():
  _BASE_TOKENS.setdefault(tuple(_b), ("vowel", int(_cp)))

_EXT_TOKENS: Dict[Tuple[int, ...], int] = {
  tuple(_b): int(_cp) for _cp, _b in _DATA["extensions"].items()
}
_NO_COMPACT: Dict[Tuple[int, ...], int] = {}
for _cp in _DATA["no_compact_vattu"]:
  _entry = _DATA["consonants"][str(_cp)]
  _NO_COMPACT[tuple(_entry["base"])] = int(_cp)

_SPECIALS: Tuple[Tuple[Tuple[int, ...], str], ...] = tuple(
  sorted(
    ((tuple(_s["bytes"]), _s["text"]) for _s in _DATA["specials"]),
    key=lambda _p: len(_p[0]),
    reverse=True,
  )
)
_TRIPLE_PREFIX: Tuple[int, ...] = tuple(_DATA["triple_ra_prefix"])
_RA_VATTU: Tuple[int, ...] = tuple(_DATA["extensions"][str(_RA)])
_FINALIZERS: Dict[int, dict] = {int(_k): _v for _k, _v in _DATA["finalizers"].items()}
_SINGLES: Dict[int, str] = {int(_k): _v for _k, _v in _DATA["singles"].items()}

_E_CARRIERS = frozenset((0x0C46, 0x0C47))  # e / ee replaced by post-vattu ai

# Load-time invariants the greedy tokenizer relies on (proven against the
# seed table + empirical fixes; fail fast on table edits):
# - vowel singles never collide with base tokens (checked via setdefault);
# - ra-vattu / triple-prefix / finalizer / standalone-only single bytes
#   never open a base or vattu token (so they are unambiguous at cluster
#   starts). Bytes 99/119 are excluded: they start multi-byte tokens and
#   are safe only through longest-match-first ordering.
_STANDALONE_ONLY = frozenset(
  # 231 excluded: it IS the single-byte ra-vattu token, but the decoder's
  # preposed-ra branch runs before generic vattu handling, so no ambiguity.
  [108, 39, 187, 181, 246, 96, 209, 236, 129, 143, 237, 252]
  + [b for b in _SINGLES if b not in (99, 119)]
)
for _b in _STANDALONE_ONLY:
  for _tok in list(_BASE_TOKENS) + list(_EXT_TOKENS):
    assert not _tok or _tok[0] != _b, f"byte {_b} opens token {list(_tok)}"
for _b, _v in _DATA["vowels"].items():
  assert _BASE_TOKENS[tuple(_v)][0] == "vowel", f"vowel {_b} shadowed"


def _char_to_byte(ch: str) -> Optional[int]:
  if ch == "\u00a4":
    # Pre-1998 Mac OS 8.0 mapped byte 0xDB to /currency.
    return 0xDB
  if ch == "\u2126":
    # PDF ToUnicode uses U+2126 OHM SIGN where modern MacRoman has U+03A9.
    return 0xBD
  try:
    raw = ch.encode("mac_roman")
  except Exception:
    return None
  return raw[0] if len(raw) == 1 else None


def _longest(mapping: Dict[Tuple[int, ...], object], data: List[int], i: int, longest: int):
  for size in range(longest, 0, -1):
    key = tuple(data[i:i + size])
    if key in mapping:
      return key, size
  return None, 0


def _render_cluster(conss: List[int], matra) -> str:
  out = chr(conss[0])
  for cons in conss[1:]:
    out += VIRAMA + chr(cons)
  if matra == "virama":
    out += VIRAMA
  elif matra is not None:
    out += chr(matra)
  return out


def _decode_bytes(data: List[Optional[int]], chars: List[str]) -> str:
  """Decode a byte run (``None`` entries pass their char through)."""
  out: List[str] = []
  pending: Optional[List] = None  # [conss, matra]

  def emit_pending():
    nonlocal pending
    if pending is not None:
      out.append(_render_cluster(pending[0], pending[1]))
      pending = None

  ints = [b if b is not None else -1 for b in data]
  i, n = 0, len(ints)
  while i < n:
    b = ints[i]
    if b < 0:
      emit_pending()
      out.append(chars[i])
      i += 1
      continue
    # Visual-order specials (kssaa, kssma), longest first.
    matched = False
    for sbytes, stext in _SPECIALS:
      size = len(sbytes)
      if tuple(ints[i:i + size]) == sbytes:
        emit_pending()
        out.append(stext)
        i += size
        matched = True
        break
    if matched:
      continue
    if b == _TRIPLE_PREFIX[0]:
      key, size = _longest(_BASE_TOKENS, ints, i + 1, 4)
      if key is not None and _BASE_TOKENS[key][0] == "base":
        _, cons, matra = _BASE_TOKENS[key]
        ekey, esize = _longest(_EXT_TOKENS, ints, i + 1 + size, 2)
        if ekey is not None:
          emit_pending()
          mid = _EXT_TOKENS[ekey]
          cluster = _render_cluster([cons, mid, _RA], matra)
          out.append(cluster)
          i += 1 + size + esize
          continue
      emit_pending()
      out.append(VIRAMA + chr(_RA))
      i += 1
      continue
    if (b,) == _RA_VATTU[:1] and tuple(ints[i:i + len(_RA_VATTU)]) == _RA_VATTU:
      # Preposed ra-vattu (default Anu profile): always starts a cluster.
      key, size = _longest(_BASE_TOKENS, ints, i + len(_RA_VATTU), 4)
      if key is not None and _BASE_TOKENS[key][0] == "base":
        _, cons, matra = _BASE_TOKENS[key]
        emit_pending()
        out.append(_render_cluster([cons, _RA], matra))
        i += len(_RA_VATTU) + size
        continue
      ekey, esize = _longest(_EXT_TOKENS, ints, i + len(_RA_VATTU), 2)
      if ekey is not None:
        # Compact typing shortcut: ra-sign + subscript (e.g. sarvajna
        # keyed as sa + [231, va-vattu] + jna) reads ra + virama + X.
        emit_pending()
        out.append(_render_cluster([_RA, _EXT_TOKENS[ekey]], None))
        i += len(_RA_VATTU) + esize
        continue
      emit_pending()
      out.append(VIRAMA + chr(_RA))
      i += len(_RA_VATTU)
      continue
    key, size = _longest(_BASE_TOKENS, ints, i, 4)
    if key is not None:
      kind = _BASE_TOKENS[key][0]
      if kind == "vowel":
        emit_pending()
        out.append(chr(_BASE_TOKENS[key][1]))
        i += size
        continue
      _, cons, matra = _BASE_TOKENS[key]
      if pending is not None and key in _NO_COMPACT and matra is None and pending[1] is None:
        # Jha/ddha vattu keeps its base glyph; the matra rides the host.
        # (A matra'd host means separate syllables, e.g. da + vocalic-r
        # followed by full ddha = "drdha", not a conjunct.)
        pending[0].append(cons)
        i += size
        continue
      emit_pending()
      pending = [[cons], matra]
      i += size
      continue
    ekey, esize = _longest(_EXT_TOKENS, ints, i, 2)
    if ekey is not None:
      if ekey == (118,):
        # NGA doubles as a single-byte base (Anu7 has no other nga form).
        # It continues an open cluster as a vattu ("vnka", "gangaa",
        # e-carrier clusters awaiting ai), but starts a new syllable after
        # an explicit vowel ("sarvaa" + "ngga") or with no pending cluster.
        if pending is not None and (pending[1] is None or pending[1] in _E_CARRIERS):
          pending[0].append(3097)
        else:
          emit_pending()
          pending = [[3097], None]
        i += esize
        continue
      if pending is not None:
        pending[0].append(_EXT_TOKENS[ekey])
      else:
        out.append(VIRAMA + chr(_EXT_TOKENS[ekey]))
      i += esize
      continue
    if b == 161:
      # Standalone virama stroke (fused pollu forms exist for most bases,
      # but nga-class bases can only close explicitly, e.g. sarvaanga).
      if pending is not None and pending[1] is None:
        pending[1] = "virama"
      else:
        emit_pending()
        out.append(VIRAMA)
      i += 1
      continue
    role = _FINALIZERS.get(b, {}).get("role") if b in _FINALIZERS else None
    if role == "ssa-vattu":
      if pending is not None:
        pending[0].append(0x0C37)
      else:
        out.append(VIRAMA + "\u0c37")
      i += 1
      continue
    if role == "cluster-matra":
      if pending is not None and pending[1] is None:
        pending[1] = 0x0C43
      else:
        emit_pending()
        out.append("\u0c43")
      i += 1
      continue
    if role == "cluster-matra-ai":
      if pending is not None and (pending[1] is None or pending[1] in _E_CARRIERS):
        pending[1] = 0x0C48
      else:
        emit_pending()
        out.append("\u0c48")
      i += 1
      continue
    if b in _SINGLES:
      emit_pending()
      out.append(_SINGLES[b])
      i += 1
      continue
    if b < 128:
      emit_pending()
      out.append(chr(b))
      i += 1
      continue
    emit_pending()
    out.append(chars[i])
    i += 1
  emit_pending()
  return "".join(out)


def decode_anu_telugu(text: str) -> str:
  """Convert an Anu-family Telugu legacy string (MacRoman-decoded) to Unicode."""
  if not text:
    return text
  data: List[Optional[int]] = []
  chars: List[str] = []
  runs: List[str] = []
  for ch in text:
    byte = _char_to_byte(ch)
    if byte is None:
      if data:
        runs.append(_decode_bytes(data, chars))
        data = []
        chars = []
      runs.append(ch)
    else:
      data.append(byte)
      chars.append(ch)
  if data:
    runs.append(_decode_bytes(data, chars))
  return "".join(runs)


class AnuTeluguConverter(Converter):
  """Converter for Anu-family Telugu legacy fonts (``Priyaanka`` et al.)."""

  def convert(self, text: str) -> str:
    return decode_anu_telugu(text)


def is_anu_telugu_font(font_name: str) -> bool:
  """Return True for Anu-family Telugu font names (subset prefix ignored)."""
  return matches_font_family(font_name, ANU_TELUGU_FONT_FAMILIES)
