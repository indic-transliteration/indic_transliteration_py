"""Unit and integration tests for indic_transliteration.font_converter OpenType & Tamil decoders."""

import os

import pytest

from indic_transliteration.font_converter import (
  AnuTeluguConverter,
  decode_anu_telugu,
)
from indic_transliteration.font_converter import (
  DvTtConverter,
  DvTtSurekhConverter,
  decode_dv_tt,
  decode_sd_tt,
)
from indic_transliteration.font_converter import KrutiDevConverter, kru2uni
from indic_transliteration.font_converter.opentype_devanagari import (
  OpenTypeDevanagariConverter,
  _REPH_SENTINEL,
  _VATTU_SENTINEL,
  build_opentype_devanagari_glyph_map,
  build_opentype_devanagari_pua_map,
  decode_devanagari_visual,
  find_system_font,
  normalize_font_family,
  strip_subset_prefix,
)
from indic_transliteration.font_converter import (
  ShreeDev7Converter,
  decode_shree_dev7,
)
from indic_transliteration.font_converter import (
  EGrantamilConverter,
  NIRMALA_TAMIL_GLYPH_MAP,
  TamConverter,
  decode_egrantamil,
  decode_latha_glyph_name,
  decode_tam_tamil,
  reorder_tamil_visual,
)
from indic_transliteration.font_converter.tech_hindi import DVTTVedicConverter

SANSKRIT2003_PATH = "/usr/share/fonts/sanskrit-fonts/ttf-devanagari/Sanskrit2003.ttf"


def test_font_name_normalization():
  assert strip_subset_prefix("BCLJQA+Sanskrit2003") == "Sanskrit2003"
  assert strip_subset_prefix("Sanskrit2003") == "Sanskrit2003"
  assert normalize_font_family("BCLJQW+Sanskrit2003,Bold") == "Sanskrit2003"
  assert normalize_font_family("BCLJRD+Sanskrit2003,BoldItalic") == "Sanskrit2003"
  assert normalize_font_family("BCLJQS+SaiIndira,Bold") == "SaiIndira"


def test_opentype_devanagari_visual_reordering():
  pua_map = {
    "\ue397": "श्र",
    "\ue0aa": "ञ्च",
    "\ue389": "त्र",
    "\ue303": _REPH_SENTINEL,
    "\ue301": _REPH_SENTINEL + "ं",
    "\ue45a": "े" + _REPH_SENTINEL,
    "\ue46c": "े" + _REPH_SENTINEL + "ं",
    "\ue2fb": _REPH_SENTINEL,
    "\ue2fc": _REPH_SENTINEL + "ं",
    "\ue302": _VATTU_SENTINEL,
    "\ue14a": "द्ब्र",
    "\ue289": "ह्म",
    "\ue24e": "ष्ट",
    "\ue122": "त्स",
    "\ue38b": "द्र",
    "\ue44c": "दू",
  }
  conv = OpenTypeDevanagariConverter(pua_map=pua_map)
  assert conv.convert("\ue397ीपा\ue0aaरा\ue389े") == "श्रीपाञ्चरात्रे"
  assert conv.convert("बृह\ue14a\ue289संिहता") == "बृहद्ब्रह्मसंहिता"
  assert conv.convert("धम\ue301 धम\ue303िवदां") == "धर्मं धर्मविदां"
  assert conv.convert("किह\ue2fbिचत्") == "कर्हिचित्"
  assert conv.convert("या\ue122ाि\ue24e\ue2fc") == "यात्सार्ष्टिं"
  assert conv.convert("सव\ue46cि\ue38bय") == "सर्वेंद्रिय"
  assert conv.convert("मूत\ue45aः") == "मूर्तेः"
  assert conv.convert("मुिनशा\ue44c\ue303ल") == "मुनिशार्दूल"
  assert decode_devanagari_visual(f"अ\u093f{_REPH_SENTINEL}पत", None) == "अर्पित"
  assert decode_devanagari_visual(f"ि{_REPH_SENTINEL}ंषत", None) == "र्षिंत"
  assert decode_devanagari_visual("िविवधं", None) == "विविधं"
  assert decode_devanagari_visual("ट\ue302", pua_map) == "ट्र"


def test_tam_and_egrantamil_converters():
  tam = TamConverter()
  assert tam.convert("‚ À¡ïºÃ¡òÃ ¬¸Á") == "ஸ்ரீ பாஞ்சராத்ர ஆகம"
  assert tam.convert("‚Á§¾Ã¡Á¡Ûƒ¡Â ¿Á:") == "ஸ்ரீமதேராமானுஜாய நம:"
  assert tam.convert("ÓýÛ¨Ã") == "முன்னுரை"
  assert tam.convert("«ÕÇ¢î ¦ºö¾ÀÊ") == "அருளிச் செய்தபடி"
  assert tam.convert("À¡¢ÁÇõ") == "பரிமளம்"
  assert tam.convert("Àò¡£¿¡Ã¡Â½") == "பத்ரீநாராயண"
  assert tam.convert("¦¸ª„£¾¸¢") == "கௌஷீதகி"
  assert tam.convert("þÕìÌõ") == "இருக்கும்"
  assert tam.convert("®§Ã¡Î") == "ஈரோடு"
  assert tam.convert("§¾ÃÆóà÷") == "தேரழந்தூர்"
  assert decode_tam_tamil("ÓýÛ¨Ã") == "முன்னுரை"

  assert reorder_tamil_visual("ேதா") == "தோ"
  assert reorder_tamil_visual("ைவ") == "வை"
  assert reorder_tamil_visual("ெகா") == "கொ"
  assert reorder_tamil_visual("ெகௗ") == "கௌ"

  emap = {"\ue16c": "ஷி", "\ue0e4": "ர்", "\ue131": "பு", "\ue0ea": "ஶ்", "\ue0de": "ப்"}
  eg = EGrantamilConverter(char_map=emap)
  assert eg.convert("\ue16c\ue0e4\ue131வாசக\ue0eaஶ\ue0deேதா") == "ஷிர்புவாசகஶ்ஶப்தோ"
  assert decode_egrantamil("ப\u09b6\u09c1", {"\u09b6": "श", "\u09c1": "ु"}) == "பஶு"


