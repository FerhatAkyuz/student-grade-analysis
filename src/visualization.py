"""
Grafikler ve özet dashboard.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src import analysis, config, model  # noqa: E402
from src.cleaning import exclude_dropouts  # noqa: E402


def _style() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": config.GRID_COLOR,
        "axes.labelcolor": config.TEXT_SECONDARY,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlecolor": config.TEXT_PRIMARY,
        "axes.titlelocation": "left",
        "xtick.color": config.TEXT_SECONDARY,
        "ytick.color": config.TEXT_SECONDARY,
        "grid.color": config.GRID_COLOR,
        "axes.grid.axis": "y",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


# ---------------------------------------------------------------------------
# Grafikler
# ---------------------------------------------------------------------------
def plot_grade_distribution(df: pd.DataFrame, ax: plt.Axes) -> None:
    """Derslere göre final notu dağılımı (yüzde), geçme sınırı çizgisiyle."""
    bins = np.arange(-0.5, 21, 1)
    for subject, color in config.SUBJECT_COLORS.items():
        g = df.loc[df["subject"] == subject, "G3"]
        ax.hist(g, bins=bins, weights=np.ones(len(g)) / len(g) * 100, alpha=0.6, color=color,
                label=f"{subject} (ort. {g.mean():.1f})", edgecolor="white")
    ax.axvline(config.PASS_GRADE - 0.5, color=config.TEXT_PRIMARY, ls="--", lw=1.2)
    ax.text(config.PASS_GRADE - 0.3, ax.get_ylim()[1] * 0.92, "geçme sınırı (10)", fontsize=9,
            color=config.TEXT_PRIMARY)
    ax.annotate("Finale girmeyenler\n(G3 = 0)", xy=(0, 6), xytext=(1.5, 11), fontsize=8.5,
                color=config.TEXT_SECONDARY, arrowprops={"arrowstyle": "->", "color": "#999"})
    ax.yaxis.set_major_locator(mticker.MultipleLocator(4))
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_xticks(range(0, 21, 2))
    ax.set_xlabel("Final notu (0-20)")
    ax.set_title("Final Notu Dağılımı")
    ax.legend(frameon=False)


def plot_pass_rates(df: pd.DataFrame, ax: plt.Axes) -> None:
    band = analysis.grade_band_distribution(df)
    colors = [config.COLOR_FAIL, "#f2a600", "#4fb3d9", "#257de0", config.COLOR_PASS]
    left = np.zeros(len(band.columns))
    for (name, row), color in zip(band.iterrows(), colors):
        ax.barh(band.columns, row.values, left=left, color=color, label=name, height=0.55)
        for i, (lv, v) in enumerate(zip(left, row.values)):
            if v >= 5:
                ax.text(lv + v / 2, i, f"%{v:.0f}", ha="center", va="center", color="white",
                        fontsize=9, weight="bold")
        left += row.values
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_title("Not Bantlarına Göre Dağılım")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=5, frameon=False,
              fontsize=8.5)


def plot_effect_sizes(df: pd.DataFrame, ax: plt.Axes, subject: str = "Portekizce") -> None:
    """İkili değişkenlerde Cohen's d (anlamlı olanlar koyu)."""
    res = analysis.compare_binary(df, subject).sort_values("cohens_d")
    colors = [(config.COLOR_PASS if d > 0 else config.COLOR_FAIL) if sig else config.COLOR_NEUTRAL
              for d, sig in zip(res["cohens_d"], res["anlamli"])]
    labels = [f"{e}: {a} vs {b}" for e, a, b in zip(res["etiket"], res["grup_a"], res["grup_b"])]
    ax.barh(labels, res["cohens_d"], color=colors, height=0.65)
    for x in (-0.5, -0.2, 0.2, 0.5, 0.8):
        ax.axvline(x, color=config.GRID_COLOR, lw=1, zorder=0)
    ax.axvline(0, color=config.TEXT_SECONDARY, lw=1)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.set_xlabel("Cohen's d  (0,2 küçük · 0,5 orta · 0,8 büyük)")
    ax.set_title(f"{subject}: Grupların Final Notu Farkı (Etki Büyüklüğü)")
    ax.text(0.99, 0.02, "Gri: düzeltilmiş p ≥ 0,05 (anlamlı değil)", transform=ax.transAxes,
            ha="right", fontsize=8, color=config.TEXT_SECONDARY)


