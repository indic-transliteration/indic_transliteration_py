import json
import logging
import os
import unicodedata

import pytest

from indic_transliteration import sanscript

# Remove all handlers associated with the root logger object.

for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)
logging.basicConfig(
    level=logging.DEBUG,
    format="%(levelname)s:%(asctime)s:%(module)s:%(filename)s:%(lineno)d %(message)s"
)


TEST_DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'transliterationTests.json')

test_data = {}
with open(TEST_DATA_PATH) as test_data_file:
    # noinspection PyRedeclaration
    test_data = json.loads(test_data_file.read())
# logging.info(test_data["tests"])


SCRIPT_NAME_MAP= {
    "hk_sanscript": sanscript.HK
}


def get_test_cases(test_tuples, ignored_cases=None):
    ignored_cases = ignored_cases or []
    test_cases = []
    for test_tuple in test_tuples:
        if "python/indic_transliteration" in test_tuple.get("nonSupportingPrograms", []):
            continue
        for script in test_tuple.keys():
            if script in SCRIPT_NAME_MAP.keys():
                script = SCRIPT_NAME_MAP[script]
            if script in sanscript.SCHEMES.keys() and script not in ["description", "dev"]:
                test_case = {"script": script, "text": test_tuple[script], "dev_string": test_tuple["dev"]}
                if test_tuple["dev"] in ignored_cases:
                    test_cases.append(pytest.param(test_case, marks=pytest.mark.xfail(reason="TODO")))
                else:
                    test_cases.append(test_case)
    return test_cases


test_tuples = test_data["to_devanaagarii"] + test_data["devanaagarii_round_trip"]
test_cases_to_dev = get_test_cases(test_tuples=test_tuples, ignored_cases=[])

@pytest.mark.parametrize("test_case", test_cases_to_dev)
def test_to_devanagari(test_case):
    logging.debug(str(test_case))
    dev_string = test_case["dev_string"]
    script = test_case["script"]
    text = test_case["text"]
    result = sanscript.transliterate(text, script, sanscript.DEVANAGARI)
    assert result == dev_string, "Failed to convert " + script + " to devanAgarI: got " + result + " instead of " + dev_string


test_tuples = test_data["from_devanaagarii"]\
              + test_data["devanaagarii_round_trip"]
ignored_cases = []
test_cases_from_dev = get_test_cases(test_tuples=test_tuples, ignored_cases=ignored_cases)

@pytest.mark.parametrize("test_case", test_cases_from_dev)
def test_from_devanagari(test_case):
    dev_string = test_case["dev_string"]
    script = test_case["script"]
    expected_text = test_case["text"]
    # logging.debug("Converting %s, expecting %s in %s" % (dev_string, expected_text, script))
    if script in SCRIPT_NAME_MAP.keys():
        script = SCRIPT_NAME_MAP[script]
    if script in "dev" or (script not in sanscript.SCHEMES.keys()):
        logging.debug("Skipping over script - " + script)
        return 
    result = sanscript.transliterate(dev_string, sanscript.DEVANAGARI, script)
    result_dev = sanscript.transliterate(result, script, sanscript.DEVANAGARI)
    assert expected_text == result or dev_string==result_dev, "Failed to convert to " + script + " from devanAgarI: got " + result + " instead of " + expected_text


@pytest.mark.parametrize(("bengali", "devanagari"), [
    ("রাজবাড়ী", "राजवाड़ी"),
    ("ঢ়", "ढ़"),
    ("তেবারিয়া", "तेवारिय़ा"),
])
def test_bengali_nukta_to_devanagari(bengali, devanagari):
    for spelling in (bengali, unicodedata.normalize("NFD", bengali)):
        assert sanscript.transliterate(spelling, sanscript.BENGALI, sanscript.DEVANAGARI) == devanagari


@pytest.mark.parametrize(("assamese", "devanagari"), [
    ("ড়", "ड़"),
    ("ঢ়", "ढ़"),
    ("য়", "य़"),
])
def test_assamese_nukta_to_devanagari(assamese, devanagari):
    for spelling in (assamese, unicodedata.normalize("NFD", assamese)):
        assert sanscript.transliterate(spelling, "assamese", sanscript.DEVANAGARI) == devanagari


@pytest.mark.parametrize(("scheme", "source", "devanagari"), [
    (sanscript.ORIYA, "ଡ଼", "ड़"),
    (sanscript.ORIYA, "ଢ଼", "ढ़"),
    (sanscript.GURMUKHI, "ਸ਼", "श"),
    (sanscript.GURMUKHI, "ਸ਼਼", "ष"),
    (sanscript.GURMUKHI, "ਕ੍ਸ਼", "क्ष"),
    (sanscript.GURMUKHI, "ਲ਼", "ळ"),
    (sanscript.GURMUKHI, "ਲ਼਼", "ऴ"),
    (sanscript.GURMUKHI, "ਖ਼", "ख़"),
    (sanscript.GURMUKHI, "ਗ਼", "ग़"),
    (sanscript.GURMUKHI, "ਜ਼", "ज़"),
    (sanscript.GURMUKHI, "ਫ਼", "फ़"),
    ("kaithi", "𑂫", "व"),
])
def test_other_script_nukta_to_devanagari(scheme, source, devanagari):
    for spelling in (source, unicodedata.normalize("NFD", source)):
        assert sanscript.transliterate(spelling, scheme, sanscript.DEVANAGARI) == devanagari


