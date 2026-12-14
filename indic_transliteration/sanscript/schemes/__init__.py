from enum import IntEnum
import itertools
import regex

from indic_transliteration import _core

dev_vowel_to_mark_map = _core.dev_vowel_to_mark_map()


class VisargaApproximation(IntEnum):
  AHA = 0
  H = 1


_compiled_regexes = {}


def compiled_regex(pattern):
  compiled = _compiled_regexes.get(pattern)
  if compiled is None:
    compiled = _compiled_regexes[pattern] = regex.compile(pattern)
  return compiled


def _as_list(value):
  if isinstance(value, (list, tuple)):
    return list(value)
  return [value]


class _TrackingList(list):
  __slots__ = ("_parent",)

  def __init__(self, parent, items):
    super().__init__(items)
    self._parent = parent

  def append(self, item):
    self._parent._dirty = True
    super().append(item)

  def extend(self, iterable):
    self._parent._dirty = True
    super().extend(iterable)

  def __setitem__(self, idx, val):
    self._parent._dirty = True
    super().__setitem__(idx, val)


class _TrackingDict(dict):
  __slots__ = ("_parent",)

  def __init__(self, parent, mapping):
    wrapped = {
      k: (_TrackingList(parent, v) if isinstance(v, list) else v)
      for k, v in mapping.items()
    }
    super().__init__(wrapped)
    self._parent = parent

  def __setitem__(self, k, v):
    self._parent._dirty = True
    if isinstance(v, list) and not isinstance(v, _TrackingList):
      v = _TrackingList(self._parent, v)
    super().__setitem__(k, v)

  def __delitem__(self, k):
    self._parent._dirty = True
    super().__delitem__(k)

  def setdefault(self, k, default=None):
    if k not in self:
      self._parent._dirty = True
      if isinstance(default, list) and not isinstance(default, _TrackingList):
        default = _TrackingList(self._parent, default)
    return super().setdefault(k, default)

  def update(self, *args, **kwargs):
    self._parent._dirty = True
    super().update(*args, **kwargs)

  def clear(self):
    self._parent._dirty = True
    super().clear()


class Scheme(dict):
  """Scheme wrapper backed by the `sanscript` Rust crate (`_core`)."""

  def __init__(self, data=None, is_roman=True, name=None, _builtin=False):
    wrapped = {}
    for k, v in (data or {}).items():
      if isinstance(v, dict):
        wrapped[k] = _TrackingDict(self, v)
      else:
        wrapped[k] = v
    super(Scheme, self).__init__(wrapped)
    self.is_roman = is_roman
    self.name = name
    self._dirty = not _builtin
    self.long_vowels = [self["vowels"][x] for x in "आईऊॠएऐओऔ" if x in self.get("vowels", {})]

  def __setitem__(self, k, v):
    self._dirty = True
    if isinstance(v, dict) and not isinstance(v, _TrackingDict):
      v = _TrackingDict(self, v)
    super().__setitem__(k, v)

  def setdefault(self, k, default=None):
    if k not in self:
      self._dirty = True
      if isinstance(default, dict) and not isinstance(default, _TrackingDict):
        default = _TrackingDict(self, default)
    return super().setdefault(k, default)

  def __delitem__(self, k):
    self._dirty = True
    super().__delitem__(k)

  def update(self, *args, **kwargs):
    self._dirty = True
    super().update(*args, **kwargs)

  def apply_shortcuts(self, data_in):
    if self.name and not self._dirty:
      return _core.apply_shortcuts(self.name, data_in)
    if "shortcuts" in self:
      for key, shortcut in self["shortcuts"].items():
        for alt in _as_list(shortcut):
          if key in alt:
            data_in = data_in.replace(alt, key)
          data_in = data_in.replace(key, alt)
    return data_in

  def unapply_shortcuts(self, data_in):
    if self.name and not self._dirty:
      return _core.unapply_shortcuts(self.name, data_in)
    if "shortcuts" in self:
      for key, shortcut in self["shortcuts"].items():
        for alt in _as_list(shortcut):
          if alt in key:
            data_in = data_in.replace(key, alt)
          data_in = data_in.replace(alt, key)
    return data_in

  def fix_lazy_anusvaara_except_padaantas(self, data_in, omit_sam, omit_yrl):
    lines = data_in.split("\n")
    lines_out = []
    for line in lines:
      initial_space = "".join(itertools.takewhile(str.isspace, line))
      final_space = "".join(itertools.takewhile(str.isspace, line[::-1]))
      words = line.split()
      fixed_words = []
      for word in words:
        if word[-1] == "ं":
          fixed_words.append(self.fix_lazy_anusvaara(word[:-1], omit_sam=omit_sam, omit_yrl=omit_yrl, ignore_padaanta=False) + word[-1])
        else:
          fixed_words.append(self.fix_lazy_anusvaara(word, omit_sam=omit_sam, omit_yrl=omit_yrl, ignore_padaanta=False))
      lines_out.append("%s%s%s" % (initial_space, " ".join(fixed_words), final_space))
    return "\n".join(lines_out)

  def fix_lazy_anusvaara(self, data_in, omit_sam=False, omit_yrl=False, ignore_padaanta=True):
    if self.name and not self._dirty:
      return _core.fix_lazy_anusvaara(self.name, data_in, omit_sam, omit_yrl, ignore_padaanta)
    from indic_transliteration import sanscript
    if ignore_padaanta:
      return self.fix_lazy_anusvaara_except_padaantas(data_in=data_in, omit_sam=omit_sam, omit_yrl=omit_yrl)
    data_out = sanscript.transliterate(data=data_in, _from=self.name, _to=sanscript.DEVANAGARI)
    data_out = sanscript.SCHEMES[sanscript.DEVANAGARI].fix_lazy_anusvaara(data_in=data_out, omit_sam=omit_sam, omit_yrl=omit_yrl)
    return sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)

  def approximate_visargas(self, data, mode=VisargaApproximation.H):
    if self.name and not self._dirty and (mode is None or mode in (VisargaApproximation.AHA, VisargaApproximation.H)):
      return _core.approximate_visargas(self.name, data, None if mode is None else int(mode))
    raise NotImplementedError()

  def replace_terminal_anusvaara(self, data_in):
    if self.name and not self._dirty:
      return _core.replace_terminal_anusvaara(self.name, data_in)
    from indic_transliteration import sanscript
    data_out = sanscript.transliterate(data=data_in, _from=self.name, _to=sanscript.DEVANAGARI)
    if data_out.endswith("ं"):
      data_out = data_out[:-1] + "म्"
      return sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)
    return data_in

  def force_lazy_anusvaara(self, data_in):
    if self.name and not self._dirty:
      return _core.force_lazy_anusvaara(self.name, data_in)
    from indic_transliteration import sanscript
    data_out = sanscript.transliterate(data=data_in, _from=self.name, _to=sanscript.DEVANAGARI)
    data_out = sanscript.SCHEMES[sanscript.DEVANAGARI].force_lazy_anusvaara(data_in=data_out)
    return sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)

  def from_devanagari(self, data):
    return _core.transliterate_named(data, "devanagari", self.name)
