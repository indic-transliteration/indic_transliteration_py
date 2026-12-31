//! PyO3 bindings exposing `sanscript` and `font_converter` Rust crates as
//! `indic_transliteration._core`.

use std::collections::HashMap;

use pyo3::exceptions::{PyKeyError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList, PyTuple};
use sanscript::{
    accent, all_schemes, apply_roman_numerals_for_scheme_name, apply_shortcuts_for_scheme,
    approximate_from_iso_urdu as core_approximate_from_iso_urdu,
    approximate_visargas_for_scheme_name, brahmic,
    capitalizable_get_standard_form as core_cap_standard_form, capitalizable_scheme_ids,
    delete_schwa as core_delete_schwa,
    detect as core_detect, dev_vowel_to_mark, do_vyanjana_svara_join_for_scheme_name,
    dot_for_numeric_ids_for_scheme_name, extras, fix_itrans_lazy_anusvaara as core_fix_itrans_lazy,
    fix_numbered_vargiiya_vyanjanas as core_fix_numbered_vargiiya,
    get_adjacent_syllable_index_for_scheme_name,
    get_approx_deduplicating_key as core_get_approx_dedup_key,
    get_consonant_letters_for_scheme_name, get_double_lettered as core_get_double_lettered,
    get_letters_for_scheme_name, get_numerals_for_scheme_name,
    get_standard_form as core_get_standard_form, join_post_viraama_for_scheme_name,
    join_strings_for_scheme_name, mark_off_non_indic_in_line as core_mark_off_non_indic,
    optitrans_to_lay_indian as core_optitrans_to_lay, remove_numerals_for_scheme_name,
    scheme_by_name, split_vyanjanas_and_svaras_for_scheme_name, tamil,
    transliterate_named_with_options, transliterate_with_options, unapply_shortcuts_for_scheme,
    SchemeDef, TransliterateOptions, VisargaApproximation,
};

