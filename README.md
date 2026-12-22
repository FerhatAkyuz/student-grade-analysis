# 🎓 Student Grade Analysis

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-stats-8CAAE6?logo=scipy&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?logo=scikitlearn&logoColor=white)
![Tests](https://github.com/FerhatAkyuz/student-grade-analysis/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

> Veri bilimi maceramın ilk adımı bu projeyle atıldı. Allah utandırmasın, uzmanı olalım şu alanın. Hoşumuza gidiyor, yalan mı söyleyelim yani. 🙂

## 👋 Merhaba!

Bu repo benim ilk veri projemdi. İlk sürümü 5 öğrencilik bir CSV'den ortalama, en yüksek ve en düşük notu hesaplayan 16 satırlık bir scriptti. Sonraki projelerde öğrendiklerimle buraya geri dönüp projeyi **sıfırdan, gerçek bir veri setiyle** yeniden kurdum.

Bu sefer kendime şu soruyu sordum: *"İki grup arasında fark var" demek için ne yeterli?* Ortalamaları karşılaştırmak kolay; ama o fark şans eseri mi, ne kadar büyük, 13 farklı değişkeni aynı anda test edince kaçı yanlışlıkla "anlamlı" çıkar? Bu projede hipotez testlerini, etki büyüklüğünü ve çoklu karşılaştırma düzeltmesini öğrendim.

Önerin ya da geri bildirimin varsa issue açman veya bana yazman beni çok mutlu eder. 🙌

---

## 📖 Proje Hakkında

Portekiz'deki iki lisede okuyan öğrencilerin **Matematik (395)** ve **Portekizce (649)** derslerindeki başarısını etkileyen faktörlerin istatistiksel analizi.

> **Ana soru:** Öğrencinin final notunu hangi faktörler gerçekten etkiliyor ve bu etki ne kadar büyük?

![Dashboard](reports/figures/00_dashboard.png)

---

## 📌 İçindekiler

- [Veri Seti](#-veri-seti)
- [Öne Çıkan Bulgular](#-öne-çıkan-bulgular)
- [Kurulum ve Çalıştırma](#-kurulum-ve-çalıştırma)
- [Proje Yapısı](#-proje-yapısı)
- [Yöntem](#-yöntem)
- [Grafikler](#-grafikler)
- [Testler](#-testler)
- [Sınırlılıklar](#-sınırlılıklar)

---

## 🗂 Veri Seti

| | |
| --- | --- |
| **Kaynak** | [UCI Machine Learning Repository – Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) |
| **Yazarlar** | P. Cortez ve A. Silva (2008), *Using Data Mining to Predict Secondary School Student Performance* |
| **Lisans** | CC BY 4.0 |
| **Boyut** | 1.044 kayıt (395 Matematik + 649 Portekizce), 33 sütun, eksik değer yok |

Değişken grupları (ayrıntılı açıklama: [`data/raw/student_attributes.txt`](data/raw/student_attributes.txt)):

| Grup | Değişkenler |
| --- | --- |
| Demografik | okul, cinsiyet, yaş, yerleşim (kent/kır), aile büyüklüğü |
| Aile | anne/baba eğitimi ve mesleği, ebeveyn birlikteliği, aile ilişkisi kalitesi |
| Okul | çalışma süresi, geçmiş başarısızlık, devamsızlık, okul/aile desteği, özel ders |
| Sosyal | boş zaman, arkadaşlarla dışarı çıkma, hafta içi/sonu alkol, romantik ilişki |
| Notlar | G1 (1. dönem), G2 (2. dönem), **G3 (final, 0-20)**. Geçme notu 10 |

---

## 🔍 Öne Çıkan Bulgular

| | Matematik | Portekizce |
| --- | --- | --- |
| Ortalama final notu | 10,42 / 20 | 11,91 / 20 |
| Geçme oranı | %67,1 | %84,6 |
| Finale girmeyen | 25 | 8 |

1. **Geçmiş başarısızlık en güçlü faktör.** Her iki derste de finalle en güçlü negatif ilişki (Spearman r = −0,31 / −0,44). Portekizcede tek başına not varyansının %20'sini açıklıyor (η² = 0,20, büyük etki).
2. **Üniversite hedefi büyük fark yaratıyor.** Portekizcede hedefi olanlar 12,4, olmayanlar 9,1 ortalama alıyor (Cohen's d = 1,20). Matematikte de etki orta-büyük (d = 0,72) ancak hedefi olmayan sadece 20 öğrenci olduğu için düzeltme sonrası anlamlı değil (p = 0,07).
3. **Birçok "beklenen" faktörün etkisi yok.** Ücretli özel ders, aile eğitim desteği, anaokuluna gitmiş olmak, aile büyüklüğü ve ebeveynlerin birlikteliği iki derste de anlamlı bir fark oluşturmuyor.
4. **Okul ek desteği alanların notu daha düşük** (d = −0,46 Matematik). Bu bir neden-sonuç değil: destek zaten zorlanan öğrencilere veriliyor.
5. **Risk faktörleri birikiyor.** Matematikte hiç risk faktörü olmayanların %75'i geçerken 3+ faktörü olanların sadece %33'ü geçiyor.
6. **Aynı öğrenci, farklı ders:** İki dersi de alan 335 öğrenci Portekizcede ortalama **1,6 puan** daha yüksek alıyor (eşleştirilmiş t-testi p < 0,001, dz = 0,49).
7. **Profil bilgisiyle tahmin sınırlı.** Dönem notları olmadan Random Forest notun ancak %13 (Matematik) ile %30'unu (Portekizce) açıklayabiliyor. Dönem notları eklenince R² 0,90–0,95'e çıkıyor.
8. **Veri kalitesi notu:** G3 = 0 olanların çoğu sınavdan sıfır almamış, finale hiç girmemiş (2. dönem notları var, devamsızlık kayıtları 0). Bu öğrenciler ortalamaları bozmasın diye karşılaştırmalarda ayrıldı.

📄 Tüm testler ve tablolar: [`reports/analysis_report.md`](reports/analysis_report.md) · Adım adım analiz: [`notebooks/eda.ipynb`](notebooks/eda.ipynb)

---

## 🚀 Kurulum ve Çalıştırma

```bash
git clone https://github.com/FerhatAkyuz/student-grade-analysis.git
cd student-grade-analysis

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python main.py                  # tüm analiz (~40 sn)
python main.py --no-figures     # grafikler hariç
pytest -v                       # 41 test
```

```
==============================================================
 ÖĞRENCİ BAŞARISI – ÖZET
==============================================================
 Matematik   ort. 10.42 / 20 · geçme %67.1
 Portekizce  ort. 11.91 / 20 · geçme %84.6
 Aynı öğrenci  Portekizce, Matematikten +1.61 puan yüksek
 En büyük fark Üniversite hedefi (Cohen's d = 1.20)
 Tahmin (R²)   profil: 0.30 · dönem notlarıyla: 0.90
==============================================================
```

---

## 📁 Proje Yapısı

```
student-grade-analysis/
│
├── data/
│   ├── raw/                              # student-mat.csv, student-por.csv, değişken açıklamaları
│   └── processed/students_clean.csv      # Temizlenmiş + türetilmiş sütunlar
│
├── notebooks/eda.ipynb                   # Adım adım istatistiksel analiz
│
├── reports/
│   ├── analysis_report.md                # Otomatik rapor (tüm test sonuçları)
│   ├── figures/                          # Dashboard + 14 grafik
│   └── tables/                           # 17 CSV tablo
│
├── src/
│   ├── config.py                         # Yollar, not bantları, Türkçe etiketler
│   ├── data_loader.py                    # Okuma + şema ve değer aralığı doğrulaması
│   ├── cleaning.py                       # Türetilen sütunlar, finale girmeyenler, öğrenci eşleştirme
│   ├── analysis.py                       # Hipotez testleri, etki büyüklükleri, risk analizi
│   ├── model.py                          # Regresyon ve sınıflandırma modelleri
│   ├── visualization.py                  # Grafikler + dashboard
│   └── report.py                         # Markdown rapor + CSV tablolar
│
├── tests/                                # 41 test
├── .github/workflows/tests.yml           # GitHub Actions CI
└── main.py
```

---

## 🧪 Yöntem

| Soru | Yöntem | Neden |
| --- | --- | --- |
| Notlar normal dağılıyor mu? | Shapiro-Wilk, D'Agostino K² | Parametrik testlerin varsayımını kontrol etmek için. Dağılmıyor, bu yüzden her test parametrik olmayan karşılığıyla birlikte raporlandı |
| Sayısal değişken ↔ not | Spearman korelasyonu | Sıralı ölçekler (1-5) ve normal olmayan dağılım |
| İki grup farkı | Welch t-testi + Mann-Whitney U + **Cohen's d** | Eşit varyans varsaymaz; d farkın büyüklüğünü verir |
| Çok gruplu fark | Tek yönlü ANOVA + Kruskal-Wallis + **η²** | Çalışma süresi, anne eğitimi gibi 4-5 düzeyli değişkenler |
| Geçme ↔ kategori | Ki-kare + Cramér's V | Geçti/kaldı ikili sonucu için |
| Aynı öğrenci, iki ders | Eşleştirilmiş t-testi + Wilcoxon + dz | Bağımlı örneklemler |
| Çoklu test sorunu | **Benjamini-Hochberg** (FDR) | 13+ test yapıldığında şans eseri anlamlılığı kontrol eder |
| Not tahmini | Doğrusal regresyon, Random Forest, 5 katlı CV | Taban modelle karşılaştırmalı; dönem notlu ve notsuz iki senaryo |
| Geçer / kalır | Lojistik regresyon (dengeli sınıf ağırlığı) | Kalan öğrencileri yakalama oranı raporlanır |

**Öğrenci eşleştirme:** Veri setinde öğrenci kimliği yok. İki dersi de alan öğrenciler, yazarların önerdiği 13 demografik sütunla eşleştirildi; bir derste birden fazla kayda eşleşen belirsiz anahtarlar dışarıda bırakıldı (358 eşleşme).

---

## 📈 Grafikler

| Final notu dağılımı | Korelasyonlar |
| --- | --- |
| ![](reports/figures/01_final_notu_dagilimi.png) | ![](reports/figures/03_korelasyonlar.png) |

| Etki büyüklükleri (Portekizce) | Etki büyüklükleri (Matematik) |
| --- | --- |
| ![](reports/figures/04_etki_buyuklukleri_portekizce.png) | ![](reports/figures/05_etki_buyuklukleri_matematik.png) |

| Geçmiş başarısızlık | Çalışma süresi |
| --- | --- |
| ![](reports/figures/06_gecmis_basarisizlik.png) | ![](reports/figures/07_calisma_suresi.png) |

| Anne eğitimi | Hafta sonu alkol |
| --- | --- |
| ![](reports/figures/08_anne_egitimi.png) | ![](reports/figures/09_hafta_sonu_alkol.png) |

| 2. dönem ve final | Aynı öğrencinin iki dersi |
| --- | --- |
| ![](reports/figures/11_donem_final_iliskisi.png) | ![](reports/figures/12_iki_ders_karsilastirma.png) |

| Model sonuçları | Model katsayıları |
| --- | --- |
| ![](reports/figures/13_model_sonuclari.png) | ![](reports/figures/14_model_katsayilari.png) |

---

## ✅ Testler

```bash
pytest -v
```

| Dosya | Kapsam |
| --- | --- |
| `test_data.py` | Şema ve değer aralığı doğrulaması, not bantları, finale girmeyen tespiti, belirsiz öğrenci eşleşmelerinin dışlanması |
| `test_analysis.py` | Cohen's d ve η² için elle hesaplanan değerler, BH düzeltmesinin SciPy referansıyla karşılaştırılması, gerçek veride tutarlılık, modellerin taban modeli geçmesi |

Her push'ta GitHub Actions testleri Python 3.10, 3.11 ve 3.12 üzerinde çalıştırır.

---

## ⚠️ Sınırlılıklar

- **Korelasyon ≠ nedensellik.** Veri gözlemseldir. "Alkol tüketimi notu düşürür" değil, "alkol tüketimi yüksek öğrencilerin notları daha düşük" denebilir.
- Veriler 2005-2006 yılında Portekiz'deki **iki okuldan** toplanmıştır; başka ülke ve dönemlere genellenemez.
- Alkol, boş zaman, aile ilişkisi gibi değişkenler öğrencinin kendi beyanıdır (anket).
- Finale girmeyen öğrencilerin neden girmediği bilinmiyor.

---

## 📜 Sürüm Geçmişi

| Sürüm | İçerik |
| --- | --- |
| **v1** (Kasım 2026) | 5 öğrencilik örnek CSV, ortalama/en yüksek/en düşük not (16 satır) |
| **v2** (Aralık 2026) | Gerçek veri (1.044 kayıt), hipotez testleri, etki büyüklükleri, tahmin modelleri, testler ve CI |

---

## 👤 Yazar

**Ferhat Akyüz** — Junior Data Analyst

[GitHub](https://github.com/FerhatAkyuz) · [E-posta](mailto:ferhatakyuz151@icloud.com)

## 📄 Lisans

Kod [MIT Lisansı](LICENSE) ile lisanslanmıştır. Veri seti CC BY 4.0 lisanslıdır (Cortez, 2008).