def plot_correlations(df: pd.DataFrame, ax: plt.Axes) -> None:
    corr = pd.DataFrame({s: analysis.correlations_with_grade(df, s)["spearman_r"]
                         for s in config.SUBJECTS})
    corr = corr.reindex(corr.mean(axis=1).sort_values().index)
    corr.index = [config.LABELS.get(c, c) for c in corr.index]
    y = np.arange(len(corr))
    h = 0.38
    for i, (subject, color) in enumerate(config.SUBJECT_COLORS.items()):
        ax.barh(y + (i - 0.5) * h, corr[subject], h, color=color, label=subject)
    ax.axvline(0, color=config.TEXT_SECONDARY, lw=1)
    ax.set_yticks(y, corr.index, fontsize=9)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("Final notuyla Spearman korelasyonu")
    ax.set_title("Sayısal Değişkenlerin Final Notuyla İlişkisi")
    ax.legend(frameon=False, loc="lower right")


def plot_factor_means(df: pd.DataFrame, ax: plt.Axes, column: str, xlabels: dict | None = None,
                      title: str | None = None) -> None:
    """Bir değişkenin düzeylerine göre ortalama final notu (95% güven aralığıyla)."""
    d = exclude_dropouts(df)
    sns.pointplot(data=d, x=column, y="G3", hue="subject", ax=ax, errorbar=("ci", 95),
                  palette=config.SUBJECT_COLORS, dodge=0.25, markers="o", capsize=0.08)
    if xlabels:
        ax.set_xticks(range(len(xlabels)), list(xlabels.values()))
    ax.set_xlabel(config.LABELS.get(column, column))
    ax.set_ylabel("Ortalama final notu")
    ax.set_title(title or f"{config.LABELS.get(column, column)} ve Final Notu")
    ax.legend(title=None, frameon=False)


def plot_risk_score(df: pd.DataFrame, ax: plt.Axes) -> None:
    tables = {s: analysis.risk_score_table(df, s) for s in config.SUBJECTS}
    x = np.arange(len(tables["Portekizce"]))
    w = 0.38
    for i, (subject, color) in enumerate(config.SUBJECT_COLORS.items()):
        t = tables[subject]
        bars = ax.bar(x + (i - 0.5) * w, t["gecme_yuzde"], w, color=color, label=subject)
        ax.bar_label(bars, labels=[f"%{v:.0f}" for v in t["gecme_yuzde"]], fontsize=8.5,
                     color=config.TEXT_SECONDARY, padding=2)
    ax.set_xticks(x, tables["Portekizce"].index)
    ax.set_xlabel("Risk faktörü sayısı (başarısızlık geçmişi, üniversite hedefi yok, "
                  "<2 saat çalışma, yoğun alkol, 10+ devamsızlık)", fontsize=8.5)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_ylim(0, 110)
    ax.set_title("Risk Faktörü Sayısına Göre Geçme Oranı")
    ax.legend(frameon=False, loc="upper right")


def plot_period_scatter(df: pd.DataFrame, ax: plt.Axes) -> None:
    d = df[df["subject"] == "Matematik"]
    colors = np.where(d["dropout"], config.COLOR_FAIL, config.COLOR_MATH)
    jitter = np.random.default_rng(0).uniform(-0.2, 0.2, (2, len(d)))
    ax.scatter(d["G2"] + jitter[0], d["G3"] + jitter[1], c=colors, s=14, alpha=0.6)
    ax.plot([0, 20], [0, 20], color=config.TEXT_SECONDARY, ls="--", lw=1)
    ax.set_xlabel("2. dönem notu (G2)")
    ax.set_ylabel("Final notu (G3)")
    ax.set_title("Matematik: 2. Dönem ve Final Notu")
    ax.grid(axis="x", visible=True)
    ax.text(0.3, 1.5, "Finale girmeyenler", color=config.COLOR_FAIL, fontsize=9)


