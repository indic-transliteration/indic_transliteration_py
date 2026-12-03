"""Shared TOML data loader and Devanāgarī/Tamil legacy font-conversion helpers."""

from __future__ import annotations

import functools
import re
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

try:
  import tomllib
except ImportError:  # pragma: no cover - Python < 3.11 fallback
  import toml as tomllib  # type: ignore[no-redef]

DATA_DIR = Path(__file__).resolve().parent / "data"

# Canonical PUA sentinels for legacy visual-to-logical reordering.
SENTINEL_I = "\ue010"                 # pre-base short-i (moves right over cluster)
SENTINEL_I_ANUSVARA = "\ue011"        # pre-base short-i + anusvāra
SENTINEL_I_REPHA = "\ue012"           # pre-base short-i + repha
SENTINEL_I_REPHA_ANUSVARA = "\ue013"  # pre-base short-i + repha + anusvāra
SENTINEL_REPHA = "\ue014"             # post-cluster repha (moves left before cluster)
SENTINEL_REPHA_ANUSVARA = "\ue015"    # post-cluster repha + anusvāra
SENTINEL_DOLLAR_STEM = "\ue016"       # Shree-Dev7 right-stem completion ('$')
SENTINEL_OT_REPH = "\ue000"           # OpenType Devanagari reph sentinel
SENTINEL_OT_VATTU = "\ue001"          # OpenType Devanagari vattu sentinel
SENTINEL_TAM_E = "\ue101"             # Tamil pre-base ெ
SENTINEL_TAM_EE = "\ue102"            # Tamil pre-base ே
SENTINEL_TAM_AI = "\ue103"            # Tamil pre-base ை

_TOKEN_TO_SENTINEL: Dict[str, str] = {
  "{I}": SENTINEL_I,
  "{I_M}": SENTINEL_I_ANUSVARA,
  "{I_R}": SENTINEL_I_REPHA,
  "{I_RM}": SENTINEL_I_REPHA_ANUSVARA,
  "{R}": SENTINEL_REPHA,
  "{RM}": SENTINEL_REPHA_ANUSVARA,
  "{DOLLAR}": SENTINEL_DOLLAR_STEM,
  "{OT_REPH}": SENTINEL_OT_REPH,
  "{OT_VATTU}": SENTINEL_OT_VATTU,
  "{TAM_E}": SENTINEL_TAM_E,
  "{TAM_EE}": SENTINEL_TAM_EE,
  "{TAM_AI}": SENTINEL_TAM_AI,
}

DEV_CONS = r"[\u0915-\u0939\u0958-\u095f]"
DEV_CLUSTER = rf"(?:{DEV_CONS}\u094d)*{DEV_CONS}"
DEV_MATRAS = r"[\u093e-\u094c\u0962\u0963]"
DEV_DIGITS_TRANS = str.maketrans("0123456789", "०१२३४५६७८९")

_RE_IMATRA = re.compile(rf"{SENTINEL_I}({DEV_CLUSTER})")
_RE_IMATRA_M = re.compile(rf"{SENTINEL_I_ANUSVARA}({DEV_CLUSTER})")
_RE_IMATRA_R = re.compile(rf"{SENTINEL_I_REPHA}({DEV_CLUSTER})")
_RE_IMATRA_RM = re.compile(rf"{SENTINEL_I_REPHA_ANUSVARA}({DEV_CLUSTER})")
_RE_REPH = re.compile(rf"({DEV_CLUSTER}(?:\u094d|{DEV_MATRAS}*)){SENTINEL_REPHA}")
_RE_REPH_M = re.compile(rf"({DEV_CLUSTER}(?:\u094d|{DEV_MATRAS}*)){SENTINEL_REPHA_ANUSVARA}")
_RE_REPH_WIDE = re.compile(rf"({DEV_CLUSTER}[ािीुूृॄॅेैोौंँः़्]*){SENTINEL_REPHA}")
_RE_REPH_WIDE_M = re.compile(rf"({DEV_CLUSTER}[ािीुूृॄॅेैोौंँः़्]*){SENTINEL_REPHA_ANUSVARA}")


_RE_SUBSET_PREFIX = re.compile(r"^[A-Z]{6}\+")


