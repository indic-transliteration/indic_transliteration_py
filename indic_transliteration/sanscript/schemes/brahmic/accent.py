"""Thin Python shell over indic_transliteration._core (Rust) accent functions.

Devanagari runs directly in Rust; non-Devanagari Brahmic schemes pivot
through Devanagari via Rust transliteration.
"""
from indic_transliteration import _core

ACCENTS_PATTERN = r"[\u1CD0-\u1CE8\u1CF9\u1CFA\uA8E0-\uA8F1\u0951-\u0954\u0957]"


def _via_devanagari(scheme, text, fn):
  if scheme is None or (getattr(scheme, "name", None) == "devanagari" and not getattr(scheme, "_dirty", False)):
    return fn(text)
  sname = scheme.name
  deva = _core.transliterate_named(text, sname, "devanagari")
  out = fn(deva)
  return _core.transliterate_named(out, "devanagari", sname)


def add_accent_to_previous_syllable(scheme, text, old_accent, new_accent=None, drop_at_first_syllable=False,
                                    retain_old_accent=False):
  return _via_devanagari(
    scheme, text,
    lambda t: _core.add_accent_to_previous_syllable(t, old_accent, new_accent, drop_at_first_syllable, retain_old_accent),
  )


def to_shatapatha_svara(scheme, text):
  return _via_devanagari(scheme, text, _core.to_shatapatha_svara)


def add_accent_to_end(scheme, text, accent="᳟"):
  return _via_devanagari(scheme, text, lambda t: _core.add_accent_to_end(t, accent))


def set_diirgha_svaritas(scheme, text, accent="᳚"):
  return _via_devanagari(scheme, text, lambda t: _core.set_diirgha_svaritas(t, accent))


def strip_accents(text):
  return _core.strip_accents(text)


def detect_fake_us_accents(text, max_udaatta_seq=5):
  return _core.detect_fake_us_accents(text, max_udaatta_seq)


def to_US_accents(text, scheme=None, UDATTA="᳓", SVARITA_NEW="᳙", pauses=r"[।॥\n,;]+", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+", SANNATARA_NEW="", DEP_SVARITA_NEW=""):
  return _via_devanagari(
    scheme, text,
    lambda t: _core.to_us_accents(t, UDATTA, SVARITA_NEW, pauses, skip_pattern, SANNATARA_NEW, DEP_SVARITA_NEW),
  )


def add_dependent_accents(text, scheme=None, UDATTA="᳓", SVARITA="᳙", pauses=r"[।॥\n,;]+", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+", SANNATARA="॒", DEP_SVARITA="᳜", UDATTA_NEW=None):
  return _via_devanagari(
    scheme, text,
    lambda t: _core.add_dependent_accents(t, UDATTA, SVARITA, pauses, skip_pattern, SANNATARA, DEP_SVARITA, UDATTA_NEW),
  )


def fix_kAThaka_notation(text, UDATTA="᳓", SVARITA="᳙", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+"):
  return _core.fix_kathaka_notation(text, UDATTA, SVARITA, skip_pattern)


def from_US_to_kAThaka_notation(text, UDATTA="॑", SVARITA="᳙", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+"):
  return _core.from_us_to_kathaka_notation(text, UDATTA, SVARITA, skip_pattern)
