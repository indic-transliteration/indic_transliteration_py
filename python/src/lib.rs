//! PyO3 bindings exposing the `sanscript` Rust crate as
//! `indic_transliteration._core`.

use pyo3::exceptions::{PyKeyError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use sanscript::{
    accent, all_schemes, brahmic, capitalizable_scheme_ids, detect as core_detect,
    dev_vowel_to_mark, get_standard_form as core_get_standard_form,
    scheme_by_name, transliterate_named_with_options, transliterate_with_options,
    SchemeDef, TransliterateOptions,
};

/// Convert a Python `Scheme` / dict into a `sanscript::SchemeDef`.
fn scheme_def_from_py(
    name: &str,
    is_roman: bool,
    obj: &Bound<'_, PyAny>,
) -> PyResult<SchemeDef> {
    let dict = obj.downcast::<PyDict>()?;
    let mut def = SchemeDef::new(name, is_roman);
    let mut alternates: Vec<(String, Vec<String>)> = Vec::new();
    let mut accented: Vec<(String, Vec<String>)> = Vec::new();
    let mut shortcuts: Vec<(String, Vec<String>)> = Vec::new();

    for (k_any, v_any) in dict.iter() {
        let group: String = k_any.extract()?;
        if group == "alternates" {
            if let Ok(sub) = v_any.downcast::<PyDict>() {
                for (sk, sv) in sub.iter() {
                    let key: String = sk.extract()?;
                    let vals = extract_str_list(&sv)?;
                    alternates.push((key, vals));
                }
            }
            continue;
        }
        if group == "accented_vowel_alternates" {
            if let Ok(sub) = v_any.downcast::<PyDict>() {
                for (sk, sv) in sub.iter() {
                    let key: String = sk.extract()?;
                    let vals = extract_str_list(&sv)?;
                    accented.push((key, vals));
                }
            }
            continue;
        }
        if group == "shortcuts" {
            if let Ok(sub) = v_any.downcast::<PyDict>() {
                let mut singles = Vec::new();
                for (sk, sv) in sub.iter() {
                    let key: String = sk.extract()?;
                    let vals = extract_str_list(&sv)?;
                    if let Ok(s) = sv.extract::<String>() {
                        singles.push((key.clone(), s));
                    }
                    shortcuts.push((key, vals));
                }
                def.groups.push((group, singles));
            }
            continue;
        }
        if let Ok(sub) = v_any.downcast::<PyDict>() {
            let mut pairs = Vec::new();
            for (sk, sv) in sub.iter() {
                if let Ok(val_s) = sv.extract::<String>() {
                    pairs.push((sk.extract::<String>()?, val_s));
                }
            }
            def.groups.push((group, pairs));
        }
    }
    def.alternates = alternates;
    def.accented_vowel_alternates = accented;
    def.shortcuts = shortcuts;
    Ok(def)
}

fn extract_str_list(obj: &Bound<'_, PyAny>) -> PyResult<Vec<String>> {
    if let Ok(s) = obj.extract::<String>() {
        return Ok(vec![s]);
    }
    if let Ok(seq) = obj.extract::<Vec<String>>() {
        return Ok(seq);
    }
    Ok(Vec::new())
}

fn build_options(
    togglers: Option<Vec<String>>,
    suspend_on: Option<Vec<String>>,
    suspend_off: Option<Vec<String>>,
    maybe_use_dravidian_variant: Option<String>,
) -> TransliterateOptions {
    TransliterateOptions {
        togglers: togglers.unwrap_or_default(),
        suspend_on: suspend_on.unwrap_or_default(),
        suspend_off: suspend_off.unwrap_or_default(),
        maybe_use_dravidian_variant,
        ..Default::default()
    }
}

/// Fast named transliteration using the compiled-in registry & cached
/// `SchemeMap`s.
#[pyfunction]
#[pyo3(signature = (data, from_scheme, to_scheme, togglers=None, suspend_on=None, suspend_off=None, maybe_use_dravidian_variant=None))]
fn transliterate_named(
    data: &str,
    from_scheme: &str,
    to_scheme: &str,
    togglers: Option<Vec<String>>,
    suspend_on: Option<Vec<String>>,
    suspend_off: Option<Vec<String>>,
    maybe_use_dravidian_variant: Option<String>,
) -> PyResult<String> {
    let opts = build_options(
        togglers,
        suspend_on,
        suspend_off,
        maybe_use_dravidian_variant,
    );
    transliterate_named_with_options(data, from_scheme, to_scheme, &opts)
        .ok_or_else(|| {
            if scheme_by_name(from_scheme).is_none() {
                PyKeyError::new_err(format!("Unknown scheme: {from_scheme}"))
            } else {
                PyKeyError::new_err(format!("Unknown scheme: {to_scheme}"))
            }
        })
}

/// Custom-scheme transliteration when either Python `Scheme` was mutated
/// or constructed dynamically.
#[pyfunction]
#[pyo3(signature = (data, from_name, from_is_roman, from_dict, to_name, to_is_roman, to_dict, togglers=None, suspend_on=None, suspend_off=None))]
#[allow(clippy::too_many_arguments)]
fn transliterate_custom(
    data: &str,
    from_name: &str,
    from_is_roman: bool,
    from_dict: &Bound<'_, PyAny>,
    to_name: &str,
    to_is_roman: bool,
    to_dict: &Bound<'_, PyAny>,
    togglers: Option<Vec<String>>,
    suspend_on: Option<Vec<String>>,
    suspend_off: Option<Vec<String>>,
) -> PyResult<String> {
    let from_def = scheme_def_from_py(from_name, from_is_roman, from_dict)?;
    let to_def = scheme_def_from_py(to_name, to_is_roman, to_dict)?;
    let opts = build_options(togglers, suspend_on, suspend_off, None);
    Ok(transliterate_with_options(data, &from_def, &to_def, &opts))
}

#[pyfunction]
fn get_standard_form(data: &str, scheme_name: &str) -> PyResult<String> {
    core_get_standard_form(data, scheme_name)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

/// Return all built-in scheme definitions as a list of
/// `(name, is_roman, groups_dict, alternates, accented_vowel_alternates, shortcuts)`.
#[pyfunction]
fn all_scheme_data<'py>(py: Python<'py>) -> PyResult<Bound<'py, PyList>> {
    let out = PyList::empty(py);
    for s in all_schemes() {
        let groups_dict = PyDict::new(py);
        for (gname, pairs) in s.groups() {
            if gname == "shortcuts" {
                continue;
            }
            let sub = PyDict::new(py);
            for (k, v) in pairs {
                sub.set_item(k, v)?;
            }
            groups_dict.set_item(gname, sub)?;
        }
        if !s.alternates.is_empty() {
            let sub = PyDict::new(py);
            for (k, vs) in &s.alternates {
                sub.set_item(k, vs)?;
            }
            groups_dict.set_item("alternates", sub)?;
        }
        if !s.accented_vowel_alternates.is_empty() {
            let sub = PyDict::new(py);
            for (k, vs) in &s.accented_vowel_alternates {
                sub.set_item(k, vs)?;
            }
            groups_dict.set_item("accented_vowel_alternates", sub)?;
        }
        if !s.shortcuts.is_empty() {
            let sub = PyDict::new(py);
            for (k, vs) in &s.shortcuts {
                if vs.len() == 1 {
                    sub.set_item(k, &vs[0])?;
                } else {
                    sub.set_item(k, vs)?;
                }
            }
            groups_dict.set_item("shortcuts", sub)?;
        }
        out.append((&s.name, s.is_roman, groups_dict))?;
    }
    Ok(out)
}

