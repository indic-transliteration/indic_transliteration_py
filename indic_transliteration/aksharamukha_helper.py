"""Phonetic Tamil transliteration & Maṇipravāḷa repair backed by `sanscript` Rust (`_core`)."""

import codecs
import logging
import os

from indic_transliteration import _core


def fix_mistransliterations(text):
  return _core.tamil_fix_mistransliterations(text)


def transliterate_tamil(
  text,
  dest_script="DEVANAGARI",
  aksharamukha_pre_options=("TamilTranscribe",),
  aksharamukha_post_options=(),
  source_script="TAMIL",
  *,
  preserve_alveolar_na_ra=True,
  apply_helper_postprocess=True,
):
  pre_opts = list(aksharamukha_pre_options) if aksharamukha_pre_options is not None else ["TamilTranscribe"]
  return _core.tamil_transliterate(
    text,
    dest_script=dest_script,
    pre_options=pre_opts,
    source_script=source_script,
    preserve_alveolar_na_ra=preserve_alveolar_na_ra,
    apply_helper_postprocess=apply_helper_postprocess,
  )


def convert_file(source_path, dest_path, source_script, dest_script, pre_options=(), post_options=()):
  from indic_transliteration import sanscript

  logging.info("\nTransliterating (%s > %s) %s to %s", source_script, dest_script, source_path, dest_path)
  os.makedirs(os.path.dirname(dest_path), exist_ok=True)
  with codecs.open(source_path, "r", "utf-8") as in_file, codecs.open(dest_path, "w", "utf-8") as out_file:
    text = in_file.read()
    while text:
      if source_script.upper() == "TAMIL":
        out_text = transliterate_tamil(text, dest_script, pre_options, post_options)
      elif not pre_options and not post_options:
        out_text = sanscript.transliterate(text, _from=source_script.lower(), _to=dest_script.lower())
      else:
        import aksharamukha.transliterate
        out_text = aksharamukha.transliterate.process(
          src=source_script,
          tgt=dest_script,
          txt=text,
          nativize=True,
          pre_options=list(pre_options),
          post_options=list(post_options),
        )
      out_file.write(out_text)
      if source_path != dest_path:
        text = in_file.read()
      else:
        break


def manipravaalify(text):
  return _core.tamil_manipravaalify(text)