fn scheme_def_from_py(
    name: &str,
    is_roman: bool,
    obj: &Bound<'_, PyAny>,
) -> PyResult<SchemeDef> {
    let dict = obj.cast::<PyDict>()?;
    let mut def = SchemeDef::new(name, is_roman);
    let mut alternates: Vec<(String, Vec<String>)> = Vec::new();
    let mut accented: Vec<(String, Vec<String>)> = Vec::new();
    let mut shortcuts: Vec<(String, Vec<String>)> = Vec::new();

    for (k_any, v_any) in dict.iter() {
        let group: String = k_any.extract()?;
        if group == "alternates" {
            if let Ok(sub) = v_any.cast::<PyDict>() {
                for (sk, sv) in sub.iter() {
                    let key: String = sk.extract()?;
                    let vals = extract_str_list(&sv)?;
                    alternates.push((key, vals));
                }
            }
            continue;
        }
        if group == "accented_vowel_alternates" {
            if let Ok(sub) = v_any.cast::<PyDict>() {
                for (sk, sv) in sub.iter() {
                    let key: String = sk.extract()?;
                    let vals = extract_str_list(&sv)?;
                    accented.push((key, vals));
                }
            }
            continue;
        }
        if group == "shortcuts" {
            if let Ok(sub) = v_any.cast::<PyDict>() {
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
        if let Ok(sub) = v_any.cast::<PyDict>() {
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

// ---- sanscript core ----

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

// ---- scheme_helpers ----

#[pyfunction]
fn apply_shortcuts(scheme_name: &str, data_in: &str) -> PyResult<String> {
    apply_shortcuts_for_scheme(scheme_name, data_in)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn unapply_shortcuts(scheme_name: &str, data_in: &str) -> PyResult<String> {
    unapply_shortcuts_for_scheme(scheme_name, data_in)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
#[pyo3(signature = (scheme_name, data, mode=None))]
fn approximate_visargas(scheme_name: &str, data: &str, mode: Option<i32>) -> PyResult<String> {
    let m = match mode {
        None => None,
        Some(0) => Some(VisargaApproximation::Aha),
        Some(1) => Some(VisargaApproximation::H),
        Some(other) => {
            return Err(PyValueError::new_err(format!("Unknown mode: {other}")));
        }
    };
    approximate_visargas_for_scheme_name(scheme_name, data, m)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
#[pyo3(signature = (scheme_name, data_in, omit_sam=false, omit_yrl=false, ignore_padaanta=true))]
fn fix_itrans_lazy_anusvaara(
    scheme_name: &str,
    data_in: &str,
    omit_sam: bool,
    omit_yrl: bool,
    ignore_padaanta: bool,
) -> String {
    core_fix_itrans_lazy(scheme_name, data_in, omit_sam, omit_yrl, ignore_padaanta)
}

#[pyfunction]
#[pyo3(signature = (scheme_name, text, jn_replacement="GY", t_replacement="t"))]
fn optitrans_to_lay_indian(
    scheme_name: &str,
    text: &str,
    jn_replacement: &str,
    t_replacement: &str,
) -> String {
    core_optitrans_to_lay(scheme_name, text, jn_replacement, t_replacement)
}

#[pyfunction]
#[pyo3(signature = (text, add_terminal_a=true))]
fn approximate_from_iso_urdu(text: &str, add_terminal_a: bool) -> String {
    core_approximate_from_iso_urdu(text, add_terminal_a)
}

#[pyfunction]
fn get_double_lettered(scheme_name: &str, text: &str) -> PyResult<String> {
    core_get_double_lettered(scheme_name, text)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn mark_off_non_indic_in_line(scheme_name: &str, text: &str) -> String {
    core_mark_off_non_indic(scheme_name, text)
}

#[pyfunction]
fn capitalizable_get_standard_form(scheme_name: &str, text: &str) -> PyResult<String> {
    core_cap_standard_form(scheme_name, text)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

// ---- brahmic (Devanagari + generic scheme) ----

#[pyfunction]
#[pyo3(signature = (scheme_name, text, skip_pattern=None))]
fn brahmic_split_vyanjanas_and_svaras(
    scheme_name: &str,
    text: &str,
    skip_pattern: Option<&str>,
) -> PyResult<Vec<String>> {
    let res = std::panic::catch_unwind(|| {
        split_vyanjanas_and_svaras_for_scheme_name(scheme_name, text, skip_pattern)
    });
    match res {
        Ok(Some(v)) => Ok(v),
        Ok(None) => Err(PyKeyError::new_err(format!("Unknown scheme: {scheme_name}"))),
        Err(_) => Err(PyValueError::new_err("invalid skip_pattern")),
    }
}

#[pyfunction]
fn brahmic_get_consonant_letters(scheme_name: &str, text: &str) -> PyResult<Vec<String>> {
    get_consonant_letters_for_scheme_name(scheme_name, text)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_get_adjacent_syllable_index(
    scheme_name: &str,
    start_index: i64,
    letters: Vec<String>,
    direction: i64,
    pauses_pattern: &str,
) -> PyResult<Option<usize>> {
    let res = std::panic::catch_unwind(|| {
        get_adjacent_syllable_index_for_scheme_name(
            scheme_name,
            start_index,
            &letters,
            direction,
            pauses_pattern,
        )
    });
    match res {
        Ok(Some(v)) => Ok(v),
        Ok(None) => Err(PyKeyError::new_err(format!("Unknown scheme: {scheme_name}"))),
        Err(_) => Err(PyValueError::new_err("invalid pauses_pattern")),
    }
}

#[pyfunction]
fn brahmic_join_strings(scheme_name: &str, strings: Vec<String>) -> PyResult<String> {
    join_strings_for_scheme_name(scheme_name, &strings)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_join_post_viraama(scheme_name: &str, text: &str) -> PyResult<String> {
    join_post_viraama_for_scheme_name(scheme_name, text)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_do_vyanjana_svara_join(
    scheme_name: &str,
    vyanjanaanta: &str,
    svaraadi: &str,
) -> PyResult<String> {
    let res = std::panic::catch_unwind(|| {
        do_vyanjana_svara_join_for_scheme_name(scheme_name, vyanjanaanta, svaraadi)
    });
    match res {
        Ok(Some(v)) => Ok(v),
        Ok(None) => Err(PyKeyError::new_err(format!("Unknown scheme: {scheme_name}"))),
        Err(_) => Err(PyValueError::new_err(format!("{svaraadi} is not svaraadi."))),
    }
}

#[pyfunction]
fn brahmic_get_numerals(scheme_name: &str) -> PyResult<Vec<String>> {
    get_numerals_for_scheme_name(scheme_name)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_apply_roman_numerals(scheme_name: &str, in_string: &str) -> PyResult<String> {
    apply_roman_numerals_for_scheme_name(scheme_name, in_string)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_remove_numerals(scheme_name: &str, in_string: &str) -> PyResult<String> {
    remove_numerals_for_scheme_name(scheme_name, in_string)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_dot_for_numeric_ids(scheme_name: &str, in_string: &str) -> PyResult<String> {
    dot_for_numeric_ids_for_scheme_name(scheme_name, in_string)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn brahmic_get_letters(scheme_name: &str) -> PyResult<Vec<String>> {
    get_letters_for_scheme_name(scheme_name)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn dev_remove_svaras(in_string: &str) -> String {
    brahmic::remove_svaras(in_string)
}

#[pyfunction]
fn brahmic_remove_svaras(scheme_name: &str, in_string: &str) -> PyResult<String> {
    brahmic::remove_svaras_for_scheme_name(scheme_name, in_string)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn dev_remove_punctuation(in_string: &str) -> String {
    brahmic::remove_punctuation(in_string)
}

#[pyfunction]
fn brahmic_remove_punctuation(scheme_name: &str, in_string: &str) -> PyResult<String> {
    brahmic::remove_punctuation_for_scheme_name(scheme_name, in_string)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

#[pyfunction]
fn dev_fix_lazy_visarga(data_in: &str) -> String {
    brahmic::fix_lazy_visarga(data_in)
}

#[pyfunction]
fn dev_fix_numbered_vargiiya_vyanjanas(data_in: &str) -> String {
    core_fix_numbered_vargiiya(data_in)
}

#[pyfunction]
fn dev_delete_schwa(text: &str) -> String {
    core_delete_schwa(text)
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
fn replace_terminal_anusvaara(scheme_name: &str, data_in: &str) -> PyResult<String> {
    brahmic::replace_terminal_anusvaara_for_scheme_name(scheme_name, data_in)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {scheme_name}")))
}

// ---- accent ----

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

// ---- deduplication / roman_numerals / sacred_texts / tamil_tools ----

#[pyfunction]
#[pyo3(signature = (text, encoding_scheme="devanagari"))]
fn get_approx_deduplicating_key(text: &str, encoding_scheme: &str) -> String {
    core_get_approx_dedup_key(text, encoding_scheme)
}

#[pyfunction]
#[pyo3(signature = (decimal_integer, mode=3))]
fn rn_convert_to_numeral(decimal_integer: i64, mode: i32) -> PyResult<String> {
    extras::roman_numerals::convert_to_numeral(decimal_integer, mode)
        .map_err(PyValueError::new_err)
}

#[pyfunction]
fn rn_convert_to_integer(roman_numeral: &str) -> PyResult<u32> {
    extras::roman_numerals::convert_to_integer(roman_numeral)
        .map_err(PyValueError::new_err)
}

#[pyfunction]
fn rn_use_shortenings(numeral_string: &str) -> String {
    extras::roman_numerals::use_shortenings(numeral_string)
}

#[pyfunction]
fn rn_remove_shortenings(partial_numeral: &str) -> String {
    extras::roman_numerals::remove_shortenings(partial_numeral)
}

#[pyfunction]
fn rn_roman_to_ascii(numeral_string: &str) -> String {
    extras::roman_numerals::roman_to_ascii(numeral_string)
}

#[pyfunction]
fn rn_ascii_to_roman(numeral_string: &str) -> String {
    extras::roman_numerals::ascii_to_roman(numeral_string)
}

#[pyfunction]
fn st_decode_italicized_text(text: &str) -> String {
    extras::sacred_texts_scheme::decode_italicized_text(text)
}

#[pyfunction]
fn st_decode_nonitalicized(text: &str) -> String {
    extras::sacred_texts_scheme::decode_nonitalicized(text)
}

#[pyfunction]
fn tt_soften(text: &str, pattern: &str) -> String {
    extras::tamil_tools::soften(text, pattern)
}

#[pyfunction]
fn tt_harden(text: &str, pattern: &str) -> String {
    extras::tamil_tools::harden(text, pattern)
}

#[pyfunction]
fn tt_set_tamil_soft_consonants(text: &str) -> String {
    extras::tamil_tools::set_tamil_soft_consonants(text)
}

#[pyfunction]
fn tt_fix_naive_ta_transliterations(text: &str) -> String {
    extras::tamil_tools::fix_naive_ta_transliterations(text)
}

#[pyfunction]
fn tamil_fix_mistransliterations(text: &str) -> String {
    tamil::fix_mistransliterations(text)
}

#[pyfunction]
#[pyo3(signature = (text, dest_script="DEVANAGARI", pre_options=None, source_script="TAMIL", preserve_alveolar_na_ra=true, apply_helper_postprocess=true))]
fn tamil_transliterate(
    text: &str,
    dest_script: &str,
    pre_options: Option<Vec<String>>,
    source_script: &str,
    preserve_alveolar_na_ra: bool,
    apply_helper_postprocess: bool,
) -> PyResult<String> {
    let pre = pre_options.unwrap_or_else(|| vec!["TamilTranscribe".to_string()]);
    let mode = if pre.iter().any(|o| o.eq_ignore_ascii_case("TamilTranscribeDialect")) {
        tamil::TamilTranscribeMode::TranscribeDialect
    } else if pre.iter().any(|o| o.eq_ignore_ascii_case("TamilTranscribe")) {
        tamil::TamilTranscribeMode::Transcribe
    } else {
        tamil::TamilTranscribeMode::Raw
    };
    let opts = tamil::TamilTransliterateOptions {
        source_script: source_script.to_string(),
        dest_script: dest_script.to_string(),
        mode,
        preserve_alveolar_na_ra,
        apply_helper_postprocess,
    };
    tamil::transliterate_tamil_with_options(text, &opts).map_err(PyValueError::new_err)
}

#[pyfunction]
fn tamil_manipravaalify(text: &str) -> String {
    tamil::manipravaalify(text)
}

#[pyfunction]
fn tamil_transliterate_subscripted(text: &str, dest_script: &str) -> PyResult<String> {
    tamil::transliterate_tamil_subscripted(text, dest_script)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {dest_script}")))
}

#[pyfunction]
fn tamil_transliterate_superscripted(text: &str, dest_script: &str) -> PyResult<String> {
    tamil::transliterate_tamil_superscripted(text, dest_script)
        .ok_or_else(|| PyKeyError::new_err(format!("Unknown scheme: {dest_script}")))
}

// ---- font_converter bindings ----

fn tuple_of<'py>(py: Python<'py>, items: &[&str]) -> Bound<'py, PyTuple> {
    PyTuple::new(py, items).expect("tuple")
}

fn dict_of<'py>(py: Python<'py>, pairs: &[(&str, &str)]) -> PyResult<Bound<'py, PyDict>> {
    let d = PyDict::new(py);
    for &(k, v) in pairs {
        d.set_item(k, v)?;
    }
    Ok(d)
}

#[pyfunction]
fn fc_constants<'py>(py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
    let out = PyDict::new(py);
    out.set_item("ANU_TELUGU_FONT_FAMILIES", tuple_of(py, font_converter::ANU_TELUGU_FONT_FAMILIES))?;
    out.set_item("APS_DV_FONT_FAMILIES", tuple_of(py, font_converter::APS_DV_FONT_FAMILIES))?;
    out.set_item("CHANAKYA_FONT_FAMILIES", tuple_of(py, font_converter::CHANAKYA_FONT_FAMILIES))?;
    out.set_item("CHANAKYA_CHAR_MAP", dict_of(py, font_converter::CHANAKYA_CHAR_MAP)?)?;
    out.set_item("DV_TT_FONT_FAMILIES", tuple_of(py, font_converter::DV_TT_FONT_FAMILIES))?;
    out.set_item("SD_TT_FONT_FAMILIES", tuple_of(py, font_converter::SD_TT_FONT_FAMILIES))?;
    out.set_item("SD_TT_CHAR_MAP", dict_of(py, font_converter::SD_TT_CHAR_MAP)?)?;
    out.set_item("DEVA_SUPPLEMENTAL_CHAR_MAP", dict_of(py, font_converter::DEVA_SUPPLEMENTAL_CHAR_MAP)?)?;
    out.set_item("BALARAM_FONT_FAMILIES", tuple_of(py, font_converter::BALARAM_FONT_FAMILIES))?;
    out.set_item("TRANSINDIC_FONT_FAMILIES", tuple_of(py, font_converter::TRANSINDIC_FONT_FAMILIES))?;
    out.set_item("INDOLOGIST_FONT_FAMILIES", tuple_of(py, font_converter::INDOLOGIST_FONT_FAMILIES))?;
    out.set_item("URWPALLADIOSKT_FONT_FAMILIES", tuple_of(py, font_converter::URWPALLADIOSKT_FONT_FAMILIES))?;
    out.set_item("BALARAM_CHAR_MAP", dict_of(py, font_converter::BALARAM_CHAR_MAP)?)?;
    out.set_item("URWPALLADIOSKT_CHAR_MAP", dict_of(py, font_converter::URWPALLADIOSKT_CHAR_MAP)?)?;
    out.set_item("GAUDIYA_WORD_FIXES", dict_of(py, font_converter::GAUDIYA_WORD_FIXES)?)?;
    out.set_item("UNDERDOT_MAP", dict_of(py, font_converter::UNDERDOT_MAP)?)?;
    out.set_item("OVERPRINT_MACRON_MAP", dict_of(py, font_converter::OVERPRINT_MACRON_MAP)?)?;
    out.set_item("OVERPRINT_ACUTE_MAP", dict_of(py, font_converter::OVERPRINT_ACUTE_MAP)?)?;
    out.set_item("INDOLOGIST_GLYPH_NAME_MAP", dict_of(py, font_converter::INDOLOGIST_GLYPH_NAME_MAP)?)?;
    out.set_item("KRUTIDEV_FONT_FAMILIES", tuple_of(py, font_converter::KRUTIDEV_FONT_FAMILIES))?;
    out.set_item("NEONATRAJ_FONT_FAMILIES", tuple_of(py, font_converter::NEONATRAJ_FONT_FAMILIES))?;
    out.set_item("ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP", dict_of(py, font_converter::ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP)?)?;
    out.set_item("SANSKRIT99_FONT_FAMILIES", tuple_of(py, font_converter::SANSKRIT99_FONT_FAMILIES))?;
    out.set_item("SANSKRIT98_FONT_FAMILIES", tuple_of(py, font_converter::SANSKRIT98_FONT_FAMILIES))?;
    out.set_item("SANSKRIT99_CHAR_MAP", dict_of(py, font_converter::SANSKRIT99_CHAR_MAP)?)?;
    out.set_item("SHREE_DEV7_FONT_FAMILIES", tuple_of(py, font_converter::SHREE_DEV7_FONT_FAMILIES))?;
    out.set_item("SHUSHA_FONT_FAMILIES", tuple_of(py, font_converter::SHUSHA_FONT_FAMILIES))?;
    out.set_item("SHUSHA_HALF_MAP", dict_of(py, font_converter::SHUSHA_HALF_MAP)?)?;
    out.set_item("SHUSHA_FULL_MAP", dict_of(py, font_converter::SHUSHA_FULL_MAP)?)?;
    out.set_item("VELTHUIS_DVNG_FONT_FAMILIES", tuple_of(py, font_converter::VELTHUIS_DVNG_FONT_FAMILIES))?;
    out.set_item("VELTHUIS_DVNG_GLYPH_NAME_MAP", dict_of(py, font_converter::VELTHUIS_DVNG_GLYPH_NAME_MAP)?)?;
    out.set_item("WALKMAN_CHANAKYA_FONT_FAMILIES", tuple_of(py, font_converter::WALKMAN_CHANAKYA_FONT_FAMILIES))?;
    out.set_item("TAM_FONT_FAMILIES", tuple_of(py, font_converter::TAM_FONT_FAMILIES))?;
    out.set_item("INAI_FONT_FAMILIES", tuple_of(py, font_converter::INAI_FONT_FAMILIES))?;
    out.set_item("MYLAI_SRI_FONT_FAMILIES", tuple_of(py, font_converter::MYLAI_SRI_FONT_FAMILIES))?;
    out.set_item("ADHAWIN_FONT_FAMILIES", tuple_of(py, font_converter::ADHAWIN_FONT_FAMILIES))?;
    out.set_item("TM_TT_FONT_FAMILIES", tuple_of(py, font_converter::TM_TT_FONT_FAMILIES))?;
    out.set_item("BAMINI_FONT_FAMILIES", tuple_of(py, font_converter::BAMINI_FONT_FAMILIES))?;
    out.set_item("VANAVIL_FONT_FAMILIES", tuple_of(py, font_converter::VANAVIL_FONT_FAMILIES))?;
    out.set_item("SUNTOMMY_FONT_FAMILIES", tuple_of(py, font_converter::SUNTOMMY_FONT_FAMILIES))?;
    out.set_item("SHREE_TAM_FONT_FAMILIES", tuple_of(py, font_converter::SHREE_TAM_FONT_FAMILIES))?;
    out.set_item("TAM_CHAR_MAP", dict_of(py, font_converter::TAM_CHAR_MAP)?)?;
    out.set_item("INAI_BASE_CHAR_MAP", dict_of(py, font_converter::INAI_BASE_CHAR_MAP)?)?;
    out.set_item("INAI_CID_CHAR_MAP", dict_of(py, font_converter::INAI_CID_CHAR_MAP)?)?;
    out.set_item("INAI_WINANSI_CHAR_MAP", dict_of(py, font_converter::INAI_WINANSI_CHAR_MAP)?)?;
    out.set_item("MYLAI_SRI_CHAR_MAP", dict_of(py, font_converter::MYLAI_SRI_CHAR_MAP)?)?;
    out.set_item("ADHAWIN_CHAR_MAP", dict_of(py, font_converter::ADHAWIN_CHAR_MAP)?)?;
    out.set_item("TM_TT_CHAR_MAP", dict_of(py, font_converter::TM_TT_CHAR_MAP)?)?;
    out.set_item("BAMINI_CHAR_MAP", dict_of(py, font_converter::BAMINI_CHAR_MAP)?)?;
    out.set_item("VANAVIL_CHAR_MAP", dict_of(py, font_converter::VANAVIL_CHAR_MAP)?)?;
    out.set_item("SUNTOMMY_CHAR_MAP", dict_of(py, font_converter::SUNTOMMY_CHAR_MAP)?)?;
    out.set_item("SHREE_TAM_CHAR_MAP", dict_of(py, font_converter::SHREE_TAM_CHAR_MAP)?)?;
    out.set_item("EGRANTAMIL_GLYPH_NAME_MAP", dict_of(py, font_converter::EGRANTAMIL_GLYPH_NAME_MAP)?)?;
    out.set_item("LATHA_GLYPH_NAME_MAP", dict_of(py, font_converter::LATHA_GLYPH_NAME_MAP)?)?;
    out.set_item("LATHA_PDF_LIGATURE_MAP", dict_of(py, font_converter::LATHA_PDF_LIGATURE_MAP)?)?;
    out.set_item("NIRMALA_TAMIL_GLYPH_MAP", dict_of(py, font_converter::NIRMALA_TAMIL_GLYPH_MAP)?)?;
    out.set_item("ARIAL_UNICODE_TAMIL_GLYPH_MAP", dict_of(py, font_converter::ARIAL_UNICODE_TAMIL_GLYPH_MAP)?)?;
    Ok(out)
}

#[pyfunction]
#[pyo3(signature = (font_name, families, exclude=vec![]))]
fn fc_matches_font_family(font_name: &str, families: Vec<String>, exclude: Vec<String>) -> bool {
    let fams: Vec<&str> = families.iter().map(|s| s.as_str()).collect();
    let exs: Vec<&str> = exclude.iter().map(|s| s.as_str()).collect();
    font_converter::matches_font_family(font_name, &fams, &exs)
}

#[pyfunction]
#[pyo3(signature = (text, convert_digits=false))]
fn fc_decode_aps_dv(text: &str, convert_digits: bool) -> String {
    font_converter::decode_aps_dv(text, convert_digits)
}

#[pyfunction]
#[pyo3(signature = (text, devanagari_digits=false))]
fn fc_decode_chanakya(text: &str, devanagari_digits: bool) -> String {
    font_converter::decode_chanakya(text, devanagari_digits)
}

#[pyfunction]
#[pyo3(signature = (text, vedic=false))]
fn fc_decode_dv_tt(text: &str, vedic: bool) -> String {
    font_converter::decode_dv_tt(text, vedic)
}

#[pyfunction]
#[pyo3(signature = (text, full=false))]
fn fc_decode_sd_tt(text: &str, full: bool) -> String {
    font_converter::decode_sd_tt(text, full)
}

#[pyfunction]
fn fc_decode_deva_supplemental(text: &str) -> String {
    font_converter::decode_deva_supplemental(text)
}

#[pyfunction]
fn fc_decode_indologist_glyph_name(glyph_name: &str) -> Option<&'static str> {
    font_converter::decode_indologist_glyph_name(glyph_name)
}

#[pyfunction]
fn fc_decode_urwpalladioskt(text: &str) -> String {
    font_converter::decode_urwpalladioskt(text)
}

#[pyfunction]
fn fc_decode_latex_iast(text: &str) -> String {
    font_converter::decode_latex_iast(text)
}

#[pyfunction]
fn fc_decode_balaram_iast(text: &str) -> String {
    font_converter::decode_balaram_iast(text)
}

#[pyfunction]
fn fc_decode_transindic_combining(text: &str) -> String {
    font_converter::decode_transindic_combining(text)
}

#[pyfunction]
fn fc_gaudiya_to_iast(text: &str) -> String {
    font_converter::gaudiya_to_iast(text)
}

#[pyfunction]
fn fc_kru2uni(text: &str) -> String {
    font_converter::kru2uni(text)
}

#[pyfunction]
fn fc_decode_neonatraj(text: &str) -> String {
    font_converter::decode_neonatraj(text)
}

#[pyfunction]
#[pyo3(signature = (text, is_sanskrit98=false, devanagari_digits=true))]
fn fc_decode_sanskrit99(text: &str, is_sanskrit98: bool, devanagari_digits: bool) -> String {
    font_converter::decode_sanskrit99(text, is_sanskrit98, devanagari_digits)
}

#[pyfunction]
#[pyo3(signature = (text, convert_digits=false))]
fn fc_decode_shree_dev7(text: &str, convert_digits: bool) -> String {
    font_converter::decode_shree_dev7(text, convert_digits)
}

#[pyfunction]
#[pyo3(signature = (text, devanagari_digits=false))]
fn fc_decode_shusha(text: &str, devanagari_digits: bool) -> String {
    font_converter::decode_shusha(text, devanagari_digits)
}

#[pyfunction]
fn fc_decode_velthuis_dvng_glyph_name(glyph_name: &str) -> Option<&'static str> {
    font_converter::decode_velthuis_dvng_glyph_name(glyph_name)
}

#[pyfunction]
fn fc_finalize_velthuis_dvng_text(raw: &str) -> String {
    font_converter::finalize_velthuis_dvng_text(raw)
}

#[pyfunction]
fn fc_decode_velthuis_dvng_glyph_names(glyph_names: Vec<String>) -> String {
    font_converter::decode_velthuis_dvng_glyph_names(&glyph_names)
}

#[pyfunction]
#[pyo3(signature = (text, convert_digits=false))]
fn fc_decode_walkman_chanakya(text: &str, convert_digits: bool) -> String {
    font_converter::decode_walkman_chanakya(text, convert_digits)
}

#[pyfunction]
fn fc_decode_anu_telugu(text: &str) -> String {
    font_converter::decode_anu_telugu(text)
}

#[pyfunction]
fn fc_is_anu_telugu_font(font_name: &str) -> bool {
    font_converter::is_anu_telugu_font(font_name)
}

#[pyfunction]
fn fc_decode_latha_glyph_name(glyph_name: &str) -> Option<String> {
    font_converter::decode_latha_glyph_name(glyph_name)
}

#[pyfunction]
fn fc_reorder_tamil_visual(text: &str) -> String {
    font_converter::reorder_tamil_visual(text)
}

#[pyfunction]
fn fc_decode_tam_tamil(text: &str) -> String {
    font_converter::decode_tam_tamil(text)
}

#[pyfunction]
fn fc_decode_tscii_tamil(text: &str) -> String {
    font_converter::decode_tscii_tamil(text)
}

#[pyfunction]
fn fc_decode_arial_unicode_tamil(text: &str) -> String {
    font_converter::decode_arial_unicode_tamil(text)
}

#[pyfunction]
fn fc_decode_latha_pdf_tamil(text: &str) -> String {
    font_converter::decode_latha_pdf_tamil(text)
}

#[pyfunction]
#[pyo3(signature = (text, char_map=None))]
fn fc_decode_egrantamil(text: &str, char_map: Option<HashMap<String, String>>) -> String {
    font_converter::decode_egrantamil(text, char_map.as_ref())
}

#[pyfunction]
fn fc_reorder_inai_tamil_sentinels(text: &str) -> String {
    font_converter::reorder_inai_tamil_sentinels(text)
}

#[pyfunction]
#[pyo3(signature = (text, winansi_subset=false, reorder=true))]
fn fc_decode_inai_tamil(text: &str, winansi_subset: bool, reorder: bool) -> String {
    font_converter::decode_inai_tamil(text, winansi_subset, reorder)
}

#[pyfunction]
fn fc_decode_inai_tamil_runs(runs: Vec<(String, bool)>) -> String {
    let refs: Vec<(&str, bool)> = runs.iter().map(|(s, b)| (s.as_str(), *b)).collect();
    font_converter::decode_inai_tamil_runs(&refs)
}

#[pyfunction]
fn fc_decode_mylai_sri_tamil(text: &str) -> String {
    font_converter::decode_mylai_sri_tamil(text)
}

#[pyfunction]
fn fc_decode_adhawin_tamil(text: &str) -> String {
    font_converter::decode_adhawin_tamil(text)
}

#[pyfunction]
fn fc_decode_tm_tt_tamil(text: &str) -> String {
    font_converter::decode_tm_tt_tamil(text)
}

#[pyfunction]
#[pyo3(signature = (text, divya_variant=false))]
fn fc_decode_bamini_tamil(text: &str, divya_variant: bool) -> String {
    font_converter::decode_bamini_tamil(text, divya_variant)
}

#[pyfunction]
fn fc_decode_vanavil_tamil(text: &str) -> String {
    font_converter::decode_vanavil_tamil(text)
}

#[pyfunction]
fn fc_decode_suntommy_tamil(text: &str) -> String {
    font_converter::decode_suntommy_tamil(text)
}

#[pyfunction]
fn fc_decode_shree_tam_tamil(text: &str) -> String {
    font_converter::decode_shree_tam_tamil(text)
}

#[pyfunction]
fn fc_strip_subset_prefix(font_name: &str) -> &str {
    font_converter::strip_subset_prefix(font_name)
}

#[pyfunction]
fn fc_normalize_font_family(font_name: &str) -> String {
    font_converter::normalize_font_family(font_name)
}

#[pyfunction]
#[pyo3(signature = (font_name, extra_dirs=vec![]))]
fn fc_find_system_font(font_name: &str, extra_dirs: Vec<String>) -> Option<String> {
    let refs: Vec<&str> = extra_dirs.iter().map(|s| s.as_str()).collect();
    font_converter::find_system_font(font_name, &refs)
}

#[pyfunction]
#[pyo3(signature = (text, pua_map=None))]
fn fc_decode_devanagari_visual(text: &str, pua_map: Option<HashMap<String, String>>) -> String {
    let char_map: Option<HashMap<char, String>> = pua_map.map(|m| {
        m.into_iter()
            .filter_map(|(k, v)| k.chars().next().map(|c| (c, v)))
            .collect()
    });
    font_converter::decode_devanagari_visual(text, char_map.as_ref())
}

#[pyfunction]
fn fc_decode_arial_unicode_devanagari(text: &str) -> String {
    font_converter::decode_arial_unicode_devanagari(text)
}

#[pyfunction]
fn fc_decode_adobe_uni_glyph_name(glyph_name: &str) -> Option<String> {
    font_converter::decode_adobe_uni_glyph_name(glyph_name)
}

#[pyfunction]
fn fc_parse_glyph_id_name(glyph_name: &str) -> Option<u16> {
    font_converter::parse_glyph_id_name(glyph_name)
}

#[pyfunction]
#[pyo3(signature = (font_name, text, flags=0))]
fn fc_decode_known_font_text(font_name: &str, text: &str, flags: i32) -> Option<String> {
    font_converter::decode_known_font_text(font_name, text, flags)
}

#[pyfunction]
#[pyo3(signature = (rtf, unshift_tj_offset=true, unshift_font_enc_diff_offset=true, page_break="\n\n"))]
fn fc_decode_rtf(
    rtf: &str,
    unshift_tj_offset: bool,
    unshift_font_enc_diff_offset: bool,
    page_break: &str,
) -> String {
    let opts = font_converter::RtfDecodeOptions {
        unshift_tj_offset,
        unshift_font_enc_diff_offset,
        page_break: page_break.to_string(),
    };
    font_converter::decode_rtf(rtf, &opts)
}

#[pyfunction]
#[pyo3(signature = (font_path, extra_gid_map=None))]
fn fc_build_opentype_devanagari_gid_map(
    font_path: &str,
    extra_gid_map: Option<HashMap<u16, String>>,
) -> PyResult<HashMap<u16, String>> {
    let bytes = std::fs::read(font_path)
        .map_err(|e| PyValueError::new_err(format!("Failed reading {font_path}: {e}")))?;
    Ok(font_converter::build_opentype_devanagari_gid_map(
        &bytes,
        extra_gid_map.as_ref(),
    ))
}

#[pyfunction]
fn fc_build_opentype_devanagari_pua_map(font_path: &str) -> PyResult<HashMap<String, String>> {
    let bytes = std::fs::read(font_path)
        .map_err(|e| PyValueError::new_err(format!("Failed reading {font_path}: {e}")))?;
    Ok(font_converter::build_opentype_devanagari_pua_map(&bytes)
        .into_iter()
        .map(|(k, v)| (k.to_string(), v))
        .collect())
}

#[pymodule]
fn _core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    // sanscript
    m.add_function(wrap_pyfunction!(transliterate_named, m)?)?;
    m.add_function(wrap_pyfunction!(transliterate_custom, m)?)?;
    m.add_function(wrap_pyfunction!(get_standard_form, m)?)?;
    m.add_function(wrap_pyfunction!(all_scheme_data, m)?)?;
    m.add_function(wrap_pyfunction!(dev_vowel_to_mark_map, m)?)?;
    m.add_function(wrap_pyfunction!(capitalizable_ids, m)?)?;
    m.add_function(wrap_pyfunction!(detect, m)?)?;
    m.add_function(wrap_pyfunction!(likely_dravidian, m)?)?;
    m.add_function(wrap_pyfunction!(apply_shortcuts, m)?)?;
    m.add_function(wrap_pyfunction!(unapply_shortcuts, m)?)?;
    m.add_function(wrap_pyfunction!(approximate_visargas, m)?)?;
    m.add_function(wrap_pyfunction!(fix_itrans_lazy_anusvaara, m)?)?;
    m.add_function(wrap_pyfunction!(optitrans_to_lay_indian, m)?)?;
    m.add_function(wrap_pyfunction!(approximate_from_iso_urdu, m)?)?;
    m.add_function(wrap_pyfunction!(get_double_lettered, m)?)?;
    m.add_function(wrap_pyfunction!(mark_off_non_indic_in_line, m)?)?;
    m.add_function(wrap_pyfunction!(capitalizable_get_standard_form, m)?)?;
    // brahmic
    m.add_function(wrap_pyfunction!(brahmic_split_vyanjanas_and_svaras, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_get_consonant_letters, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_get_adjacent_syllable_index, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_join_strings, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_join_post_viraama, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_do_vyanjana_svara_join, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_get_numerals, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_apply_roman_numerals, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_remove_numerals, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_dot_for_numeric_ids, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_get_letters, m)?)?;
    m.add_function(wrap_pyfunction!(dev_remove_svaras, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_remove_svaras, m)?)?;
    m.add_function(wrap_pyfunction!(dev_remove_punctuation, m)?)?;
    m.add_function(wrap_pyfunction!(brahmic_remove_punctuation, m)?)?;
    m.add_function(wrap_pyfunction!(dev_fix_lazy_visarga, m)?)?;
    m.add_function(wrap_pyfunction!(dev_fix_numbered_vargiiya_vyanjanas, m)?)?;
    m.add_function(wrap_pyfunction!(dev_delete_schwa, m)?)?;
    m.add_function(wrap_pyfunction!(fix_lazy_anusvaara, m)?)?;
    m.add_function(wrap_pyfunction!(force_lazy_anusvaara, m)?)?;
    m.add_function(wrap_pyfunction!(replace_terminal_anusvaara, m)?)?;
    // accent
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
    // dedup / extras
    m.add_function(wrap_pyfunction!(get_approx_deduplicating_key, m)?)?;
    m.add_function(wrap_pyfunction!(rn_convert_to_numeral, m)?)?;
    m.add_function(wrap_pyfunction!(rn_convert_to_integer, m)?)?;
    m.add_function(wrap_pyfunction!(rn_use_shortenings, m)?)?;
    m.add_function(wrap_pyfunction!(rn_remove_shortenings, m)?)?;
    m.add_function(wrap_pyfunction!(rn_roman_to_ascii, m)?)?;
    m.add_function(wrap_pyfunction!(rn_ascii_to_roman, m)?)?;
    m.add_function(wrap_pyfunction!(st_decode_italicized_text, m)?)?;
    m.add_function(wrap_pyfunction!(st_decode_nonitalicized, m)?)?;
    m.add_function(wrap_pyfunction!(tt_soften, m)?)?;
    m.add_function(wrap_pyfunction!(tt_harden, m)?)?;
    m.add_function(wrap_pyfunction!(tt_set_tamil_soft_consonants, m)?)?;
    m.add_function(wrap_pyfunction!(tt_fix_naive_ta_transliterations, m)?)?;
    m.add_function(wrap_pyfunction!(tamil_fix_mistransliterations, m)?)?;
    m.add_function(wrap_pyfunction!(tamil_transliterate, m)?)?;
    m.add_function(wrap_pyfunction!(tamil_manipravaalify, m)?)?;
    m.add_function(wrap_pyfunction!(tamil_transliterate_subscripted, m)?)?;
    m.add_function(wrap_pyfunction!(tamil_transliterate_superscripted, m)?)?;
    // font_converter
    m.add_function(wrap_pyfunction!(fc_constants, m)?)?;
    m.add_function(wrap_pyfunction!(fc_matches_font_family, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_aps_dv, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_chanakya, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_dv_tt, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_sd_tt, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_deva_supplemental, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_indologist_glyph_name, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_urwpalladioskt, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_latex_iast, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_balaram_iast, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_transindic_combining, m)?)?;
    m.add_function(wrap_pyfunction!(fc_gaudiya_to_iast, m)?)?;
    m.add_function(wrap_pyfunction!(fc_kru2uni, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_neonatraj, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_sanskrit99, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_shree_dev7, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_shusha, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_velthuis_dvng_glyph_name, m)?)?;
    m.add_function(wrap_pyfunction!(fc_finalize_velthuis_dvng_text, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_velthuis_dvng_glyph_names, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_walkman_chanakya, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_anu_telugu, m)?)?;
    m.add_function(wrap_pyfunction!(fc_is_anu_telugu_font, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_latha_glyph_name, m)?)?;
    m.add_function(wrap_pyfunction!(fc_reorder_tamil_visual, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_tam_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_tscii_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_arial_unicode_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_latha_pdf_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_egrantamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_reorder_inai_tamil_sentinels, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_inai_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_inai_tamil_runs, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_mylai_sri_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_adhawin_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_tm_tt_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_bamini_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_vanavil_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_suntommy_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_shree_tam_tamil, m)?)?;
    m.add_function(wrap_pyfunction!(fc_strip_subset_prefix, m)?)?;
    m.add_function(wrap_pyfunction!(fc_normalize_font_family, m)?)?;
    m.add_function(wrap_pyfunction!(fc_find_system_font, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_devanagari_visual, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_arial_unicode_devanagari, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_adobe_uni_glyph_name, m)?)?;
    m.add_function(wrap_pyfunction!(fc_parse_glyph_id_name, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_known_font_text, m)?)?;
    m.add_function(wrap_pyfunction!(fc_decode_rtf, m)?)?;
    m.add_function(wrap_pyfunction!(fc_build_opentype_devanagari_gid_map, m)?)?;
    m.add_function(wrap_pyfunction!(fc_build_opentype_devanagari_pua_map, m)?)?;
    Ok(())
}
