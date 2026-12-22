"""İstatistik yardımcıları, analizler ve modeller."""
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src import analysis, config, model


# --- İstatistik yardımcıları ------------------------------------------------------
def test_cohens_d_known_value():
    a = pd.Series([2, 4, 6, 8])
    b = pd.Series([1, 3, 5, 7])
    # ortalama farkı 1, havuzlanmış std = std(a) = 2.582
    assert analysis.cohens_d(a, b) == pytest.approx(1 / a.std(), rel=1e-6)
    assert analysis.cohens_d(b, a) == pytest.approx(-1 / a.std(), rel=1e-6)


def test_cohens_d_small_groups_nan():
    assert np.isnan(analysis.cohens_d(pd.Series([1]), pd.Series([1, 2, 3])))


def test_eta_squared_bounds():
    same = [pd.Series([5, 5, 5]), pd.Series([5, 5, 5])]
    separated = [pd.Series([1, 1, 1]), pd.Series([9, 9, 9])]
    assert analysis.eta_squared(same) == 0
    assert analysis.eta_squared(separated) == pytest.approx(1.0)


@pytest.mark.parametrize("value,kind,label", [
    (0.1, "d", "İhmal edilebilir"), (0.3, "d", "Küçük"), (-0.6, "d", "Orta"),
    (1.2, "d", "Büyük"), (0.005, "eta", "İhmal edilebilir"), (0.07, "eta", "Orta"),
    (0.2, "eta", "Büyük"),
])
def test_effect_label(value, kind, label):
    assert analysis.effect_label(value, kind) == label


def test_benjamini_hochberg_matches_reference():
    p = pd.Series([0.01, 0.04, 0.03, 0.20])
    adjusted = analysis.benjamini_hochberg(p)
    expected = stats.false_discovery_control(p.to_numpy(), method="bh")
    np.testing.assert_allclose(adjusted.to_numpy(), expected)
    assert (adjusted >= p).all()


# --- Gerçek veri üzerinde analizler ------------------------------------------------
def test_overview(full):
    ov = analysis.overview(full)
    assert ov["kayit"] == 1044
    assert ov["gecme_orani"]["Portekizce"] > ov["gecme_orani"]["Matematik"]
    assert ov["finale_girmeyen"] == {"Matematik": 25, "Portekizce": 8}


def test_grade_bands_sum_to_100(full):
    assert (analysis.grade_band_distribution(full).sum().round(0) == 100).all()


def test_failures_strongest_negative_correlation(full):
    for s in config.SUBJECTS:
        corr = analysis.correlations_with_grade(full, s)
        assert corr.index[0] == "failures"
        assert corr.loc["failures", "spearman_r"] < 0


def test_compare_binary_structure(full):
    res = analysis.compare_binary(full, "Portekizce")
    assert {"cohens_d", "welch_p", "mannwhitney_p", "p_duzeltilmis"} <= set(res.columns)
    assert (res["p_duzeltilmis"] >= res["welch_p"] - 1e-12).all()
    assert res.loc["higher", "anlamli"]


def test_compare_ordinal_failures_large_effect(full):
    res = analysis.compare_ordinal(full, "Portekizce")
    assert res.index[0] == "failures"
    assert res.loc["failures", "etki"] == "Büyük"


def test_risk_score_monotonic(full):
    for s in config.SUBJECTS:
        rates = analysis.risk_score_table(full, s)["gecme_yuzde"]
        assert rates.is_monotonic_decreasing


def test_subject_comparison(full):
    sc = analysis.subject_comparison(full)
    assert sc["eslesen_ogrenci"] > 300
    assert sc["ort_fark"] > 0 and sc["paired_t_p"] < 0.001


def test_pass_rate_chi2(full):
    res = analysis.pass_rate_chi2(full, "higher", "Portekizce")
    assert res["p"] < 0.001 and 0 < res["cramers_v"] < 1


# --- Modeller -----------------------------------------------------------------------
def test_regression_beats_baseline(full):
    res = model.evaluate_regression(full, "Portekizce")
    base = res.loc[("Sadece profil", "Taban (ortalama)"), "rmse"]
    assert res.loc[("Sadece profil", "Random Forest"), "rmse"] < base
    assert res.loc[("Dönem notları ile", "Random Forest"), "r2"] > 0.8


def test_linear_coefficients_labels(full):
    coef = model.linear_coefficients(full, "Portekizce", top=5)
    assert len(coef) == 5
    assert not coef["etiket"].str.contains("_").any()


def test_pass_classifier_auc_above_chance(full):
    res = model.evaluate_pass_classifier(full, "Portekizce")
    assert res["roc_auc"] > 0.6
