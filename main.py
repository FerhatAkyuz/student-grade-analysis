"""
Student Grade Analysis - uçtan uca analiz akışı.

Çalıştırma:
    python main.py              # tüm adımlar
    python main.py --no-figures # grafikler hariç (hızlı)
"""
import argparse
import time

from src import analysis, config, model
from src.cleaning import clean, cleaning_summary
from src.data_loader import load_all
from src.report import write_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Öğrenci başarısı istatistiksel analizi")
    parser.add_argument("--no-figures", action="store_true", help="Grafikleri üretme")
    args = parser.parse_args()
    start = time.perf_counter()

    print("📥 [1/5] Veri yükleniyor ve doğrulanıyor...")
    df = clean(load_all())
    info = cleaning_summary(df)
    for subject, n in info["ders_bazinda"].items():
        print(f"   {subject:<11} {n} öğrenci")

    print("🧹 [2/5] Temizlenmiş veri kaydediliyor...")
    config.PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.drop(columns="student_key").to_csv(config.PROCESSED_DATA_PATH, index=False,
                                          encoding="utf-8")
    print(f"   Finale girmeyen: {info['finale_girmeyen']}")

    if not args.no_figures:
        from src.visualization import create_all_figures
        print("📊 [3/5] Grafikler oluşturuluyor...")
        print(f"   {len(create_all_figures(df))} grafik -> reports/figures/")
    else:
        print("⏭️  [3/5] Grafikler atlandı")

    print("🧪 [4/5] Testler ve modeller çalıştırılıyor, rapor yazılıyor...")
    write_report(df, info)
    print("   reports/analysis_report.md + reports/tables/*.csv")

    print("📝 [5/5] Özet")
    ov = analysis.overview(df)
    sc = analysis.subject_comparison(df)
    reg = model.evaluate_regression(df, "Portekizce")
    top = analysis.compare_binary(df, "Portekizce").iloc[0]
    print("\n" + "=" * 62)
    print(" ÖĞRENCİ BAŞARISI – ÖZET")
    print("=" * 62)
    for s in config.SUBJECTS:
        print(f" {s:<11} ort. {ov['ortalama_g3'][s]:>5} / 20 · geçme %{ov['gecme_orani'][s]}")
    print(f" Aynı öğrenci  Portekizce, Matematikten +{sc['ort_fark']} puan yüksek")
    print(f" En büyük fark {top['etiket']} (Cohen's d = {top['cohens_d']:.2f})")
    print(f" Tahmin (R²)   profil: {reg.loc[('Sadece profil', 'Random Forest'), 'r2']:.2f}"
          f" · dönem notlarıyla: {reg.loc[('Dönem notları ile', 'Random Forest'), 'r2']:.2f}")
    print("=" * 62)
    print(f"✅ Tamamlandı ({time.perf_counter() - start:.1f} sn)\n")


if __name__ == "__main__":
    main()