def test_decode_anu_telugu():
  conv = AnuTeluguConverter()
  # Running head, visarga, sri-ligature, danda, quotes, digits.
  assert decode_anu_telugu("y˚<ës¡údü+Á>∑Vü≤eTT") == "వేదార్థసంగ్రహము"
  assert decode_anu_telugu("l'") == "శ్రీః"
  assert conv.convert("uÛÑ÷$Tø£") == "భూమిక"
  assert decode_anu_telugu("ªªdüˆµµ") == "‚‚స।’’"
  assert decode_anu_telugu("1017- 1137") == "1017- 1137"
  # Conjuncts: preposed ra-vattu, triple-ra prefix, compact shortcut.
  assert decode_anu_telugu("Á>∑") == "గ్ర"
  assert decode_anu_telugu("Å<ëí") == "ద్ణ్రా"
  assert decode_anu_telugu("Á«") == "ర్వ"
  # Post-vattu ai-stroke, vocalic-r sign, dedicated rsa vattu.
  assert decode_anu_telugu("<Ó«Ì‘·") == "ద్వైత"
  assert decode_anu_telugu("è‹ì") == "ృతిని"
  assert decode_anu_telugu("]¸") == "ర్షి"
  # Single-byte conjunct ligature, Pudukottai sorts glyphs.
  assert decode_anu_telugu("XÊg") == "శాస్త్ర"
  assert decode_anu_telugu("c") == "ఽ"
  assert decode_anu_telugu("w") == "ఴ"
  assert conv.convert("") == ""


def test_krutidev_converter_python3():
  conv = KrutiDevConverter()
  assert conv.convert("egkfuns'kky;") == "महानिदेशालय"
  assert kru2uni("Jherh") == "श्रीमती"


@pytest.mark.skipif(not os.path.exists(SANSKRIT2003_PATH), reason="Sanskrit2003.ttf not installed")
def test_build_opentype_devanagari_pua_map_sanskrit2003():
  pytest.importorskip("fontTools")
  assert find_system_font("BCLJQA+Sanskrit2003") == SANSKRIT2003_PATH
  pmap = build_opentype_devanagari_pua_map(SANSKRIT2003_PATH)
  assert len(pmap) > 1000
  conv = OpenTypeDevanagariConverter(font_name="BCLJQA+Sanskrit2003")
  assert conv.convert("\ue397ीपा\ue0aaरा\ue389े") == "श्रीपाञ्चरात्रे"
  g2u, sig2u = build_opentype_devanagari_glyph_map(SANSKRIT2003_PATH)
  assert g2u["U0288"] == "क्ष्ण"
  assert g2u["U052C"] == "स्स"
  assert len(sig2u) > 1000


def test_latha_and_nirmala_tamil_glyph_decoders():
  assert decode_latha_glyph_name("uni0B95_uni0BCD_uni0BB7_uni0BCD") == "க்ஷ்"
  assert decode_latha_glyph_name("uni0BB8_uni0BCD_uni0BB0_uni0BC0") == "ஸ்ரீ"
  assert decode_latha_glyph_name("uni0BC0.abvs") == "ீ"
  assert decode_latha_glyph_name("tm_ra_halant") == "ர்"
  assert decode_latha_glyph_name("tm_l_iikaar") == "லீ"
  assert decode_latha_glyph_name("tm_s_iikaar") == "ஸீ"
  assert decode_latha_glyph_name("glyph189") == "ீ"
  assert decode_latha_glyph_name("uni0BB60BCD") == "ஶ்"
  assert decode_latha_glyph_name("unknown_xyz") is None
  assert NIRMALA_TAMIL_GLYPH_MAP["g3040"] == "ரு"
  assert NIRMALA_TAMIL_GLYPH_MAP["g3073"] == "ஸ்ரீ"


def test_dv_tt_and_sd_tt_converters():
  conv = DvTtSurekhConverter()
  assert isinstance(conv, DvTtConverter)
  assert conv.convert("|ÉºiÉÉ´ÉxÉÉ") == "प्रस्तावना"
  assert conv.convert("Ê´É¹ÉªÉºÉÚÊSÉEòÉ") == "विषयसूचिका"
  # Half-consonant completed by É before ä/è -> मे / वै, NOT म्ो / व्ौ
  assert conv.convert("¨Éä±ÉÖEúÉä]äü") == "मेलुकोटे"
  assert conv.convert("SÉhb¨ÉÉ¯þiÉ-¨É½þÉSÉÉªÉÇ´Éè¦É´É¨ÉÂ") == "चण्डमारुत-महाचार्यवैभवम्"
  # Repha + anusvāra + matras (Õ, ç, Ü, μ -> µ -> व्र्)
  assert conv.convert("ºÉ{iÉ¹ÉÕ¶SÉ") == "सप्तर्षींश्च"
  assert conv.convert("+´ÉiÉÒhÉÉç¶É¦ÉÉMÉäxÉ") == "अवतीर्णोंशभागेन"
  assert conv.convert("{ÉÉnùÉSUÜôpù =nùÉ¾þiÉ&**") == "पादाच्छूद्र उदाहृतः॥"
  assert conv.convert("ºÉÆÊ¶ÉiÉμÉiÉ*") == "संशितव्रत।"
  # SD-TT supplemental conjunct glyphs combined with DV-TT
  assert decode_dv_tt("EòlÉÊ" + decode_sd_tt("ˆ") + "ÉiÉÂ") == "कथञ्चित्"
  assert decode_dv_tt("Ê´ÉÊ¶É" + decode_sd_tt("Ÿ")) == "विशिष्ट"
  assert decode_dv_tt("ºÉÖ¹ÉÖ" + decode_sd_tt("”") + "ÉÉè") == "सुषुप्तौ"
  assert decode_dv_tt("{ÉÊ®ú¹´É" + decode_sd_tt("‰") + "ÉEò&") == "परिष्वञ्जकः"
  assert decode_dv_tt("®úÉ" + decode_sd_tt("o") + "ùÉxiÉ") == "राद्धान्त"
  # Full-body SD-TTSurekh Sanskrit conjunct decoding (keeps o -> दृ)
  assert decode_sd_tt("ºÉ´ÉÇ¨Éƒó³ý¨ÉÉƒó²ªÉÆ", full=True) == "सर्वमङ्गळमाङ्गळ्यं"
  assert decode_sd_tt("B¹É ªÉnÊMÉíõ& GÖòrÎºiÉ¢öiªÉä´ÉÆ", full=True) == "एष यदग्निः क्रुद्धस्तिष्ठत्येवं"
  assert decode_sd_tt("EÞòiÉYÉi´ÉEÞòiÉPÉîi´É", full=True) == "कृतज्ञत्वकृतघ्नत्व"
  assert decode_sd_tt("xÉ¨ÉºEòÉ®Énä´É xÉ ¨Éƒó³ýÉSÉ®hÉāôÉäEäò ÊxÉ´Éä¶É(É", full=True) == "नमस्कारादेव न मङ्गळाचरणश्लोके निवेशश्च"
  assert decode_sd_tt("FòÎSÉiÉÂ ªÉÉ´ÉÊg®õ& iÉÉo¶É ¶ÉÉÛÉÉlÉÇ¨ÉÂ", full=True) == "क्वचित् यावद्गिरः तादृश शास्त्रार्थम्"
  assert decode_sd_tt("|ÉªÉ‹ÉäxÉ iÉšôIÉhÉ¨ÉÂ ÊuÊVÉâÉ ´ÉÊá", full=True) == "प्रयत्नेन तल्लक्षणम् द्विजिह्वा वह्नि"
  assert decode_sd_tt("xÉ ÊxÉMÉÞàÉÊiÉ iÉx¨ÉxjÉÉäcÉÉ®hÉÆ iÉWÉxªÉ ¶ÉÖKò", full=True) == "न निगृह्णाति तन्मन्त्रोच्चारणं तज्जन्य शुक्ल"
  assert decode_sd_tt("iÉº¨ÉÉSUÚôpÉä ªÉYÉä%xÉ´ÉC›ô”Éõ&", full=True) == "तस्माच्छूद्रो यज्ञेऽनवक्लृप्तः"
  assert decode_sd_tt("$ xÉ¨Éõ& ºÉÖn¶ÉÇxÉÉªÉ +ÛÉÉªÉ ¡ò]Âõ", full=True) == "ॐ नमः सुदर्शनाय अस्त्राय फट्"
  assert decode_sd_tt("¸ÉÒ¨ÉÉxÉÂ ´Éä\nó]xÉÉlÉÉªÉÇõ& +™ô\nóÉ®õ& ½Ö\n~óiÉ(É", full=True) == "श्रीमान् वेङ्कटनाथार्यः अलङ्कारः हुङ्कृतश्च"
  assert decode_sd_tt("EòÊ5ÉiÉÂ ×Éä½õ& ÊuVÉ®ÉVÉÉZó ZÝó®ÉxÉÂ º{ÉÞ«õÉ", full=True) == "कश्चित् स्नेहः द्विजराजाङ्क ङ्कुरान् स्पृष्ट्वा"
  # DVTTVedicConverter defaults to pure Python (no Selenium needed)
  vedic = DVTTVedicConverter()
  assert vedic.convert("|ÉºiÉÉ´ÉxÉÉ") == "प्रस्तावना"
  assert "॒" in vedic.convert("ÉS") and "॑" in vedic.convert("ÉM")