def plot_subject_pairs(df: pd.DataFrame, ax: plt.Axes) -> None:
    from src.cleaning import match_students
    m = match_students(df)
    m = m[~m["dropout_mat"] & ~m["dropout_por"]]
    counts = m.groupby(["G3_mat", "G3_por"]).size().reset_index(name="n")
    ax.scatter(counts["G3_mat"], counts["G3_por"], s=counts["n"] * 18, color=config.COLOR_POR,
               alpha=0.55, edgecolor="white")
    ax.plot([0, 20], [0, 20], color=config.TEXT_SECONDARY, ls="--", lw=1)
    ax.text(3, 17, "Portekizce daha yüksek", fontsize=9, color=config.TEXT_SECONDARY)
    ax.text(13, 4, "Matematik daha yüksek", fontsize=9, color=config.TEXT_SECONDARY)
    ax.set_xlim(-0.5, 20.5)
    ax.set_ylim(-0.5, 20.5)
    ax.set_xlabel("Matematik final notu")
    ax.set_ylabel("Portekizce final notu")
    ax.grid(axis="x", visible=True)
    ax.set_title(f"Aynı Öğrencinin İki Dersteki Notu (n={len(m)})")


def plot_model_results(df: pd.DataFrame, ax: plt.Axes, subject: str = "Portekizce") -> None:
    res = model.evaluate_regression(df, subject).reset_index()
    colors = {"Taban (ortalama)": config.COLOR_NEUTRAL, "Doğrusal regresyon": config.COLOR_MATH,
              "Random Forest": config.COLOR_PASS}
    scenarios = res["senaryo"].unique()
    x = np.arange(len(scenarios))
    w = 0.26
    for i, (name, color) in enumerate(colors.items()):
        vals = res[res["model"] == name].set_index("senaryo").reindex(scenarios)["r2"].clip(lower=0)
        bars = ax.bar(x + (i - 1) * w, vals, w, color=color, label=name)
        ax.bar_label(bars, labels=[f"{v:.2f}" for v in vals], fontsize=8.5,
                     color=config.TEXT_SECONDARY, padding=2)
    ax.set_xticks(x, scenarios)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("R² (5 katlı çapraz doğrulama)")
    ax.set_title(f"{subject}: Final Notu Tahmini")
    ax.legend(frameon=False, loc="upper left")


def plot_coefficients(df: pd.DataFrame, ax: plt.Axes, subject: str = "Portekizce") -> None:
    coef = model.linear_coefficients(df, subject, top=12).iloc[::-1]
    colors = [config.COLOR_PASS if c > 0 else config.COLOR_FAIL for c in coef["katsayi"]]
    ax.barh(coef["etiket"], coef["katsayi"], color=colors, height=0.65)
    ax.axvline(0, color=config.TEXT_SECONDARY, lw=1)
    ax.grid(axis="x", visible=True)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.set_xlabel("Final notuna etkisi (puan, diğer değişkenler sabitken)")
    ax.set_title(f"{subject}: Doğrusal Modelin En Etkili Değişkenleri")


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
def _kpi(ax: plt.Axes, title: str, value: str, sub: str, color: str) -> None:
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color="#f6f8fb"))
    ax.add_patch(plt.Rectangle((0, 0), 0.025, 1, transform=ax.transAxes, color=color))
    ax.text(0.08, 0.72, title, fontsize=10, color=config.TEXT_SECONDARY, transform=ax.transAxes)
    ax.text(0.08, 0.36, value, fontsize=19, weight="bold", color=config.TEXT_PRIMARY,
            transform=ax.transAxes)
    ax.text(0.08, 0.12, sub, fontsize=8.5, color=config.TEXT_SECONDARY, transform=ax.transAxes)


