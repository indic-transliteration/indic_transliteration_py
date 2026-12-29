from indic_transliteration import aksharamukha_helper


def test_transliterate_tamil():
  assert aksharamukha_helper.transliterate_tamil("அற்று") == "अऱ्ऱु"
  assert aksharamukha_helper.transliterate_tamil("முதல்") == "मुदल्"
  assert aksharamukha_helper.transliterate_tamil("சந்திரன்") == "सन्दिरऩ्"
  assert aksharamukha_helper.transliterate_tamil("அங்கம்") == "अङ्गम्"
  assert aksharamukha_helper.transliterate_tamil("ஸம்ஸ்க்ருதம்") == "संस्क्रुदम्"
  assert aksharamukha_helper.transliterate_tamil("mutal", source_script="ISO") == "मुदल्"
  assert (
    aksharamukha_helper.transliterate_tamil(
      "சந்திரன்",
      aksharamukha_pre_options=["TamilTranscribeDialect"],
      preserve_alveolar_na_ra=False,
      apply_helper_postprocess=False,
    )
    == "शन्दिरन्"
  )


def test_fix_mistransliterations():
  assert aksharamukha_helper.fix_mistransliterations("1। मुदल्।") == "1. मुदल्।"
  assert (
    aksharamukha_helper.fix_mistransliterations("https://example।com/१")
    == "https://example.com/1"
  )


def test_manipravaalify():
  assert aksharamukha_helper.manipravaalify("तर्म अर्त्त") == "धर्म अर्थ"
  assert aksharamukha_helper.manipravaalify("मात्रु पित") == "मातृ पित"


def test_manipravaalify_neural():
  # Uses `manipravaalifier` CLI when installed, gracefully falls back to legacy table on bare CI
  assert aksharamukha_helper.manipravaalify("तर्म अर्त्त", use_neural=True) == "धर्म अर्थ"
  assert aksharamukha_helper.manipravaalify_neural("मात्रु पित") == "मातृ पित"