def test_shree_dev7_converter():
  conv = ShreeDev7Converter()
  assert conv.convert("Jmoñdm{_-lrnwéfmoÎm_-J«ÝW_mbm`m§ MVwWª àgyZ§") == "गोस्वामि-श्रीपुरुषोत्तम-ग्रन्थमालायां चतुर्थं प्रसूनं"
  assert conv.convert("JrVmemñÌmonXoegmonmZnpL²>º$…") == "गीताशास्त्रोपदेशसोपानपङ्क्तिः"
  # Half-forms Î (त्त्), ‚ (ज्ज्), # (ञ्च्) completed by 'm' and '$' across intervening matras
  assert conv.convert("¶pËH${#mV²") == "यत्किञ्चित्"
  assert conv.convert("{H$#mmÝ`V²") == "किञ्चान्यत्"
  assert conv.convert("Ho$fm{#mV²") == "केषाञ्चित्"
  assert conv.convert("Ho$fm§{#mV²") == "केषांञ्चित्"
  assert conv.convert("doXmoº$Y‘©Û¶ñ¶") == "वेदोक्तधर्मद्वयस्य"
  assert conv.convert("{dYmZmoº§$") == "विधानोक्तं"
  assert conv.convert("VoOm§o@eg§^d_²") == "तेजोंऽशसंभवम्"
  assert conv.convert("ñ\\wQ>") == "स्फुट"
  assert conv.convert("CnXoegmonmZnL²ºoüa_§") == "उपदेशसोपानपङ्क्तेश्चरमं"
  assert conv.convert("d¡^d H$mo-Am°nao{Q>d") == "वैभव को-ऑपरेटिव"
  assert decode_shree_dev7("123", convert_digits=True) == "१२३"
  assert decode_shree_dev7("123", convert_digits=False) == "123"
  assert conv.convert("bÈz> JÉ>o BÝâboÄOm BÝâbwEÄOm èhñd mÖþø") == "लड्डू गड्ढे इन्फ्लेञ्जा इन्फ्लुएञ्जा ह्रस्व ाद्गुह्य"


def test_shree_tam_and_tamil_visual_normalization():
  from indic_transliteration.font_converter import decode_shree_tam_tamil, reorder_tamil_visual

  assert decode_shree_tam_tamil("ö£õ¸ÍhUP® Az¯õ¯® ‚ ƒ † ‡†ú") == "பொருளடக்கம் அத்யாயம் ஶீ ஶ் ஶ ஶிஶு"
  assert reorder_tamil_visual("ெபாிதும்") == "பெரிதும்"


def test_aps_dv_converter():
  from indic_transliteration.font_converter import ApsDvConverter, decode_aps_dv

  conv = ApsDvConverter()
  assert conv.convert("~~ vecees jeIeJeeÙe ~~") == "॥ नमो राघवाय ॥"
  assert conv.convert("šerkeâekeâej keâe HegjesJeekeâd") == "टीकाकार का पुरोवाक्"
  assert conv.convert("YeieJeeve ßeer meerleejece peer keâer ØesjCee mes") == "भगवान श्री सीताराम जी की प्रेरणा से"
  assert conv.convert("Oece&Ûe›eâJee|lecenecenesheeOÙeeÙe") == "धर्मचक्रवर्तिमहामहोपाध्याय"
  assert conv.convert("~~ ßeerheje¿gMehejkeâe}ÙeeflekejkejkejheÇeflekeeefoYeerkeâjieg®YÙees vece: ~~") == (
    "॥ श्रीपराङ्कुशपरकालयतिवरवरवरप्रतिवादिभीकरगुरुभ्यो नमः ॥"
  )
  assert conv.convert("heÇekedâ-meke&pevce-ke=âleheehe") == "प्राक्-सर्वजन्म-कृतपाप"
  assert conv.convert("mecheeokeâ : Debkegâj veeiehee} (efo¼er)") == "सम्पादक : अंकुर नागपाल (दिल्ली)"
  assert conv.convert("M}eskeâ-ÉÙesve meef÷hleb") == "श्लोक-द्वयेन सङ्क्षिप्तं"
  assert conv.convert("hetpevecenb Jeâefj<Ùes") == "पूजनमहं करिष्ये"
  assert conv.convert("lelkeâw¿Ùe&™heb") == "तत्कैङ्कर्यरूपं"
  assert conv.convert("lÙeòeäkee Yegòeäkee") == "त्यक्त्वा भुक्त्वा"
  assert conv.convert("efhele¸ved ovleheÝer GâOke&ieeÙe") == "पितॄन् दन्तपङ्क्ती ऊर्ध्वगाय"
  assert conv.convert("5 ² 5 · 25") == "5 × 5 = 25"
  assert conv.convert("ie=þved peeGBâ heBâmes YegòeâesefpYeâleceMveeefle ceveekäedâ") == (
    "गृह्णन् जाऊँ फँसे भुक्तोज्झितमश्नाति मनाक्"
  )
  assert decode_aps_dv("123", convert_digits=True) == "१२३"
  assert decode_aps_dv("123", convert_digits=False) == "123"


