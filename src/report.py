"""
Analiz tablolarını CSV'ye aktarır ve bulguları içeren Markdown raporu yazar.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import analysis, config, model


def _fmt(v) -> str:
    if isinstance(v, bool):
        return "✔" if v else ""
    if isinstance(v, float):
        if pd.isna(v):
            return ""
        if abs(v) < 0.001 and v != 0:
            return f"{v:.1e}"
        return f"{v:,.0f}" if v.is_integer() and abs(v) >= 1 else f"{v:,.3f}".rstrip("0").rstrip(".")
    return str(v)


def _md_table(df: pd.DataFrame, index: bool = True) -> str:
    data = df.reset_index() if index else df.copy()
    data.columns = [" / ".join(map(str, c)) if isinstance(c, tuple) else str(c)
                    for c in data.columns]
    lines = ["| " + " | ".join(data.columns) + " |",
             "| " + " | ".join("---" for _ in data.columns) + " |"]
    for row in data.itertuples(index=False):
        lines.append("| " + " | ".join(_fmt(v) for v in row) + " |")
    return "\n".join(lines)


def build_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    tables = {
        "betimsel_istatistikler": analysis.descriptive_stats(df),
        "not_bantlari": analysis.grade_band_distribution(df),
        "donemler_arasi_degisim": analysis.grade_progression(df),
        "normallik_testleri": analysis.normality_tests(df),
        "finale_girmeyen_profili": analysis.dropout_profile(df),
    }
    for s in config.SUBJECTS:
        key = "mat" if s == "Matematik" else "por"
        tables[f"korelasyonlar_{key}"] = analysis.correlations_with_grade(df, s)
        tables[f"ikili_karsilastirmalar_{key}"] = analysis.compare_binary(df, s)
        tables[f"cok_gruplu_karsilastirmalar_{key}"] = analysis.compare_ordinal(df, s)
        tables[f"risk_faktorleri_{key}"] = analysis.risk_profile(df, s)
        tables[f"risk_skoru_{key}"] = analysis.risk_score_table(df, s)
        tables[f"model_regresyon_{key}"] = model.evaluate_regression(df, s)
    return tables


def export_tables(tables: dict[str, pd.DataFrame], out_dir: Path = config.TABLES_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(out_dir / f"{name}.csv", encoding="utf-8")


def build_report(df: pd.DataFrame, tables: dict[str, pd.DataFrame], info: dict) -> str:
    ov = analysis.overview(df)
    sc = analysis.subject_comparison(df)
    clf = [model.evaluate_pass_classifier(df, s) for s in config.SUBJECTS]
    def r2(key: str, scenario: str) -> float:
        return float(tables[f"model_regresyon_{key}"].loc[(scenario, "Random Forest"), "r2"])

    cols_bin = ["etiket", "grup_a", "grup_b", "ort_a", "ort_b", "cohens_d", "etki",
                "p_duzeltilmis", "anlamli"]
    cols_ord = ["etiket", "grup_sayisi", "eta_kare", "etki", "p_duzeltilmis", "anlamli"]

    lines = [
        "# 🎓 Öğrenci Başarısı – İstatistiksel Analiz Raporu",
        "",
        "> Bu rapor `python main.py` komutuyla otomatik üretilmiştir.",
        "",
        "## 1. Veri",
        "",
        "| | Matematik | Portekizce |",
        "| --- | --- | --- |",
        f"| Öğrenci | {info['ders_bazinda']['Matematik']} | {info['ders_bazinda']['Portekizce']} |",
        f"| Final notu 0 | {info['g3_sifir']['Matematik']} | {info['g3_sifir']['Portekizce']} |",
        f"| Finale girmeyen (G3=0, G2>0) | {info['finale_girmeyen']['Matematik']} | {info['finale_girmeyen']['Portekizce']} |",
        f"| Ortalama final notu | {ov['ortalama_g3']['Matematik']} | {ov['ortalama_g3']['Portekizce']} |",
        f"| Ortalama (finale girenler) | {ov['ortalama_g3_finale_girenler']['Matematik']} | {ov['ortalama_g3_finale_girenler']['Portekizce']} |",
        f"| Geçme oranı (G3 ≥ 10) | %{ov['gecme_orani']['Matematik']} | %{ov['gecme_orani']['Portekizce']} |",
        "",
        f"Eksik değer yok. İki dersi de alan **{info['iki_derste_eslesen']}** öğrenci, "
        "veri setinin yazarlarının önerdiği 13 demografik sütunla eşleştirildi.",
        "",
        "## 2. Betimsel İstatistikler",
        "",
        _md_table(tables["betimsel_istatistikler"]),
        "",
        _md_table(tables["not_bantlari"]),
        "",
        "### Normallik",
        "",
        _md_table(tables["normallik_testleri"]),
        "",
        "Final notları normal dağılmıyor (sola çarpık, 0'da yığılma). Bu yüzden her "
        "parametrik testin (t-testi, ANOVA) yanında dağılım varsaymayan karşılığı "
        "(Mann-Whitney U, Kruskal-Wallis) da raporlandı; sonuçlar tutarlı.",
        "",
        "### Dönemler arası",
        "",
        _md_table(tables["donemler_arasi_degisim"]),
        "",
        "### Finale girmeyen öğrenciler",
        "",
        _md_table(tables["finale_girmeyen_profili"]),
        "",
        "Finale girmeyen öğrencilerin devamsızlığı **0** görünüyor; muhtemelen okulu bıraktıkları "
        "için devamsızlık kaydı tutulmamış. Bu öğrenciler not ortalaması ve grup "
        "karşılaştırmalarında hariç tutuldu.",
        "",
    ]
    for i, s in enumerate(config.SUBJECTS):
        key = "mat" if s == "Matematik" else "por"
        lines += [
            f"## {3 + i}. {s}",
            "",
            "### Sayısal değişkenler – final notu korelasyonu (Spearman)",
            "",
            _md_table(tables[f"korelasyonlar_{key}"]),
            "",
            "### İkili değişkenler (Welch t-testi + Cohen's d, BH düzeltmeli p)",
            "",
            _md_table(tables[f"ikili_karsilastirmalar_{key}"][cols_bin]),
            "",
            "### Çok gruplu değişkenler (ANOVA + η², BH düzeltmeli p)",
            "",
            _md_table(tables[f"cok_gruplu_karsilastirmalar_{key}"][cols_ord]),
            "",
            "### Risk faktörleri",
            "",
            _md_table(tables[f"risk_faktorleri_{key}"]),
            "",
            _md_table(tables[f"risk_skoru_{key}"]),
            "",
        ]
    lines += [
        "## 5. Aynı Öğrenci, İki Ders",
        "",
        "| Metrik | Değer |",
        "| --- | --- |",
        f"| Eşleşen öğrenci (ikisinde de finale giren) | {sc['eslesen_ogrenci']} |",
        f"| Ortalama: Matematik / Portekizce | {sc['ort_matematik']} / {sc['ort_portekizce']} |",
        f"| Ortalama fark | +{sc['ort_fark']} puan (Portekizce lehine) |",
        f"| Portekizcede daha yüksek alan | %{sc['portekizcede_yuksek_yuzde']} |",
        f"| Eşleştirilmiş t-testi p | {sc['paired_t_p']:.1e} |",
        f"| Wilcoxon p | {sc['wilcoxon_p']:.1e} |",
        f"| Etki büyüklüğü (Cohen's dz) | {sc['cohens_dz']} |",
        f"| İki dersin notları arasındaki korelasyon | r = {sc['iki_ders_korelasyon']} |",
        "",
        "## 6. Tahmin Modelleri",
        "",
        "### Final notu (regresyon, 5 katlı çapraz doğrulama)",
        "",
        "**Matematik**",
        "",
        _md_table(tables["model_regresyon_mat"]),
        "",
        "**Portekizce**",
        "",
        _md_table(tables["model_regresyon_por"]),
        "",
        "### Doğrusal modelin en etkili değişkenleri (Portekizce, sadece profil)",
        "",
        _md_table(model.linear_coefficients(df, "Portekizce")),
        "",
        "### Geçer / kalır (lojistik regresyon, sadece profil)",
        "",
        _md_table(pd.DataFrame(clf).set_index("ders")),
        "",
        f"Dönem notları olmadan, sadece öğrenci profiliyle final notundaki değişimin "
        f"Matematikte %{r2('mat', 'Sadece profil') * 100:.0f}'ü, Portekizcede "
        f"%{r2('por', 'Sadece profil') * 100:.0f}'u açıklanabiliyor. Bu düşük görünse de "
        "dönem başında riskli öğrenciyi tespit etmek için anlamlı bir sinyal. Dönem notları "
        f"eklendiğinde R² {r2('por', 'Dönem notları ile'):.2f}–{r2('mat', 'Dönem notları ile'):.2f}"
        " aralığına çıkıyor; ancak o noktada müdahale için geç kalınmış olabilir.",
        "",
    ]
    return "\n".join(lines)


def write_report(df: pd.DataFrame, info: dict, path: Path = config.REPORT_PATH) -> Path:
    tables = build_tables(df)
    export_tables(tables)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_report(df, tables, info), encoding="utf-8")
    return path