def test_brahmic_nfd_equivalents():
    for name, sc in sanscript.SCHEMES.items():
        if sc.is_roman:
            continue
        for sec in ["vowels", "vowel_marks", "yogavaahas", "consonants", "extra_consonants", "accents"]:
            for v in sc.get(sec, {}).values():
                if not v or not isinstance(v, str):
                    continue
                nfd = unicodedata.normalize("NFD", v)
                if nfd != v:
                    assert sanscript.transliterate(nfd, name, sanscript.DEVANAGARI) == sanscript.transliterate(
                        v, name, sanscript.DEVANAGARI
                    ), (name, sec, v)


def test_avestan_inherent_a_once():
    assert sanscript.transliterate("कमलम्", sanscript.DEVANAGARI, "avestan") == "𐬐𐬀𐬨𐬀𐬮𐬀𐬨"
    assert sanscript.transliterate(
        "कमलम् अग्निः क्षत्रं ज्ञानम्", sanscript.DEVANAGARI, "avestan"
    ) == "𐬐𐬀𐬨𐬀𐬮𐬀𐬨 𐬀𐬔𐬥𐬌𐬵 𐬐𐬴𐬀𐬙𐬭𐬀𐬩 𐬘𐬦𐬁𐬥𐬀𐬨"


@pytest.mark.parametrize(("scheme", "text", "iso"), [
    (sanscript.ORIYA, "ବଇବସୁତ ବୈବସୁତ", "ba:ibasuta baibasuta"),
    (sanscript.DEVANAGARI, "प्रउग प्रौग", "pra:uga prauga"),
    (sanscript.DEVANAGARI, "अइ अउ ऐ औ कि कु कै कौ", "a:i a:u ai au ki ku kai kau"),
])
def test_iso_vowel_hiatus(scheme, text, iso):
    assert sanscript.transliterate(text, scheme, sanscript.ISO) == iso
    assert sanscript.transliterate(iso, sanscript.ISO, scheme) == text


def test_iso_vowel_hiatus_boundaries():
    dev = sanscript.DEVANAGARI
    assert sanscript.transliterate("aइ अi कi", dev, sanscript.ISO) == "ai ai kai"
    assert sanscript.transliterate("A:I a: a: i a::u", sanscript.ISO, dev) == "अइ अ: अ: इ अ::उ"
    assert sanscript.transliterate("<a:i>", sanscript.ISO, dev, suspend_on={"<"}, suspend_off={">"}) == "<a:i>"
    assert sanscript.transliterate("अइ अउ", dev, sanscript.IAST) == "ai au"
    assert sanscript.transliterate("a:i", sanscript.IAST, dev) == "अ:इ"


@pytest.mark.parametrize(("iso", "expected"), [
    ("ka:í A:Í", "कइ᳓ अइ᳓"), ("a:ú A:Ú", "अउ᳓ अउ᳓"),
    ("a:ì A:Ì", "अइ᳙ अइ᳙"), ("a:ù A:Ù", "अउ᳙ अउ᳙"),
])
def test_iso_vowel_hiatus_accents(iso, expected):
    for form in ("NFC", "NFD"):
        spelling = unicodedata.normalize(form, iso)
        assert sanscript.transliterate(spelling, sanscript.ISO, sanscript.DEVANAGARI) == expected


@pytest.mark.parametrize("iso", ["a:ī", "a:ū", "a:aí", "ā:í", "ki:ù", "a::ú"])
def test_iso_vowel_hiatus_preserves_other_colons(iso):
    left, right = iso.split(":", 1)
    for form in ("NFC", "NFD"):
        source = unicodedata.normalize(form, iso)
        parts = [sanscript.transliterate(unicodedata.normalize(form, part), sanscript.ISO, sanscript.DEVANAGARI)
                 for part in (left, right)]
        assert sanscript.transliterate(source, sanscript.ISO, sanscript.DEVANAGARI) == ":".join(parts)


def test_optitrans_to_itrans():
    assert sanscript.transliterate("shankara", sanscript.OPTITRANS, sanscript.ITRANS) == "sha~Nkara"
    assert sanscript.transliterate("manjIra", sanscript.OPTITRANS, sanscript.ITRANS) == "ma~njIra"
    assert sanscript.transliterate("praBA", sanscript.OPTITRANS, sanscript.ITRANS) == "prabhA"
    assert sanscript.transliterate("pRRS", sanscript.OPTITRANS, sanscript.ITRANS) == "pRRISh"
    assert sanscript.transliterate("pRcCa", sanscript.OPTITRANS, sanscript.ITRANS) == "pRRichCha"
    assert sanscript.transliterate("R", sanscript.OPTITRANS, sanscript.ITRANS) == "RRi"
    assert sanscript.transliterate("Rc", sanscript.OPTITRANS, sanscript.ITRANS) == "RRich"

def test_itrans_to_optitrans():
    assert sanscript.transliterate("sha~Nkara", sanscript.ITRANS, sanscript.OPTITRANS) == "shankara"
    assert sanscript.transliterate("ma~njIra", sanscript.ITRANS, sanscript.OPTITRANS) == "manjIra"