def test_walkman_chanakya_converter():
  from indic_transliteration.font_converter import (
    WalkmanChanakyaConverter,
    decode_walkman_chanakya,
  )

  conv = WalkmanChanakyaConverter()
  assert conv.convert("¶vPNh ekyu] esjs cUus dk cuk yk lsgjk]") == "“अच्छी मालन, मेरे बन्ने का बना ला सेहरा,"
  assert conv.convert("ckxs tUur xbZ ekyu esjh iwQyksa osQ fy,]") == "बागे जन्नत गई मालन मेरी फूलों के लिए,"
  assert conv.convert("iwQy u feysa rks dfy;ksa dk cuk yk lsgjkA¸") == "फूल न मिलें तो कलियों का बना ला सेहरा।”"
  assert conv.convert("dHkh&dHkh tc dksbZ fdlku ¶lk¡i&lk¡i¸ fpYykrk gqvk") == "कभी-कभी जब कोई किसान “साँप-साँप” चिल्लाता हुआ"
  assert conv.convert("ph”ksa ”k:j") == "चीज़ें ज़रूर"
  assert conv.convert("lkÄõksikÄõ 'kÄïjkpk;Z okÄ~e;") == "साङ्गोपाङ्ग शङ्कराचार्य वाङ्मय"
  assert conv.convert("i×pe dkekÂh fo\"oOQlsUk") == "पञ्चम कामान्नी विष्वक्सेन"
  assert conv.convert("fo\"oo~Qlsu i`Fko~Q Hkxoˆks/k;u Hkxo‰Drsjfi Hkk\";s¿uqDre~_") == (
    "विष्वक्सेन पृथक् भगवद्बोधायन भगवद्भक्तेरपि भाष्येऽनुक्तम्;"
  )
  assert conv.convert("ijk'kjHkêð ijkÄï˜'k prq\"VÔ izLrkoksåhFk /qzok") == (
    "पराशरभट्ट पराङ्कुश चतुष्ट्य प्रस्तावोद्गीथ ध्रुवा"
  )
  assert conv.convert("JkSr Ípkvksa ofÉltZd ¬ 'kkfUr") == "श्रौत ऋचाओं वह्निसर्जक ॐ शान्ति"
  assert decode_walkman_chanakya("123", convert_digits=True) == "१२३"
  assert decode_walkman_chanakya("123", convert_digits=False) == "123"


def test_opentype_absorbed_mark_context_subst():
  """Verify ContextSubst (type 5) + MultipleSubst mark-deletion (e.g. Arial Unicode MS
  iMatra + reph/anusvara) restores combined ि+र् / ि+ं glyphs cleanly."""
  from types import SimpleNamespace
  from indic_transliteration.font_converter.opentype_devanagari import (
    _build_gsub_glyph_to_unicode,
    decode_devanagari_visual,
  )

  # Build a minimal mock TTFont mimicking Arial Unicode MS GSUB lookups:
  # L0: rphf LigatureSubst: uni0930 + uni094D -> reph_g
  # L1: SingleSubst (absorbed anusvara): uni093F -> imatra_m
  # L2: SingleSubst (absorbed reph): uni093F -> imatra_reph
  # L3: MultipleSubst (deletion): uni0902 -> [], reph_g -> []
  # L4: ContextSubst Format 2 calling (0, L1)+(2, L3) for class [1,0,2] and (0, L2)+(2, L3) for [1,0,4]
  l0 = SimpleNamespace(
    LookupType=4,
    SubTable=[SimpleNamespace(ligatures={"uni0930": [SimpleNamespace(Component=["uni094D"], LigGlyph="reph_g")]})],
  )
  l1 = SimpleNamespace(LookupType=1, SubTable=[SimpleNamespace(mapping={"uni093F": "imatra_m"})])
  l2 = SimpleNamespace(LookupType=1, SubTable=[SimpleNamespace(mapping={"uni093F": "imatra_reph"})])
  l3 = SimpleNamespace(LookupType=2, SubTable=[SimpleNamespace(mapping={"uni0902": [], "reph_g": []})])
  r_m = SimpleNamespace(
    Class=[0, 2],
    SubstLookupRecord=[
      SimpleNamespace(SequenceIndex=0, LookupListIndex=1),
      SimpleNamespace(SequenceIndex=2, LookupListIndex=3),
    ],
  )
  r_r = SimpleNamespace(
    Class=[0, 4],
    SubstLookupRecord=[
      SimpleNamespace(SequenceIndex=0, LookupListIndex=2),
      SimpleNamespace(SequenceIndex=2, LookupListIndex=3),
    ],
  )
  st4 = SimpleNamespace(
    Format=2,
    ClassDef=SimpleNamespace(classDefs={"uni093F": 1, "uni0902": 2, "reph_g": 4}),
    SubClassSet=[None, SimpleNamespace(SubClassRule=[r_m, r_r])],
  )
  l4 = SimpleNamespace(LookupType=5, SubTable=[st4])
  gsub = SimpleNamespace(
    ScriptList=SimpleNamespace(
      ScriptRecord=[
        SimpleNamespace(
          ScriptTag="deva",
          Script=SimpleNamespace(
            DefaultLangSys=SimpleNamespace(FeatureIndex=[0, 1]),
            LangSysRecord=[],
          ),
        )
      ]
    ),
    FeatureList=SimpleNamespace(
      FeatureRecord=[
        SimpleNamespace(FeatureTag="rphf", Feature=SimpleNamespace(LookupListIndex=[0])),
        SimpleNamespace(FeatureTag="abvs", Feature=SimpleNamespace(LookupListIndex=[4])),
      ]
    ),
    LookupList=SimpleNamespace(Lookup=[l0, l1, l2, l3, l4]),
  )

  class _MockTT:
    def getBestCmap(self):
      return {0x0930: "uni0930", 0x094D: "uni094D", 0x093F: "uni093F", 0x0902: "uni0902"}

    def getGlyphOrder(self):
      return ["uni0930", "uni094D", "uni093F", "uni0902", "reph_g", "imatra_m", "imatra_reph"]

    def __contains__(self, k):
      return k == "GSUB"

    def __getitem__(self, k):
      return SimpleNamespace(table=gsub)

  g2u = _build_gsub_glyph_to_unicode(_MockTT())
  assert g2u["imatra_m"] == "िं"
  assert g2u["imatra_reph"] == "ि\ue000"
  assert decode_devanagari_visual("प्रणता" + g2u["imatra_reph"] + "तहरं", None) == "प्रणतार्तिहरं"
  assert decode_devanagari_visual("श्रीिन" + g2u["imatra_m"] + "ध", None) == "श्रीनिधिं"
  # Post-halant repha (e.g. रिसर्च् = रिसच् + _REPH_SENTINEL)
  assert decode_devanagari_visual("िरसच्\ue000", None) == "रिसर्च्"