#[pyfunction]
fn dev_vowel_to_mark_map<'py>(py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
    let d = PyDict::new(py);
    for &(k, v) in dev_vowel_to_mark() {
        d.set_item(k, v)?;
    }
    Ok(d)
}

#[pyfunction]
fn capitalizable_ids() -> Vec<&'static str> {
    capitalizable_scheme_ids().to_vec()
}

// ---- detect ----

#[pyfunction]
fn detect(text: &str) -> &'static str {
    core_detect::detect(text).as_str()
}

#[pyfunction]
fn likely_dravidian(script: &str) -> bool {
    core_detect::likely_dravidian(script)
}

// ---- brahmic (Devanagari direct + named-scheme wrappers) ----

#[pyfunction]
#[pyo3(signature = (text, skip_pattern=None))]
fn dev_split_vyanjanas_and_svaras(
    text: &str,
    skip_pattern: Option<&str>,
) -> PyResult<Vec<String>> {
    let res = std::panic::catch_unwind(|| {
        brahmic::split_vyanjanas_and_svaras(text, skip_pattern)
    });
    res.map_err(|_| PyValueError::new_err("invalid skip_pattern"))
}

#[pyfunction]
fn dev_get_consonant_letters(text: &str) -> Vec<String> {
    brahmic::get_consonant_letters(text)
}