def matches_font_family(
  font_name: str,
  families: Sequence[str],
  *,
  exclude: Sequence[str] = (),
) -> bool:
  """Return True if ``font_name`` (ignoring any 6-letter PDF subset prefix) matches ``families``."""
  if not font_name:
    return False
  low = _RE_SUBSET_PREFIX.sub("", font_name).lower()
  if exclude and any(ex in low for ex in exclude):
    return False
  return any(tok in low for tok in families)


def _resolve_sentinels(value):
  if isinstance(value, str):
    if "{" in value:
      for tok, ch in _TOKEN_TO_SENTINEL.items():
        if tok in value:
          value = value.replace(tok, ch)
    return value
  if isinstance(value, list):
    return [_resolve_sentinels(v) for v in value]
  if isinstance(value, dict):
    return {k: _resolve_sentinels(v) for k, v in value.items()}
  return value


@functools.lru_cache(maxsize=None)
def load_font_data(name: str) -> dict:
  """Load and cache ``indic_transliteration/font_converter/data/<name>.toml``."""
  path = DATA_DIR / f"{name}.toml"
  with path.open("rb") as f:
    raw = tomllib.load(f) if hasattr(tomllib, "load") and tomllib.__name__ == "tomllib" else tomllib.loads(f.read().decode("utf-8"))
  return _resolve_sentinels(raw)


def load_pairs(data: dict, key: str) -> Tuple[Tuple[str, str], ...]:
  """Convert a TOML ``[[key]]`` or ``key = [[src, dst], ...]`` list into a tuple of pairs."""
  items = data.get(key, ())
  out: List[Tuple[str, str]] = []
  for item in items:
    if isinstance(item, dict):
      out.append((item["src"], item["dst"]))
    else:
      out.append((item[0], item[1]))
  return tuple(out)


def apply_ordered_replacements(
  text: str,
  replacements: Sequence[Tuple[str, str]],
) -> str:
  """Apply ordered ``(src, dst)`` string replacements sequentially."""
  for src, dst in replacements:
    if src in text:
      text = text.replace(src, dst)
  return text


def compose_devanagari_vowels(text: str) -> str:
  """Compose decomposed independent vowels (अ+ा→आ, अ+ो→ओ) and two-part matras (ा+े→ो)."""
  text = text.replace("अाे", "ओ").replace("अाै", "औ").replace("अा", "आ")
  text = text.replace("अो", "ओ").replace("अौ", "औ")
  text = text.replace("एे", "ऐ")
  text = text.replace("ाे", "ो").replace("ाै", "ौ")
  return text


def reorder_devanagari_short_i(text: str) -> str:
  """Reorder pre-base short-i sentinels (``{I}``, ``{I_M}``, ``{I_R}``, ``{I_RM}``) right over clusters."""
  if SENTINEL_I in text:
    text = _RE_IMATRA.sub(r"\1ि", text)
  if SENTINEL_I_ANUSVARA in text:
    text = _RE_IMATRA_M.sub(r"\1िं", text)
  if SENTINEL_I_REPHA in text:
    text = _RE_IMATRA_R.sub(r"र्\1ि", text)
  if SENTINEL_I_REPHA_ANUSVARA in text:
    text = _RE_IMATRA_RM.sub(r"र्\1िं", text)
  return text


def reorder_devanagari_repha(text: str, *, wide_matras: bool = False) -> str:
  """Reorder post-cluster repha sentinels (``{R}``, ``{RM}``) left before clusters."""
  re_r = _RE_REPH_WIDE if wide_matras else _RE_REPH
  re_rm = _RE_REPH_WIDE_M if wide_matras else _RE_REPH_M
  if SENTINEL_REPHA in text:
    text = re_r.sub(r"र्\1", text)
  if SENTINEL_REPHA_ANUSVARA in text:
    text = re_rm.sub(r"र्\1ं", text)
  return text


def cleanup_devanagari_sentinels(text: str) -> str:
  """Replace any stray unattached Devanāgarī sentinels with their visible Unicode glyphs."""
  return (
    text.replace(SENTINEL_I, "ि")
    .replace(SENTINEL_I_ANUSVARA, "िं")
    .replace(SENTINEL_I_REPHA, "ि")
    .replace(SENTINEL_I_REPHA_ANUSVARA, "िं")
    .replace(SENTINEL_REPHA, "र्")
    .replace(SENTINEL_REPHA_ANUSVARA, "र्ं")
    .replace(SENTINEL_DOLLAR_STEM, "")
  )