def test_sanskrit99_and_sanskrit98_converters():
  from indic_transliteration.font_converter import (
    Sanskrit98Converter,
    Sanskrit99Converter,
    decode_sanskrit99,
  )

  c99 = Sanskrit99Converter()
  assert c99.convert(". ïI>.") == "॥ श्रीः॥"
  assert c99.convert("Aae< ztdU;{yp³aNtmaiyÊvaRidgvRkay nm>") == "ओं शतदूषण्यपक्रान्तमायिदुर्वादिगर्वकाय नमः"
  assert c99.convert("Aitmanu;zIlv&Äve;E> Aitv&Äamriv³màtapE>,") == (
    "अतिमानुषशीलवृत्तवेषैः अतिवृत्तामरविक्रमप्रतापैः।"
  )
  assert c99.convert("ða¸yaNymUNynupmSy prSy xaça>. 15.") == "श्लाघ्यान्यमून्यनुपमस्य परस्य धाम्नाः॥ १५॥"
  assert c99.convert("v¿Xvja»‚zsuxaklzatpÇ-") == "वज्रध्वजाङ्कुशसुधाकलशातपत्र-"
  assert c99.convert("TyaÔIRkraeit ivÊ;a< ùdy< tdett!.") == "त्यार्द्रीकरोति विदुषां हृदयं तदेतत्॥"
  assert c99.convert("tIw¡ sv¡") == "तीर्थं सर्वं"
  assert c99.convert("k«t sk«t! k«:[ buÏ‰va") == "कृत सकृत् कृष्ण बुद्ध्वा"
  assert decode_sanskrit99("101", devanagari_digits=False) == "101"

  c98 = Sanskrit98Converter()
  assert c98.convert(". ïImte vk…¦-U;[ mha deizkay nm>.") == "॥ श्रीमते वकुळभूषण महा देशिकाय नमः॥"
  assert c98.convert("AacayR -i− pir pUt<") == "आचार्य भक्ति परि पूतं"
  assert c98.convert("%Ì¯ŸtImupin;Tsu ingUFmwR<") == "उद्गृह्णतीमुपनिषत्सु निगूढमर्थं"
  assert c98.convert("à-avpirpi±màimit-artIs<pd>.40.") == "प्रभावपरिपक्त्रिमप्रमितिभारतीसंपदः॥४०॥"
  assert c98.convert("zuk> kei¦ zuk> ¬¯Ý>") == "शुकः केळि शुकः कॢप्तः"
  assert c98.convert("yÖeÇizorSpNde ivñmet™viSwtm!.3.") == "यद्वेत्रशिखरस्पन्दे विश्वमेतद्व्यवस्थितम्॥३॥"
  assert c98.convert("]ama kaEmairlaei´jRgit guémt< gaErvaÎƒrvaNt<") == (
    "क्षामा कौमारिलोक्तिर्जगति गुरुमतं गौरवाद्दूरवान्तं"
  )


def test_inai_and_mylai_sri_tamil_converters():
  from indic_transliteration.font_converter import (
    InaiTamilConverter,
    decode_inai_tamil,
    decode_inai_tamil_runs,
    decode_mylai_sri_tamil,
  )

  # Type0 Identity-H subset (winansi_subset=False) vs TrueType WinAnsi subset (winansi_subset=True)
  cid_conv = InaiTamilConverter(winansi_subset=False)
  win_conv = InaiTamilConverter(winansi_subset=True)
  assert cid_conv.convert("£b»bµ\x97iß") == "நாராயணனே"
  assert cid_conv.convert("©»\x9d¢Ç") == "பரதத்வ"
  assert win_conv.convert("m") == "ம்"
  assert cid_conv.convert("m") == "ஆ"
  assert decode_inai_tamil("i¯bõ", winansi_subset=False) == "மோக்ஷ"
  assert decode_mylai_sri_tamil("'") == "எ"
  assert decode_mylai_sri_tamil("ki") == "கி"
  assert decode_mylai_sri_tamil("cI") == "சீ"
  # Cross-span pre-base vowel reordering across WinAnsi (flags&4) and Type0 (flags==0) runs
  assert decode_inai_tamil_runs([("e", True), ("©¼µ£", False), ("m", True), ("π", False)]) == "பெரியநம்பி"
  assert decode_mylai_sri_tamil("'") + decode_inai_tamil_runs([("me", True), ("©¾¯bßbi»b", False), ("?", True)]) == "எம்பெருமானாரோ?"
  # Unattached WinAnsi/MacRoman 'e' before pulli-consonant decodes as எ (எத்தை, எங்கே, என்)
  assert decode_inai_tamil_runs([("e", True), ("\x85¢\x9d¢\x9e", False), ("n", True)]) == "செத்தத்தின்"
  assert decode_inai_tamil_runs([("e", True), ("¢j\x9d", False)]) == "எத்தை"
  assert decode_inai_tamil_runs([("e", True), ("\x84iy", False)]) == "எங்கே"
  assert decode_inai_tamil_runs([("e", True), ("n", True)]) == "என்"
  # Stray space shim between pre-base ை (j) and consonant (e.g. கருணை)
  assert decode_inai_tamil_runs([("y¾j", False), (" ", True), ("\x97", False)]) == "கருணை"


