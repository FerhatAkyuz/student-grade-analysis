"""
İstatistiksel analizler.

Bu projenin odağı "fark var mı?" sorusunu doğru sormaktır: Her grup
karşılaştırmasında uygun hipotez testi, etki büyüklüğü ve çoklu
karşılaştırma düzeltmesi (Benjamini-Hochberg) birlikte raporlanır.
Böylece "p < 0.05" tek başına bulgu sayılmaz; farkın ne kadar büyük
olduğu da gösterilir.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import config
from src.cleaning import exclude_dropouts, match_students


# ---------------------------------------------------------------------------
# Yardımcı istatistik fonksiyonları
# ---------------------------------------------------------------------------
def cohens_d(a: pd.Series, b: pd.Series) -> float:
    """İki bağımsız grup için Cohen's d (havuzlanmış standart sapma)."""
    a, b = pd.Series(a).dropna(), pd.Series(b).dropna()
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return float("nan")
    pooled = np.sqrt(((na - 1) * a.var() + (nb - 1) * b.var()) / (na + nb - 2))
    return float((a.mean() - b.mean()) / pooled) if pooled else 0.0


def eta_squared(groups: list[pd.Series]) -> float:
    """ANOVA için etki büyüklüğü: gruplar arası varyansın toplam varyansa oranı."""
    values = pd.concat(groups)
    grand = values.mean()
    ss_between = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
    ss_total = ((values - grand) ** 2).sum()
    return float(ss_between / ss_total) if ss_total else 0.0


def effect_label(d: float, kind: str = "d") -> str:
    """Cohen'in eşiklerine göre etki büyüklüğü yorumu."""
    if np.isnan(d):
        return "-"
    x = abs(d)
    cuts = (0.2, 0.5, 0.8) if kind == "d" else (0.01, 0.06, 0.14)
    if x >= cuts[2]:
        return "Büyük"
    if x >= cuts[1]:
        return "Orta"
    if x >= cuts[0]:
        return "Küçük"
    return "İhmal edilebilir"


def benjamini_hochberg(p_values: pd.Series) -> pd.Series:
    """Çoklu karşılaştırma için düzeltilmiş p-değerleri (False Discovery Rate)."""
    p = p_values.to_numpy(dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order] * n / np.arange(1, n + 1)
    adjusted = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(adjusted, 1.0)
    return pd.Series(out, index=p_values.index)


# ---------------------------------------------------------------------------
# Betimsel istatistikler
# ---------------------------------------------------------------------------
def overview(df: pd.DataFrame) -> dict:
    by = df.groupby("subject")
    clean = exclude_dropouts(df)
    return {
        "kayit": int(len(df)),
        "ders_bazinda_ogrenci": by.size().to_dict(),
        "iki_dersi_alan": int(len(match_students(df))),
        "ortalama_g3": by["G3"].mean().round(2).to_dict(),
        "ortalama_g3_finale_girenler": clean.groupby("subject")["G3"].mean().round(2).to_dict(),
        "gecme_orani": (by["passed"].mean() * 100).round(1).to_dict(),
        "finale_girmeyen": by["dropout"].sum().astype(int).to_dict(),
        "medyan_devamsizlik": by["absences"].median().to_dict(),
        "universite_hedefi_orani": round(float(df["higher"].mean() * 100), 1),
    }


def descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Derslere göre dönem notlarının betimsel istatistikleri."""
    rows = []
    for subject, g in df.groupby("subject"):
        for col in config.GRADE_COLUMNS:
            s = g[col]
            rows.append({
                "ders": subject, "not": col, "n": len(s), "ortalama": s.mean(),
                "std": s.std(), "medyan": s.median(), "min": s.min(), "max": s.max(),
                "carpiklik": stats.skew(s), "gecme_yuzde": (s >= config.PASS_GRADE).mean() * 100,
            })
    return pd.DataFrame(rows).set_index(["ders", "not"]).round(2)


def grade_band_distribution(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.crosstab(df["grade_band"], df["subject"], normalize="columns") * 100
    out = out.reindex(config.GRADE_BAND_ORDER)
    out.index.name = "not_bandi"
    return out.round(1)


def grade_progression(df: pd.DataFrame) -> pd.DataFrame:
    """Dönemler arası not değişimi ve dönem notlarının finalle korelasyonu."""
    clean = exclude_dropouts(df)
    rows = []
    for subject, g in clean.groupby("subject"):
        rows.append({
            "ders": subject,
            "G1_ort": g["G1"].mean(), "G2_ort": g["G2"].mean(), "G3_ort": g["G3"].mean(),
            "r_G1_G3": g["G1"].corr(g["G3"]), "r_G2_G3": g["G2"].corr(g["G3"]),
            "yukselen_yuzde": (g["g1_to_g3"] > 0).mean() * 100,
            "dusen_yuzde": (g["g1_to_g3"] < 0).mean() * 100,
            "ayni_yuzde": (g["g1_to_g3"] == 0).mean() * 100,
        })
    return pd.DataFrame(rows).set_index("ders").round(3)


def normality_tests(df: pd.DataFrame) -> pd.DataFrame:
    """Final notlarının normal dağılıma uygunluğu (Shapiro-Wilk ve D'Agostino)."""
    rows = []
    for subject, g in df.groupby("subject"):
        for label, data in [("tümü", g["G3"]), ("finale girenler", exclude_dropouts(g)["G3"])]:
            _, p_sw = stats.shapiro(data)
            _, p_da = stats.normaltest(data)
            rows.append({"ders": subject, "grup": label, "n": len(data),
                         "shapiro_p": p_sw, "dagostino_p": p_da,
                         "normal_mi": "Evet" if min(p_sw, p_da) > config.ALPHA else "Hayır"})
    return pd.DataFrame(rows).set_index(["ders", "grup"])


# ---------------------------------------------------------------------------
# Korelasyon
# ---------------------------------------------------------------------------
def correlations_with_grade(df: pd.DataFrame, subject: str | None = None) -> pd.DataFrame:
    """Sayısal değişkenlerin final notuyla Spearman korelasyonu (finale girenler)."""
    d = exclude_dropouts(df)
    if subject:
        d = d[d["subject"] == subject]
    cols = config.NUMERIC_FEATURES + ["alc_total", "parent_edu"]
    rows = []
    for c in cols:
        r, p = stats.spearmanr(d[c], d["G3"])
        rows.append({"degisken": c, "etiket": config.LABELS.get(c, c), "spearman_r": r, "p": p})
    out = pd.DataFrame(rows).set_index("degisken")
    out["p_duzeltilmis"] = benjamini_hochberg(out["p"])
    out["anlamli"] = out["p_duzeltilmis"] < config.ALPHA
    return out.sort_values("spearman_r", key=np.abs, ascending=False).round(4)


# ---------------------------------------------------------------------------
# Grup karşılaştırmaları
# ---------------------------------------------------------------------------
def compare_binary(df: pd.DataFrame, subject: str) -> pd.DataFrame:
    """İkili değişkenlerde iki grubun final notu karşılaştırması.

    Welch t-testi (eşit varyans varsaymaz) + Mann-Whitney U (dağılım
    varsaymaz) + Cohen's d. Finale girmeyen öğrenciler hariç tutulur.
    """
    d = exclude_dropouts(df[df["subject"] == subject])
    specs = {c: (True, False) for c in config.BINARY_YES_NO}
    specs.update({"sex": ("F", "M"), "address": ("U", "R"), "school": ("GP", "MS"),
                  "famsize": ("LE3", "GT3"), "Pstatus": ("T", "A")})
    rows = []
    for col, (a_val, b_val) in specs.items():
        a = d.loc[d[col] == a_val, "G3"]
        b = d.loc[d[col] == b_val, "G3"]
        if len(a) < 5 or len(b) < 5:
            continue
        _, p_t = stats.ttest_ind(a, b, equal_var=False)
        _, p_u = stats.mannwhitneyu(a, b)
        dval = cohens_d(a, b)
        label = config.VALUE_LABELS.get(col, {})
        rows.append({
            "degisken": col, "etiket": config.LABELS.get(col, col),
            "grup_a": label.get(a_val, "Evet" if a_val is True else a_val),
            "grup_b": label.get(b_val, "Hayır" if b_val is False else b_val),
            "n_a": len(a), "n_b": len(b), "ort_a": a.mean(), "ort_b": b.mean(),
            "fark": a.mean() - b.mean(), "welch_p": p_t, "mannwhitney_p": p_u,
            "cohens_d": dval, "etki": effect_label(dval),
        })
    out = pd.DataFrame(rows).set_index("degisken")
    out["p_duzeltilmis"] = benjamini_hochberg(out["welch_p"])
    out["anlamli"] = out["p_duzeltilmis"] < config.ALPHA
    return out.sort_values("cohens_d", key=np.abs, ascending=False).round(4)


def compare_ordinal(df: pd.DataFrame, subject: str,
                    columns: tuple[str, ...] = ("studytime", "failures", "Medu", "Fedu",
                                                "goout", "Walc", "Dalc", "health",
                                                "absence_group", "freetime", "famrel")
                    ) -> pd.DataFrame:
    """Çok gruplu değişkenler: tek yönlü ANOVA + Kruskal-Wallis + eta²."""
    d = exclude_dropouts(df[df["subject"] == subject])
    rows = []
    for col in columns:
        groups = [g["G3"] for _, g in d.groupby(col, observed=True) if len(g) >= 5]
        if len(groups) < 2:
            continue
        _, p_f = stats.f_oneway(*groups)
        _, p_k = stats.kruskal(*groups)
        eta = eta_squared(groups)
        rows.append({"degisken": col, "etiket": config.LABELS.get(col, col),
                     "grup_sayisi": len(groups), "anova_p": p_f, "kruskal_p": p_k,
                     "eta_kare": eta, "etki": effect_label(eta, "eta")})
    out = pd.DataFrame(rows).set_index("degisken")
    out["p_duzeltilmis"] = benjamini_hochberg(out["anova_p"])
    out["anlamli"] = out["p_duzeltilmis"] < config.ALPHA
    return out.sort_values("eta_kare", ascending=False).round(4)


def group_means(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Bir değişkenin her düzeyi için derslere göre ortalama final notu ve geçme oranı."""
    d = exclude_dropouts(df)
    out = d.groupby([column, "subject"], observed=True).agg(
        n=("G3", "size"), ort_G3=("G3", "mean"), gecme_yuzde=("passed", "mean"))
    out["gecme_yuzde"] *= 100
    out = out.unstack("subject")
    return out.round(2)


def pass_rate_chi2(df: pd.DataFrame, column: str, subject: str) -> dict:
    """Geçme/kalma ile kategorik değişken arasındaki ilişki: Ki-kare + Cramér's V."""
    d = df[df["subject"] == subject]
    table = pd.crosstab(d[column], d["passed"])
    chi2, p, dof, _ = stats.chi2_contingency(table)
    n = table.to_numpy().sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    return {"degisken": column, "chi2": round(float(chi2), 3), "sd": int(dof),
            "p": float(p), "cramers_v": round(float(v), 3)}


def subject_comparison(df: pd.DataFrame) -> dict:
    """Aynı öğrencilerin Matematik ve Portekizce notlarının eşleştirilmiş karşılaştırması."""
    m = match_students(df)
    m = m[~m["dropout_mat"] & ~m["dropout_por"]]
    diff = m["G3_por"] - m["G3_mat"]
    _, p_t = stats.ttest_rel(m["G3_por"], m["G3_mat"])
    _, p_w = stats.wilcoxon(m["G3_por"], m["G3_mat"])
    r, _ = stats.pearsonr(m["G3_mat"], m["G3_por"])
    return {
        "eslesen_ogrenci": int(len(m)),
        "ort_matematik": round(float(m["G3_mat"].mean()), 2),
        "ort_portekizce": round(float(m["G3_por"].mean()), 2),
        "ort_fark": round(float(diff.mean()), 2),
        "portekizcede_yuksek_yuzde": round(float((diff > 0).mean() * 100), 1),
        "paired_t_p": float(p_t),
        "wilcoxon_p": float(p_w),
        "cohens_dz": round(float(diff.mean() / diff.std()), 3),
        "iki_ders_korelasyon": round(float(r), 3),
        "ikisinden_de_kalan": int((~m["passed_mat"] & ~m["passed_por"]).sum()),
    }


def dropout_profile(df: pd.DataFrame) -> pd.DataFrame:
    """Finale girmeyen öğrencilerle diğerlerinin profil karşılaştırması."""
    cols = ["G1", "G2", "absences", "failures", "studytime", "age", "higher", "Walc"]
    out = df.groupby("dropout")[cols].mean().T
    out.columns = ["Finale giren", "Finale girmeyen"]
    out.index = [config.LABELS.get(c, c) for c in out.index]
    return out.round(2)


def risk_profile(df: pd.DataFrame, subject: str) -> pd.DataFrame:
    """Risk faktörlerine sahip olan / olmayan öğrencilerin geçme oranları."""
    d = df[df["subject"] == subject]
    factors = {
        "Geçmiş başarısızlık var": d["failures"] > 0,
        "Üniversite hedefi yok": ~d["higher"],
        "Haftada 2 saatten az çalışıyor": d["studytime"] == 1,
        "Hafta sonu alkol ≥ 4": d["Walc"] >= 4,
        "Arkadaşlarla çok sık dışarı çıkıyor (5)": d["goout"] == 5,
        "Devamsızlık 10+": d["absences"] > 10,
    }
    rows = []
    for name, mask in factors.items():
        rows.append({"faktor": name, "ogrenci": int(mask.sum()),
                     "pay_yuzde": mask.mean() * 100,
                     "gecme_var": d.loc[mask, "passed"].mean() * 100,
                     "gecme_yok": d.loc[~mask, "passed"].mean() * 100})
    out = pd.DataFrame(rows).set_index("faktor")
    out["fark_puan"] = out["gecme_var"] - out["gecme_yok"]
    return out.sort_values("fark_puan").round(1)


def risk_score_table(df: pd.DataFrame, subject: str) -> pd.DataFrame:
    """Öğrencinin taşıdığı risk faktörü sayısına göre geçme oranı."""
    d = df[df["subject"] == subject]
    score = ((d["failures"] > 0).astype(int) + (~d["higher"]).astype(int)
             + (d["studytime"] == 1).astype(int) + (d["Walc"] >= 4).astype(int)
             + (d["absences"] > 10).astype(int))
    out = d.groupby(score.clip(upper=3))["passed"].agg(["size", "mean"])
    out.columns = ["ogrenci", "gecme_yuzde"]
    out["gecme_yuzde"] *= 100
    out.index = [f"{i}" if i < 3 else "3+" for i in out.index]
    out.index.name = "risk_faktoru_sayisi"
    return out.round(1)
