from unicodedata import normalize

from indic_transliteration.sanscript.schemes import roman
from indic_transliteration.sanscript.schemes import compiled_regex


def _roman(data, scheme_map, **kw):
  """Transliterate `data` with the given `scheme_map`. This function is used
  when the source scheme is a Roman scheme.

  :param data: the data to transliterate
  :param scheme_map: a dict that maps between characters in the old scheme
                     and characters in the new scheme
  """

  vowels = scheme_map.vowels
  vowel_marks = scheme_map.vowel_marks
  virama = scheme_map.virama
  consonants = scheme_map.consonants
  non_marks_viraama = scheme_map.non_marks_viraama
  ambiguous_om = scheme_map.ambiguous_om
  max_key_length_from_scheme = scheme_map.max_key_length_from_scheme
  to_roman = scheme_map.to_scheme.is_roman
  from_iso_to_brahmic = scheme_map.from_scheme.name == roman.ISO and not to_roman

  togglers = kw.pop('togglers', set())
  suspend_on = kw.pop('suspend_on', set())
  suspend_off = kw.pop('suspend_off', set())
  kw.pop('maybe_use_dravidian_variant', None)
  if kw:
    raise TypeError('Unexpected keyword argument %s' % list(kw.keys())[0])

  buf = []
  i = 0
  had_consonant = found = False
  short_a_end = hiatus_vowel_at = -1
  len_data = len(data)
  append = buf.append

  # If true, don't transliterate. The toggle token is discarded.
  toggled = False
  # If true, don't transliterate. The suspend token is retained.
  # `suspended` overrides `toggled`.
  suspended = False

  # Token lengths worth trying, by first character (see SchemeMap._make_token_lengths).
  token_lengths = scheme_map.token_lengths
  # Toggle and suspend tokens are not in the index, so with any of them set,
  # every length is tried, as before.
  try_every_length = bool(togglers or suspend_on or suspend_off)

  while i <= len_data:
    # Try the longest token that can match at `i` first, then shorter ones.
    # Usually only the lengths at which some key starts with `data[i]` are
    # tried. Every length from `max_key_length_from_scheme` down is tried
    # when toggle/suspend options are given, or at a possible ISO vowel
    # hiatus, where the token is normalized before lookup.
    #
    # If we've finished reading through `data`, then nothing is tried and
    # the loop below is skipped.
    if try_every_length or i == hiatus_vowel_at:
      lengths = range(min(max_key_length_from_scheme, len_data - i), 0, -1)
    elif i < len_data:
      lengths = token_lengths.get(data[i], ())
    else:
      lengths = ()

    for token_length in lengths:
      token = data[i:i + token_length]
      if token in togglers:
        toggled = not toggled
        i += 2  # skip over the token
        found = True  # force the token to fill up again
        break

      if token in suspend_on:
        suspended = True
      elif token in suspend_off:
        suspended = False

      if toggled or suspended:
        continue

      if i == hiatus_vowel_at:
        vowel = normalize("NFC", token.lower())
        if vowel in vowels:
          hiatus_vowel_at = -1
          if vowel in ("i", "u", "í", "ì", "ú", "ù"):
            buf.pop()  # Replace the pending colon with the independent vowel.
            append(vowels[vowel])
            i += len(token)
            found = True
            break

      # Catch the pattern CV, where C is a consonant and V is a vowel.
      # V should be rendered as a vowel mark, a.k.a. a "dependent"
      # vowel. But due to the nature of Brahmic scripts, 'a' is implicit
      # and has no vowel mark. If we see 'a', add nothing.
      if had_consonant and token in vowels:
        mark = vowel_marks.get(token, '')
        if mark:
          append(mark)
        elif to_roman:
          append(vowels[token])
        found = True

      # Catch any non_marks_viraama character, including consonants, punctuation,
      # and regular vowels. Due to the implicit 'a', we must explicitly
      # end any lingering consonants before we can handle the current
      # token.
      elif token in non_marks_viraama and not (had_consonant and token == ambiguous_om):
        if had_consonant:
          append(virama[''])
        append(non_marks_viraama[token])
        found = True

      elif token == ":" and i == short_a_end:
        append(token)
        hiatus_vowel_at = i + 1
        found = True

      if found:
        had_consonant = token in consonants
        i += len(token)
        if from_iso_to_brahmic and token in ("a", "A"):
          short_a_end = i
        break

    # We've exhausted the token; this must be some other character. Due to
    # the implicit 'a', we must explicitly end any lingering consonants
    # before we can handle the current token.
    if not found:
      if had_consonant:
        append(virama[''])
      if i < len_data:
        append(data[i])
        had_consonant = False
      i += 1

    found = False

  result = ''.join(buf)
  if not to_roman and len(scheme_map.accents) > 0:
    pattern = "([%s])([%s])" % ("".join(scheme_map.accents.values()), "".join(scheme_map.to_scheme['yogavaahas']))
    result = compiled_regex(pattern).sub("\\2\\1", result)
  
  if scheme_map.from_scheme.name in roman.CAPITALIZABLE_SCHEME_IDS:
    result = scheme_map.to_scheme.fix_om(result)

  return result