def test_chanakya_converter():
  from indic_transliteration.font_converter import (
    ChanakyaConverter,
    decode_chanakya,
  )

  conv = ChanakyaConverter()
  assert conv.convert("SﬂÃ—Á‚h— üÊË◊ÊŸÁ◊ÃªÈáÊ÷Í◊Ê ∑§L§áÊÿÊ") == "स्वतःसिद्धः श्रीमानमितगुणभूमा करुणया"
  assert conv.convert("ÁﬂœÊÿ ’˝rÊÔÊŒËŸ˜Ô ÁﬂÃ⁄UÁÃ ÁŸ¡ÊŒ\uf8ff‡Ê◊Á¬ ÿ—–") == "विधाय ब्रह्मादीन् वितरति निजादेशमपि यः।"
  assert conv.convert("◊È◊ÈˇÊÈŒ\uf8ff¸ﬂ\uf8ff‡Ê¢ Ã◊„◊UÁœªë¿UÊÁ◊ ‡Ê⁄UáÊ◊˜ÔH") == "मुमुक्षुर्देवेशं तमहमधिगच्छामि शरणम्॥"
  assert conv.convert("ÃS◊ÊµUrÊÔáÊÊ\uf8ff Á¬ÃÎÎáÊÊ◊\uf8ffﬂ øãº˝◊‚—") == "तस्माद्ब्रह्मणो पितॄणामेव चन्द्रमसः"
  assert conv.convert("•¬˝ÊÌÕÃÊ\uf8ff FÊàﬂÊ ÷È¢Q\uf8ff§ ‚VÔ‰UÔ‹Ê¢") == "अप्रार्थितो स्नात्वा भुंक्ते सङ्कुलां"
  assert conv.convert("ÃîÊ¢ ÃÑ¢ ÃŒŸ◊˜") == "तज्जं तल्लं तदनम्"
  assert conv.convert("Ä‹\uf8ff‡Ê— »§‹\uf8ffŸ Á„U ¬ÈŸŸ¸ﬂÃÊ¢ ÁﬂœûÊ\uf8ff–") == "क्लेशः फलेन हि पुनर्नवतां विधत्ते।"
  assert conv.convert("‚◊¤ÊŸÊ „U°Í œ⁄\uf8ffUÿÙ›ÈU") == "समझना हूँ धरेयोळु"
  assert conv.convert("¬\uf8ff˝◊‚\uf8ff •Ê¢\uf8ff ◊ÈπÊ¢\uf8ff‚\uf8ff „ÈUßZ") == "प्रेमसे ओं मुखोंसे हुईं"
  assert decode_chanakya("74", devanagari_digits=True) == "७४"
  assert decode_chanakya("74", devanagari_digits=False) == "74"


def test_arial_unicode_tamil_decoder():
  from indic_transliteration.font_converter import (
    decode_arial_unicode_tamil,
    decode_latha_pdf_tamil,
  )

  assert decode_arial_unicode_tamil("சிறப்ᾗப்பாயிரம்") == "சிறப்புப்பாயிரம்"
  assert decode_arial_unicode_tamil("திᾞகவி மங்ைக மணவாள வள்ளல் ெசந்ேதன் ᾠளித்ᾐ") == "திருகவி மங்கை மணவாள வள்ளல் செந்தேன் றுளித்து"
  assert decode_arial_unicode_tamil("ᾙᾞகவிழ் ெதன்திᾞ மாᾢᾞஞ் ேசாைல மைல ᾙகுந்தற்கு") == "முருகவிழ் தென்திரு மாலிருஞ் சோலை மலை முகுந்தற்கு"
  assert decode_arial_unicode_tamil("ஒᾞகவி கற்கிᾔம் ஞானᾙம் ᾪᾌம் உதவிᾌேம.") == "ஒருகவி கற்கினும் ஞானமும் வீடும் உதவிடுமே."
  assert decode_arial_unicode_tamil("ேபால்திாி வாராய் ரங்கலῆமீ தயாᾭந்தேவ") == "போல்திரி வாராய் ரங்கலக்ஷ்மீ தயாஸிந்தவே"
  assert decode_arial_unicode_tamil("பூᾏலை") == "பூணூலை"
  assert decode_arial_unicode_tamil("இலங்ᾁம் மாயக்ᾂத்தன் ᾆடெராளியால் ᾇᾊய ᾯேவங்கட சிῃய:") == "இலங்கும் மாயக்கூத்தன் சுடரொளியால் சூடிய ஸ்ரீவேங்கட சிஷ்ய:"
  assert decode_latha_pdf_tamil("சிறப்© பாயிரம்") == "சிறப்பு பாயிரம்"
  assert decode_latha_pdf_tamil("எம்ெப¯மானார் ¢தி ¥ல் «தல் ¬ன்றாம் ெசய்\xadள்") == "எம்பெருமானார் துதி நூல் முதல் மூன்றாம் செய்யுள்"


def test_arial_unicode_devanagari_decoder():
  from indic_transliteration.font_converter.opentype_devanagari import (
    decode_arial_unicode_devanagari,
  )

  assert decode_arial_unicode_devanagari("नमस्ते पᲱकालज्ञ पᲱकाल परायण") == "नमस्ते पञ्चकालज्ञ पञ्चकाल परायण"
  assert decode_arial_unicode_devanagari("अ᳥दलप᳑ाय िस\u1ccdैस्समाकीणर्ं धमᲀ रक्षति") == "अष्टदलपद्माय सिद्धैस्समाकीणर्ं धर्मो रक्षति"
  assert decode_arial_unicode_devanagari("तस्मा᭜प᳑ा᭜समभव᭞ᮩᳬा सवᲈ चन्ᮤाकᲆ िनᳶमतः") == "तस्मात्पद्मात्समभवद्ब्रह्मा सर्वं चन्द्रार्कौ निर्मितः"
  assert decode_arial_unicode_devanagari("कᳯठनि᳟Ქनः ᳣᭯णः यः कि᳟᭒ᰫयते श᭣दः") == "कठिनश्चिक्कनः श्लक्ष्णः यः कश्चिच्छ्रूयते शब्दः"
  assert decode_arial_unicode_devanagari("चण्डाय᳇ारपालाय सवᱷभ्योभगव\u1ccfारपालेभ्यो पᳯरमानािन") == "चण्डायद्वारपालाय सर्वेभ्योभगवद्द्वारपालेभ्यो परिमानानि"
  assert decode_arial_unicode_devanagari("िविश᳥ा᳇ैतदशᭅनानुसारेण कनाᭅटकसं᭭कृत स᭥प᭜कुमाराचायᭅ बे᭑गलूᱧ") == "विशिष्टाद्वैतदर्शनानुसारेण कर्नाटकसंस्कृत सम्पत्कुमाराचार्य बेङ्गलूरु"
  assert decode_arial_unicode_devanagari("शोधᮧब᭠ध आधुिनकिव᭄ािननां सᲳीवय᭜यिखल िन᳸द᭫येत राि᳦यसं᭭कृत") == "शोधप्रबन्ध आधुनिकविज्ञानिनां सञ्जीवयत्यखिल निर्दिश्येत राष्ट्रियसंस्कृत"


def test_walkman_and_krutidev_aliases_and_ligatures():
  from indic_transliteration.font_converter import KRUTIDEV_FONT_FAMILIES, kru2uni
  from indic_transliteration.font_converter import (
    WALKMAN_CHANAKYA_FONT_FAMILIES,
    decode_walkman_chanakya,
  )

  assert "devlys" in KRUTIDEV_FONT_FAMILIES and "krishna" in KRUTIDEV_FONT_FAMILIES
  assert "w-c-905" in WALKMAN_CHANAKYA_FONT_FAMILIES
  assert kru2uni("vfHkO;f×tr") == "अभिव्यञ्जित"
  assert decode_walkman_chanakya("ÜÓ ÜÒ ×Ó rQ") == "श्च श्व ञ्च क्त"


