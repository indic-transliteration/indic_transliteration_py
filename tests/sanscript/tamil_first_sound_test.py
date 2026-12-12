"""Tamil letters shared by several sounds resolve to the first sound when Tamil is the source."""
import pytest

from indic_transliteration import sanscript


@pytest.mark.parametrize("text, expected", [
  ("கங்கை", "kaṅkai"),
  ("சட்டம்", "caṭṭaṃ"),
  ("தத்துவம்", "tattuvaṃ"),
  ("பப", "papa"),
])
def test_tamil_to_iast_uses_first_sound(text, expected):
  assert sanscript.transliterate(text, sanscript.TAMIL, sanscript.IAST) == expected


def test_tamil_to_devanagari_uses_first_sound():
  assert sanscript.transliterate("கங்கை", sanscript.TAMIL, sanscript.DEVANAGARI) == "कङ्कै"


def test_other_directions_unchanged():
  # Values are the same as before the change.
  assert sanscript.transliterate("ka kha ga gha ca ja ṭa ḍa ta da pa ba", sanscript.IAST, sanscript.TAMIL) == "க க க க ச ஜ ட ட த த ப ப"
  assert sanscript.transliterate("क ख ग घ च छ ज ट ड त द प ब", sanscript.DEVANAGARI, sanscript.TAMIL) == "க க க க ச ச ஜ ட ட த த ப ப"


@pytest.mark.parametrize("scheme, text, expected", [
  # Brahmi-Tamil (𑀓𑀗𑁆𑀓𑁃 = kaṅkai with shared letters).
  ("brahmi_tamil", "𑀓𑀗𑁆𑀓𑁃", "kaṅkai"),
  ("brahmi_tamil", "𑀧𑀓", "paka"),
  # Vatteluttu (கங்கை shape, same shared letters as Tamil).
  ("vattelutu", "கங்கை", "kaṅkai"),
  ("vattelutu", "பக", "paka"),
])
def test_tamil_family_first_sound(scheme, text, expected):
  assert sanscript.transliterate(text, scheme, sanscript.IAST) == expected
