# -*- coding: utf-8 -*-
"""
Transliteration functions for Sanskrit. Thin Python shell over the
`sanscript` Rust crate (`indic_transliteration._core`).

:license: MIT and BSD
"""

from __future__ import unicode_literals

from indic_transliteration import _core
from indic_transliteration.sanscript.schemes import Scheme
from indic_transliteration.sanscript.schemes import roman
from indic_transliteration.sanscript.schemes import brahmic

BENGALI = brahmic.BENGALI
DEVANAGARI = brahmic.DEVANAGARI
GUNJALA_GONDI = brahmic.GUNJALA_GONDI
GUJARATI = brahmic.GUJARATI
GURMUKHI = brahmic.GURMUKHI
KANNADA = brahmic.KANNADA
MALAYALAM = brahmic.MALAYALAM
ORIYA = brahmic.ORIYA
TAMIL = brahmic.TAMIL
TAMIL_SUP = brahmic.TAMIL_SUP
TAMIL_SUB = brahmic.TAMIL_SUB
GRANTHA = brahmic.GRANTHA
TELUGU = brahmic.TELUGU
TITUS = roman.TITUS
HK = roman.HK
IAST = roman.IAST
ISO = roman.ISO
ISO_VEDIC = roman.ISO_VEDIC
ITRANS = roman.ITRANS
OPTITRANS = roman.OPTITRANS
OPTITRANS_DRAVIDIAN = roman.OPTITRANS_DRAVIDIAN
KOLKATA = roman.KOLKATA_v2
KOLKATA_v2 = roman.KOLKATA_v2
SLP1 = roman.SLP1
VELTHUIS = roman.VELTHUIS
WX = roman.WX

SCHEMES = {}
SCHEMES.update(roman.SCHEMES)
SCHEMES.update(brahmic.SCHEMES)


class SchemeMap(object):
  """Maps one :class:`Scheme` to another (thin metadata wrapper; actual
  transliteration runs in Rust via `indic_transliteration._core`)."""

  def __init__(self, from_scheme, to_scheme):
    self.from_scheme = from_scheme
    self.to_scheme = to_scheme


def _get_scheme_map(input_encoding, output_encoding):
  return SchemeMap(SCHEMES[input_encoding], SCHEMES[output_encoding])


def transliterate(data, _from=None, _to=None, scheme_map=None, **kw):
  """Transliterate `data` with the given parameters via Rust `_core`."""
  togglers = list(kw.get('togglers') or []) or None
  suspend_on = list(kw.get('suspend_on') or []) or None
  suspend_off = list(kw.get('suspend_off') or []) or None
  maybe_dravidian = kw.get('maybe_use_dravidian_variant', None)

  if scheme_map is not None:
    from_scheme = scheme_map.from_scheme
    to_scheme = scheme_map.to_scheme
  else:
    if _from is None:
      _from = _core.detect(data)
    from_scheme = SCHEMES.get(_from)
    to_scheme = SCHEMES.get(_to)
    if from_scheme is not None and to_scheme is not None and not from_scheme._dirty and not to_scheme._dirty:
      return _core.transliterate_named(
        data, _from, _to,
        togglers=togglers, suspend_on=suspend_on, suspend_off=suspend_off,
        maybe_use_dravidian_variant=maybe_dravidian,
      )

  if from_scheme is None or to_scheme is None:
    return _core.transliterate_named(
      data, _from, _to,
      togglers=togglers, suspend_on=suspend_on, suspend_off=suspend_off,
      maybe_use_dravidian_variant=maybe_dravidian,
    )

  if not from_scheme._dirty and not to_scheme._dirty and from_scheme.name in SCHEMES and to_scheme.name in SCHEMES:
    return _core.transliterate_named(
      data, from_scheme.name, to_scheme.name,
      togglers=togglers, suspend_on=suspend_on, suspend_off=suspend_off,
      maybe_use_dravidian_variant=maybe_dravidian,
    )

  return _core.transliterate_custom(
    data,
    from_scheme.name or "", from_scheme.is_roman, dict(from_scheme),
    to_scheme.name or "", to_scheme.is_roman, dict(to_scheme),
    togglers=togglers, suspend_on=suspend_on, suspend_off=suspend_off,
  )


def get_standard_form(data, scheme_name):
  return _core.get_standard_form(data, scheme_name)


def get_number(text):
  return int(transliterate(data=text, _to=IAST))
