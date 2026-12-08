import regex

from indic_transliteration.sanscript.schemes import brahmic, roman


def _brahmic(data, scheme_map, **kw):
  """Transliterate `data` with the given `scheme_map`. This function is used
  when the source scheme is a Brahmic scheme.

  :param data: the data to transliterate
  :param scheme_map: a dict that maps between characters in the old scheme
                     and characters in the new scheme
  """
  if scheme_map.from_scheme.name == brahmic.GURMUKHI:
    data = brahmic.GurmukhiScheme.replace_addak(text=data)
  elif scheme_map.from_scheme.name == brahmic.BENGALI:
    data = brahmic.BengaliScheme.replace_khanda(text=data)
  elif scheme_map.from_scheme.name == brahmic.TELUGU:
    data = brahmic.TeluguScheme.replace_n(text=data)
  elif scheme_map.from_scheme.name == brahmic.KANNADA:
    data = brahmic.KannadaScheme.replace_n(text=data)
  elif scheme_map.from_scheme.name == brahmic.TAMIL_SUB:
    data = brahmic.TamilScheme.move_before_maatraa_subscripts(text=data)
  elif scheme_map.from_scheme.name == brahmic.TAMIL_SUP:
    data = brahmic.TamilScheme.move_before_maatraa_superscripts(text=data)
  vowel_marks = scheme_map.vowel_marks
  virama = scheme_map.virama
  consonants = scheme_map.consonants
  non_marks_viraama = scheme_map.non_marks_viraama
  to_roman = scheme_map.to_scheme.is_roman
  to_iso = scheme_map.to_scheme.name == roman.ISO
  after_short_a = False
  # Not always the Latin letter, e.g. in Cyrillic.
  inherent_a = scheme_map.to_scheme["vowels"]["अ"]
  max_key_length_from_scheme = scheme_map.max_key_length_from_scheme

  if to_roman and len(scheme_map.accents) > 0:
    pattern = "([%s])([%s])" % ("".join(scheme_map.from_scheme['yogavaahas']), "".join(scheme_map.accents.keys()))
    data = regex.sub(pattern, "\\2\\1", data)

  buf = []
  i = 0
  to_roman_had_consonant = found = False
  append = buf.append
  # logging.debug(pprint.pformat(scheme_map.consonants))

  # We dont just translate each brAhmic character one after another in order to prefer concise transliterations when possible - for example ज्ञ -> jn in optitrans rather than j~n.
  while i <= len(data):
    # The longest token in the source scheme has length `max_key_length_from_scheme`. Iterate
    # over `data` while taking `max_key_length_from_scheme` characters at a time. If we don`t
    # find the character group in our scheme map, lop off a character and
    # try again.
    #
    # If we've finished reading through `data`, then `token` will be empty
    # and the loop below will be skipped.
    token = data[i:i + max_key_length_from_scheme]

    while token:
      if len(token) == 1:
        if token in vowel_marks:
          append(vowel_marks[token])
          found = True
        elif token in virama:
          append(virama[token])
          found = True
        else:
          if to_roman_had_consonant:
            append(inherent_a)
          append(non_marks_viraama.get(token, token))
          found = True
      else:
        if token in vowel_marks:
          append(vowel_marks[token] or '')
          found = True
        elif token in non_marks_viraama:
          if to_roman_had_consonant:
            append(inherent_a)
          append(non_marks_viraama.get(token))
          found = True

      if found:
        to_roman_had_consonant = to_roman and token in consonants
        if to_iso:
          # ISO 15919, rule 15: distinguish vowel hiatus from the diphthongs ai and au.
          vowel = scheme_map.vowels.get(token) if token not in vowel_marks else None
          if after_short_a and vowel in ("i", "u"):
            buf[-1] = ":" + buf[-1]
          after_short_a = to_roman_had_consonant or vowel == "a"
        i += len(token)
        break        
      else:
        token = token[:-1]

    # Continuing the outer while loop.
    # We've exhausted the token; this must be some other character. Due to
    # the implicit 'a', we must explicitly end any lingering consonants
    # before we can handle the current token.
    if not found:
      if to_roman_had_consonant:
        append(next(iter(virama.values())))
      if i < len(data):
        append(data[i])
        to_roman_had_consonant = False
      i += 1

    found = False

  if to_roman_had_consonant:
    append(inherent_a)
  result = ''.join(buf)
  # Match the Keyman keyboard's ordering for subscripted halanta consonants
  # (consonant+virama+subscript, e.g. க்₃, rather than the toml concatenation's
  # க₃்). This makes the library forward output reversible as-is.
  if scheme_map.to_scheme.name == brahmic.TAMIL_SUB:
    result = brahmic.TamilScheme.move_after_virama_subscripts(text=result)
  elif scheme_map.to_scheme.name == brahmic.TAMIL_SUP:
    result = brahmic.TamilScheme.move_after_virama_superscripts(text=result)
  return result