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


def manipravaalify(text, *, use_neural=False, markdown=False, model_dir=None, int8=False):
  """Restore mangled Sanskrit forms in Devanāgarī Maṇipravāḷa text.

  When `use_neural=True`, delegates to the `manipravaalifier` ONNX + dual-FST CLI
  (falling back to the legacy `sanscript` lookup table if the binary is unavailable).
  """
  if use_neural:
    return manipravaalify_neural(text, markdown=markdown, model_dir=model_dir, int8=int8)
  return _core.tamil_manipravaalify(text)


def manipravaalify_neural(text, *, markdown=False, model_dir=None, passes=1, int8=False):
  """Restore mangled Sanskrit in Maṇipravāḷa text using the `manipravaalifier` Rust/ONNX CLI."""
  import shutil
  import subprocess

  bin_path = shutil.which("manipravaalifier")
  if not bin_path:
    cand = os.path.expanduser("~/gitland/indic-transliteration/manipravaalifier/target/release/manipravaalifier")
    if os.path.isfile(cand):
      bin_path = cand
  if not bin_path:
    logging.warning("manipravaalifier binary not found on PATH; falling back to legacy lookup table")
    return _core.tamil_manipravaalify(text)

  cmd = [bin_path, "run", "--passes", str(passes)]
  if markdown:
    cmd.append("--markdown")
  if model_dir:
    cmd.extend(["--model-dir", str(model_dir)])
  if int8:
    cmd.append("--int8")
  res = subprocess.run(cmd, input=text, text=True, capture_output=True, check=True)
  return res.stdout