def test_iast_legacy_gaudiya_and_shared_helpers():
  from indic_transliteration.font_converter import matches_font_family
  from indic_transliteration.font_converter import decode_deva_supplemental
  from indic_transliteration.font_converter import to_iast
  from indic_transliteration.font_converter import (
    BALARAM_FONT_FAMILIES,
    BalaramConverter,
    TransIndicConverter,
    decode_balaram_iast,
    decode_transindic_combining,
  )

  assert matches_font_family("ABCDEF+Balaram-Bold", BALARAM_FONT_FAMILIES)
  assert not matches_font_family("ABCDEF+Walkman-Chanakya-905", ("chanakya",), exclude=("walkman",))
  assert decode_balaram_iast("Çré Kåñëa Viñëu") == "Śrī Kṛṣṇa Viṣṇu"
  assert BalaramConverter().convert("Rämänuja") == "Rāmānuja"
  assert to_iast("Çréla Kåñëa paëòita") == "Śrīla Kṛṣṇa paṇḍita"
  assert decode_transindic_combining("Rāmānujan¤ Vedārthasan≈graha") == "Rāmānujaṇ Vedārthasaṅgraha"
  assert TransIndicConverter().convert("Tiruvāymoḻi l˜") == "Tiruvāymoḻi ḻ"
  assert decode_deva_supplemental("Uø") == "ङ्क्ष"
  assert decode_deva_supplemental(" { ") == " द्ग "
  from indic_transliteration.font_converter import decode_indologist_glyph_name, decode_latex_iast
  assert decode_indologist_glyph_name("Sacute") == "Ś"
  assert decode_indologist_glyph_name("ndot") == "ṅ"
  assert decode_indologist_glyph_name("aring") == "ā"
  assert decode_indologist_glyph_name("sdotunder") == "ṣ"
  assert decode_latex_iast("M¯ım¯a ˙ms¯as¯utra .. Ks.etra") == "Mīmāṃsāsūtra 2.4.8 Kṣetra"
  assert decode_latex_iast("SIRCAR, D.C. and SHASTRI, H.P. param. namah.") == "SIRCAR, D.C. and SHASTRI, H.P. paraṃ namaḥ"
  from indic_transliteration.font_converter import decode_urwpalladioskt
  assert decode_urwpalladioskt("±×U 36,000 PA×I TIRUV°YMOîI NAMM°îV°R ŒrÁvaiÈõava") == "ĪḌU 36,000 PAḌI TIRUVĀYMOḺI NAMMĀḺVĀR Śrīvaiṣṇava"
  assert decode_urwpalladioskt("Ô Ú") == "Ṅ ṃ"


def test_velthuis_dvng_and_sd_tt_additions():
  from indic_transliteration.font_converter import decode_sd_tt
  from indic_transliteration.font_converter import decode_velthuis_dvng_glyph_names

  assert decode_sd_tt("p", full=False) == "श्च"
  assert decode_sd_tt("q", full=False) == "ह्न"
  assert decode_sd_tt("u", full=False) == "ह्व"
  assert decode_sd_tt("Ø", full=False) == "ह्ण"
  assert decode_sd_tt("¢", full=False) == "ङ्"

  assert decode_velthuis_dvng_glyph_names([
    "e", "ka", "aamatra", "da", "sha", "omatra", "avagraha", "halfdha", "ya", "aamatra", "ya", "visarga"
  ]) == "एकादशोऽध्यायः"
  assert decode_velthuis_dvng_glyph_names([
    "imatra", "tr", "sa", "halfna", "halfdha", "ya", "ma", "ca", "repha", "ya", "ematra",
    "da", "iimatra", "sha", "ma", "imatra", "halfga", "na", "ka", "aamatra", "ya", "rephaanusvara",
    " ", "ca", " ", "sha", "imatra", "k_t", "ta.", "visarga", "danda"
  ]) == "त्रिसन्ध्यमर्चयेदीशमग्निकार्यं च शक्तितः।"
  assert decode_velthuis_dvng_glyph_names([
    "ra", "aamatra", "ss_tt", "subr1", "imatra", "va", "bha", "rstroke", "ma", "nna"
  ]) == "राष्ट्रविभ्रमण"


def test_adhawin_mylai_sri_shusha_and_sanskritnew():
  from indic_transliteration.font_converter import SANSKRIT99_FONT_FAMILIES, decode_sanskrit99
  from indic_transliteration.font_converter import ShushaConverter, decode_shusha
  from indic_transliteration.font_converter import (
    AdhawinTamilConverter,
    MylaiSriConverter,
    decode_adhawin_tamil,
    decode_mylai_sri_tamil,
  )
  from indic_transliteration.font_converter import matches_font_family

  assert matches_font_family("BNILED+SanskritNew4", SANSKRIT99_FONT_FAMILIES)
  assert decode_sanskrit99("krIz pZyem prZzt< sma>") == "करीश पश्येम परश्शतं समाः"

  assert decode_adhawin_tamil("õ¨Û§Ôì½èÅ ©Óìª²Ý* ö£²Ý õ¾ªë®ìÙ ù\xadÜ\xadßªÛ*") == "இந்திரனோடு பிரமன்* ஈசன் இமையவர் எல்லாம்*"
  assert decode_adhawin_tamil("£¨Û§Ôì²Ý ªß°Ó¾¡ ½£ÌªÛ* £§ÔììÙ¡°Ü ¼®°Ü°¾± ¨Ô²ÝçëÛ*") == "சந்திரன் மாளிகை சேரும்* சதிரர்கள் வெள்ளறை நின்றாய்*"
  # Reversing MuPDF rawdict diacritic folding (¨ -> \u0308, ¯ -> \u0304):
  assert AdhawinTamilConverter().convert("ó¡\u0304½²!") == "அழகனே!"
  assert decode_adhawin_tamil("õÛ\u0308§Ôì½èÅ") == "இந்திரனோடு"

  assert decode_mylai_sri_tamil("!mEt ramaNjay nm@") == "ஸ்ரீமதே ராமாநுஜாய நம:"
  assert decode_mylai_sri_tamil("'[f{mf") == "என்னும்"
  assert MylaiSriConverter().convert("tiRpfpa]azfvarf tiRvFkEq cr]mf") == "திருப்பாணாழ்வார் திருவடிகளே சரணம்"
  assert decode_mylai_sri_tamil("SfElxymk ckfrvaftfti `sfEtakatfvai") == "ஶ்லேஷயமக சக்ரவர்த்தி அஸ்தோகாத்வரி"

  assert decode_shusha("EaI: SlaoYayamakcaËvait- AstaokaQvair Aa~oyakulaitlak") == "श्रीः श्लेषयमकचक्रवर्ति अस्तोकाध्वरि आत्रेयकुलतिलक"
  assert ShushaConverter().convert("EaIrGaunaaqadIixatsya kumaaroNa EaIvao=\\kTaQvairNaa ivaricatM") == "श्रीरघुनाथदीक्षितस्य कुमारेण श्रीवेङ्कटाध्वरिणा विरचितं"
  assert decode_shusha("p`pVo bauQaamaaodao%padxamainagamacaUDagauÉkqaa¹") == "प्रपद्ये बुधामोदोत्पादक्षमनिगमचूडागुरुकथा-"