#[pyfunction]
fn dev_get_adjacent_syllable_index(
    start_index: i64,
    letters: Vec<String>,
    direction: i64,
    pauses_pattern: &str,
) -> PyResult<Option<usize>> {
    let res = std::panic::catch_unwind(|| {
        brahmic::get_adjacent_syllable_index(
            start_index,
            &letters,
            direction,
            pauses_pattern,
        )
    });
    res.map_err(|_| PyValueError::new_err("invalid pauses_pattern"))
}

#[pyfunction]
fn dev_join_strings(strings: Vec<String>) -> String {
    brahmic::join_strings(&strings)
}

#[pyfunction]
fn dev_join_post_viraama(text: &str) -> String {
    brahmic::join_post_viraama(text)
}

#[pyfunction]
fn dev_do_vyanjana_svara_join(
    vyanjanaanta: &str,
    svaraadi: &str,
) -> PyResult<String> {
    let res = std::panic::catch_unwind(|| {
        brahmic::do_vyanjana_svara_join(vyanjanaanta, svaraadi)
    });
    res.map_err(|_| PyValueError::new_err(format!("{svaraadi} is not svaraadi.")))
}

#[pyfunction]
fn dev_apply_roman_numerals(in_string: &str) -> String {
    brahmic::apply_roman_numerals(in_string)
}

#[pyfunction]
fn dev_remove_numerals(in_string: &str) -> String {
    brahmic::remove_numerals(in_string)
}

#[pyfunction]
fn dev_dot_for_numeric_ids(in_string: &str) -> String {
    brahmic::dot_for_numeric_ids(in_string)
}

#[pyfunction]
fn dev_remove_svaras(in_string: &str) -> String {
    brahmic::remove_svaras(in_string)
}

#[pyfunction]
fn dev_remove_punctuation(in_string: &str) -> String {
    brahmic::remove_punctuation(in_string)
}

#[pyfunction]
fn dev_fix_lazy_visarga(data_in: &str) -> String {
    brahmic::fix_lazy_visarga(data_in)
}

