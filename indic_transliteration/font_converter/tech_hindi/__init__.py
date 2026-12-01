import os.path

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter.dv_tt import decode_dv_tt


class DVTTVedicConverter(Converter):
    """Converter for C-DAC ``DV-TTVedicNormal`` legacy text.

    Uses the pure-Python :func:`indic_transliteration.font_converter.dv_tt.decode_dv_tt`
    decoder by default (no browser or Selenium required). Pass ``use_selenium=True``
    (or a ``debugger_address``) to fall back to the legacy HTML/ChromeDriver wrapper.
    """

    def set_browser(self, debugger_address=None):
        from selenium import webdriver
        from selenium.webdriver.chrome import options

        opts = options.Options()
        opts.headless = True
        if debugger_address is not None:
            opts.add_experimental_option("debuggerAddress", debugger_address)
        self.browser = webdriver.Chrome(options=opts)

    def __init__(self, debugger_address=None, use_selenium=False):
        self.use_selenium = use_selenium or (debugger_address is not None)
        self.browser = None
        if self.use_selenium:
            self.set_browser(debugger_address=debugger_address)
            self.browser.get(
                "file://"
                + os.path.join(
                    os.path.dirname(__file__),
                    "data",
                    "DV-TTVedicNormal ==_ यूनिकोड परिवर्तित्र.html",
                )
            )

    def convert(self, text):
        if not self.use_selenium:
            return decode_dv_tt(text, vedic=True)
        import regex
        from selenium.webdriver.common.by import By

        input_box = self.browser.find_element(by=By.ID, value="legacy_text")
        convert_button = self.browser.find_element(by=By.NAME, value="converter")
        text = regex.sub("ÉS", "॒", text)
        text = regex.sub("ÉM", "॑", text)
        input_box.send_keys(text)
        convert_button.click()
        output_box = self.browser.find_element(by=By.ID, value="unicode_text")
        out_text = output_box.get_attribute("value")
        return out_text