def create_dashboard(df: pd.DataFrame, path: Path) -> Path:
    ov = analysis.overview(df)
    sc = analysis.subject_comparison(df)
    reg = model.evaluate_regression(df, "Portekizce")

    fig = plt.figure(figsize=(18, 11))
    gs = fig.add_gridspec(3, 4, height_ratios=[0.36, 1, 1.1], hspace=0.45, wspace=0.45,
                          top=0.88, left=0.07, right=0.97)
    fig.suptitle("Öğrenci Başarısı – İstatistiksel Analiz", x=0.07, y=0.97, ha="left",
                 fontsize=22, weight="bold", color=config.TEXT_PRIMARY)
    fig.text(0.07, 0.925, f"{ov['kayit']:,} kayıt · 2 Portekiz lisesi · Matematik ve Portekizce"
             f" · {ov['iki_dersi_alan']} öğrenci iki dersi de alıyor".replace(",", "."),
             fontsize=11, color=config.TEXT_SECONDARY)
    _kpi(fig.add_subplot(gs[0, 0]), "Geçme oranı – Matematik",
         f"%{ov['gecme_orani']['Matematik']}", f"Ortalama {ov['ortalama_g3']['Matematik']} / 20",
         config.COLOR_MATH)
    _kpi(fig.add_subplot(gs[0, 1]), "Geçme oranı – Portekizce",
         f"%{ov['gecme_orani']['Portekizce']}", f"Ortalama {ov['ortalama_g3']['Portekizce']} / 20",
         config.COLOR_POR)
    _kpi(fig.add_subplot(gs[0, 2]), "Aynı öğrencide fark", f"+{sc['ort_fark']} puan",
         f"Portekizce lehine (Cohen's dz = {sc['cohens_dz']})", config.COLOR_PASS)
    r2 = reg.loc[("Sadece profil", "Random Forest"), "r2"]
    _kpi(fig.add_subplot(gs[0, 3]), "Profilden tahmin (R²)", f"{r2:.2f}",
         "Dönem notları olmadan, Portekizce", config.COLOR_FAIL)

    plot_grade_distribution(df, fig.add_subplot(gs[1, :2]))
    plot_risk_score(df, fig.add_subplot(gs[1, 2:]))
    plot_effect_sizes(df, fig.add_subplot(gs[2, :2]))
    plot_model_results(df, fig.add_subplot(gs[2, 2:]))

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=105, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def create_all_figures(df: pd.DataFrame, out_dir: Path = config.FIGURES_DIR) -> list[Path]:
    _style()
    out_dir.mkdir(parents=True, exist_ok=True)
    edu = config.VALUE_LABELS["edu"]
    specs = [
        ("01_final_notu_dagilimi.png", (11, 5.5), lambda ax: plot_grade_distribution(df, ax)),
        ("02_not_bantlari.png", (11, 4), lambda ax: plot_pass_rates(df, ax)),
        ("03_korelasyonlar.png", (10, 7), lambda ax: plot_correlations(df, ax)),
        ("04_etki_buyuklukleri_portekizce.png", (11, 6.5),
         lambda ax: plot_effect_sizes(df, ax, "Portekizce")),
        ("05_etki_buyuklukleri_matematik.png", (11, 6.5),
         lambda ax: plot_effect_sizes(df, ax, "Matematik")),
        ("06_gecmis_basarisizlik.png", (9, 5.5),
         lambda ax: plot_factor_means(df, ax, "failures")),
        ("07_calisma_suresi.png", (9, 5.5),
         lambda ax: plot_factor_means(df, ax, "studytime", config.VALUE_LABELS["studytime"])),
        ("08_anne_egitimi.png", (9, 5.5),
         lambda ax: plot_factor_means(df, ax, "Medu", edu)),
        ("09_hafta_sonu_alkol.png", (9, 5.5),
         lambda ax: plot_factor_means(df, ax, "Walc",
                                      {1: "Çok az", 2: "Az", 3: "Orta", 4: "Yüksek",
                                       5: "Çok yüksek"})),
        ("10_risk_faktorleri.png", (11, 5.5), lambda ax: plot_risk_score(df, ax)),
        ("11_donem_final_iliskisi.png", (8, 7), lambda ax: plot_period_scatter(df, ax)),
        ("12_iki_ders_karsilastirma.png", (8, 7), lambda ax: plot_subject_pairs(df, ax)),
        ("13_model_sonuclari.png", (10, 5.5), lambda ax: plot_model_results(df, ax)),
        ("14_model_katsayilari.png", (10, 6.5), lambda ax: plot_coefficients(df, ax)),
    ]
    paths = [create_dashboard(df, out_dir / "00_dashboard.png")]
    for name, size, draw in specs:
        fig, ax = plt.subplots(figsize=size)
        draw(ax)
        fig.tight_layout()
        fig.savefig(out_dir / name, dpi=config.FIGURE_DPI, facecolor="white")
        plt.close(fig)
        paths.append(out_dir / name)
    return paths