#[pyfunction]
#[pyo3(signature = (scheme_name, data_in, omit_sam=false, omit_yrl=false, ignore_padaanta=true))]
fn fix_lazy_anusvaara(
    scheme_name: &str,
    data_in: &str,
    omit_sam: bool,
    omit_yrl: bool,
    ignore_padaanta: bool,
) -> PyResult<String> {
    brahmic::fix_lazy_anusvaara_for_scheme_name(
        scheme_name,
        data_in,
        omit_sam,
        omit_yrl,
        ignore_padaanta,
    )
    .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn force_lazy_anusvaara(scheme_name: &str, data_in: &str) -> PyResult<String> {
    brahmic::force_lazy_anusvaara_for_scheme_name(scheme_name, data_in)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn replace_terminal_anusvaara(
    scheme_name: &str,
    data_in: &str,
) -> PyResult<String> {
    brahmic::replace_terminal_anusvaara_for_scheme_name(scheme_name, data_in)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

// ---- accent (Devanagari) ----

#[pyfunction]
#[pyo3(signature = (text, old_accent, new_accent=None, drop_at_first_syllable=false, retain_old_accent=false))]
fn add_accent_to_previous_syllable(
    text: &str,
    old_accent: &str,
    new_accent: Option<&str>,
    drop_at_first_syllable: bool,
    retain_old_accent: bool,
) -> String {
    accent::add_accent_to_previous_syllable(
        text,
        old_accent,
        new_accent,
        drop_at_first_syllable,
        retain_old_accent,
    )
}

#[pyfunction]
fn to_shatapatha_svara(text: &str) -> String {
    accent::to_shatapatha_svara(text)
}

#[pyfunction]
#[pyo3(signature = (text, accent_mark="᳟"))]
fn add_accent_to_end(text: &str, accent_mark: &str) -> String {
    accent::add_accent_to_end(text, accent_mark)
}

#[pyfunction]
#[pyo3(signature = (text, accent_mark="᳚"))]
fn set_diirgha_svaritas(text: &str, accent_mark: &str) -> String {
    accent::set_diirgha_svaritas(text, accent_mark)
}

#[pyfunction]
fn strip_accents(text: &str) -> String {
    accent::strip_accents(text)
}

#[pyfunction]
#[pyo3(signature = (text, max_udaatta_seq=5))]
fn detect_fake_us_accents(text: &str, max_udaatta_seq: usize) -> Vec<String> {
    accent::detect_fake_us_accents(text, max_udaatta_seq)
}

#[pyfunction]
#[pyo3(signature = (text, udatta="᳓", svarita_new="᳙", pauses=r"[।॥\n,;]+", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+", sannatara_new="", dep_svarita_new=""))]
fn to_us_accents(
    text: &str,
    udatta: &str,
    svarita_new: &str,
    pauses: &str,
    skip_pattern: &str,
    sannatara_new: &str,
    dep_svarita_new: &str,
) -> PyResult<String> {
    let params = accent::UsAccentParams {
        udatta: udatta.to_string(),
        svarita_new: svarita_new.to_string(),
        pauses: pauses.to_string(),
        skip_pattern: skip_pattern.to_string(),
        sannatara_new: sannatara_new.to_string(),
        dep_svarita_new: dep_svarita_new.to_string(),
    };
    let res = std::panic::catch_unwind(|| accent::to_us_accents(text, &params));
    res.map_err(|_| PyValueError::new_err("accent error"))
}

#[pyfunction]
#[pyo3(signature = (text, udatta="᳓", svarita="᳙", pauses=r"[।॥\n,;]+", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+", sannatara="॒", dep_svarita="᳜", udatta_new=None))]
#[allow(clippy::too_many_arguments)]
fn add_dependent_accents(
    text: &str,
    udatta: &str,
    svarita: &str,
    pauses: &str,
    skip_pattern: &str,
    sannatara: &str,
    dep_svarita: &str,
    udatta_new: Option<String>,
) -> PyResult<String> {
    let params = accent::DependentAccentParams {
        udatta: udatta.to_string(),
        svarita: svarita.to_string(),
        pauses: pauses.to_string(),
        skip_pattern: skip_pattern.to_string(),
        sannatara: sannatara.to_string(),
        dep_svarita: dep_svarita.to_string(),
        udatta_new,
    };
    let res =
        std::panic::catch_unwind(|| accent::add_dependent_accents(text, &params));
    res.map_err(|_| PyValueError::new_err("accent error"))
}

#[pyfunction]
#[pyo3(signature = (text, udatta="᳓", svarita="᳙", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+"))]
fn fix_kathaka_notation(
    text: &str,
    udatta: &str,
    svarita: &str,
    skip_pattern: &str,
) -> PyResult<String> {
    let res = std::panic::catch_unwind(|| {
        accent::fix_kathaka_notation(text, udatta, svarita, skip_pattern)
    });
    res.map_err(|_| PyValueError::new_err("accent error"))
}

#[pyfunction]
#[pyo3(signature = (text, udatta="॑", svarita="᳙", skip_pattern=r"\+\+\+\((.+?)\)\+\+\+"))]
fn from_us_to_kathaka_notation(
    text: &str,
    udatta: &str,
    svarita: &str,
    skip_pattern: &str,
) -> PyResult<String> {
    let res = std::panic::catch_unwind(|| {
        accent::from_us_to_kathaka_notation(text, udatta, svarita, skip_pattern)
    });
    res.map_err(|_| PyValueError::new_err("accent error"))
}

#[pymodule]
fn _core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(transliterate_named, m)?)?;
    m.add_function(wrap_pyfunction!(transliterate_custom, m)?)?;
    m.add_function(wrap_pyfunction!(get_standard_form, m)?)?;
    m.add_function(wrap_pyfunction!(all_scheme_data, m)?)?;
    m.add_function(wrap_pyfunction!(dev_vowel_to_mark_map, m)?)?;
    m.add_function(wrap_pyfunction!(capitalizable_ids, m)?)?;
    m.add_function(wrap_pyfunction!(detect, m)?)?;
    m.add_function(wrap_pyfunction!(likely_dravidian, m)?)?;
    m.add_function(wrap_pyfunction!(dev_split_vyanjanas_and_svaras, m)?)?;
    m.add_function(wrap_pyfunction!(dev_get_consonant_letters, m)?)?;
    m.add_function(wrap_pyfunction!(dev_get_adjacent_syllable_index, m)?)?;
    m.add_function(wrap_pyfunction!(dev_join_strings, m)?)?;
    m.add_function(wrap_pyfunction!(dev_join_post_viraama, m)?)?;
    m.add_function(wrap_pyfunction!(dev_do_vyanjana_svara_join, m)?)?;
    m.add_function(wrap_pyfunction!(dev_apply_roman_numerals, m)?)?;
    m.add_function(wrap_pyfunction!(dev_remove_numerals, m)?)?;
    m.add_function(wrap_pyfunction!(dev_dot_for_numeric_ids, m)?)?;
    m.add_function(wrap_pyfunction!(dev_remove_svaras, m)?)?;
    m.add_function(wrap_pyfunction!(dev_remove_punctuation, m)?)?;
    m.add_function(wrap_pyfunction!(dev_fix_lazy_visarga, m)?)?;
    m.add_function(wrap_pyfunction!(fix_lazy_anusvaara, m)?)?;
    m.add_function(wrap_pyfunction!(force_lazy_anusvaara, m)?)?;
    m.add_function(wrap_pyfunction!(replace_terminal_anusvaara, m)?)?;
    m.add_function(wrap_pyfunction!(add_accent_to_previous_syllable, m)?)?;
    m.add_function(wrap_pyfunction!(to_shatapatha_svara, m)?)?;
    m.add_function(wrap_pyfunction!(add_accent_to_end, m)?)?;
    m.add_function(wrap_pyfunction!(set_diirgha_svaritas, m)?)?;
    m.add_function(wrap_pyfunction!(strip_accents, m)?)?;
    m.add_function(wrap_pyfunction!(detect_fake_us_accents, m)?)?;
    m.add_function(wrap_pyfunction!(to_us_accents, m)?)?;
    m.add_function(wrap_pyfunction!(add_dependent_accents, m)?)?;
    m.add_function(wrap_pyfunction!(fix_kathaka_notation, m)?)?;
    m.add_function(wrap_pyfunction!(from_us_to_kathaka_notation, m)?)?;
    Ok(())
}