def test_tm_tt_bamini_vanavil_suntommy_and_tscii_tamil():
  from indic_transliteration.font_converter import matches_font_family
  from indic_transliteration.font_converter import (
    BAMINI_FONT_FAMILIES,
    SUNTOMMY_FONT_FAMILIES,
    TAM_FONT_FAMILIES,
    TM_TT_FONT_FAMILIES,
    VANAVIL_FONT_FAMILIES,
    BaminiTamilConverter,
    SunTommyTamilConverter,
    TmTtTamilConverter,
    TsciiConverter,
    VanavilTamilConverter,
    decode_bamini_tamil,
    decode_suntommy_tamil,
    decode_tm_tt_tamil,
    decode_tscii_tamil,
    decode_vanavil_tamil,
  )

  # C-DAC ISM TM-TTValluvar
  assert matches_font_family("ABCDEF+TM-TTValluvarNormal", TM_TT_FONT_FAMILIES)
  assert decode_tm_tt_tamil("c B[YkRô¬u") == "ஸ்ரீ ஆளவந்தாரின்"
  assert TmTtTamilConverter().convert("EVokRY]ô] VØû]j Õû\\Y²u §ÚY¥Lû[") == "உயர்ந்தவனான யமுனைத் துறைவனின் திருவடிகளை"
  assert decode_tm_tt_tamil("û\u0308\\kRYú[") == "நிறைந்தவளே"

  # Bamini (standard + divya variant)
  assert matches_font_family("Akarathi-Plain", BAMINI_FONT_FAMILIES)
  assert matches_font_family("divya", BAMINI_FONT_FAMILIES)
  assert BaminiTamilConverter().convert("fy;g ]_j;uk; MFk;.") == "கல்ப ஸூத்ரம் ஆகும்."
  assert decode_bamini_tamil("r;Ujp ];k;Ujph; kikth[;Qh:") == "ச்ருதி ஸ்ம்ருதிர் மமைவாஜ்ஞா:"
  assert decode_bamini_tamil("bghUslf;fk;", divya_variant=True) == "பொருளடக்கம்"
  assert BaminiTamilConverter(divya_variant=True).convert("27. ntjk; - g;uhA;kz ghfk;") == "27. வேதம் - ப்ராஹ்மண பாகம்"

  # Vanavil-Avvaiyar / Shree-Lipi LT-TM
  assert matches_font_family("LT-TM-Semparuthi", VANAVIL_FONT_FAMILIES)
  assert matches_font_family("LT-TM-Nakkeran", VANAVIL_FONT_FAMILIES)
  assert decode_vanavil_tamil("$kJgant kAhÉ¤th‹ Éšÿ® elhö®") == "ஸ்ரீமதுபயவே மஹாவித்வான் வில்லூர் நடாதூர்"
  assert VanavilTamilConverter().convert("$Ãâ ÞthÄ mUË¢ brŒj") == "ஸ்ரீநிதி ஸ்வாமி அருளிச் செய்த"
  assert decode_vanavil_tamil("fUzhfuhrh®aDila És¡fîiuíl‹") == "கருணாகராசார்யனுடைய விளக்கவுரையுடன்"
  assert decode_vanavil_tamil("âu£o¡ bfh©oU¡»‹nw‹.") == "திரட்டிக் கொண்டிருக்கின்றேன்."
  assert decode_vanavil_tamil("Jâüiy KjÈš ÉtÇ¡»nw‹.") == "துதிநூலை முதலில் விவரிக்கிறேன்."

  # SunTommy / STMZH / TAB
  assert matches_font_family("SunTommy", SUNTOMMY_FONT_FAMILIES)
  assert matches_font_family("STMZH-Normal", SUNTOMMY_FONT_FAMILIES)
  assert decode_suntommy_tamil("ðô¡èÀ‹ âOò ðKè£óƒèÀ‹") == "பலன்களும் எளிய பரிகாரங்களும்"
  assert SunTommyTamilConverter().convert("èEˆ¶ ðô¡õöƒAòõ˜") == "கணித்து பலன்வழங்கியவர்"
  assert decode_suntommy_tamil("Ývî£ù «ü£Fû Mˆ¶õ£¡") == "ஆஸ்தான ஜோதிஷ வித்துவான்"
  assert decode_suntommy_tamil("ÿàøò‚gõ˜") == "ஸ்ரீஹயக்ரீவர்"

  # TSCII 1.7 alias
  assert matches_font_family("TSCMylai", TAM_FONT_FAMILIES)
  assert decode_tscii_tamil("Å¢§Ã¡¾¢»¡ÉòÐìÌõ") == "விரோதிஞானத்துக்கும்"
  assert TsciiConverter().convert("ôÃ¡÷ò¾¨ÉìÌõ, ÀÃÁ À¡¸Å¾") == "ப்ரார்த்தனைக்கும், பரம பாகவத"


def test_neonatraj_converter():
  from indic_transliteration.font_converter import (
    NEONATRAJ_FONT_FAMILIES,
    NeoNatrajConverter,
    decode_known_font_text,
    decode_neonatraj,
    matches_font_family,
  )

  assert matches_font_family("NeoNatrajMedium", NEONATRAJ_FONT_FAMILIES)
  assert matches_font_family("BRH Devanagari", NEONATRAJ_FONT_FAMILIES)
  assert decode_neonatraj("EË® œºçW½NìþÆªìŒz: EuQÂÂçzNþuÄutoæ EœtçŒæ \\çŒyuÒ-") == "अस्य पराङ्कुशमुनेः अखिललोकविदितं अपदानं जानीहि-"
  assert NeoNatrajConverter().convert("\uf045\uf0cb\uf0ae \uf09c\uf0ba\uf0e7\uf057\uf0bd\uf04e\uf0fc\uf0fe\uf0c6\uf0aa\uf0ec\uf08c\uf07a\uf03a") == "अस्य पराङ्कुशमुनेः"
  assert decode_known_font_text("NeoNatrajMedium", "TÀ‹sçzœÌæTÀÒmªîÁ®uªuo", 0) == "ग्रन्थोपसंग्रहणमूल्यमिति"












