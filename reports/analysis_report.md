# 🎓 Öğrenci Başarısı – İstatistiksel Analiz Raporu

> Bu rapor `python main.py` komutuyla otomatik üretilmiştir.

## 1. Veri

| | Matematik | Portekizce |
| --- | --- | --- |
| Öğrenci | 395 | 649 |
| Final notu 0 | 38 | 15 |
| Finale girmeyen (G3=0, G2>0) | 25 | 8 |
| Ortalama final notu | 10.42 | 11.91 |
| Ortalama (finale girenler) | 11.12 | 12.05 |
| Geçme oranı (G3 ≥ 10) | %67.1 | %84.6 |

Eksik değer yok. İki dersi de alan **358** öğrenci, veri setinin yazarlarının önerdiği 13 demografik sütunla eşleştirildi.

## 2. Betimsel İstatistikler

| ders | not | n | ortalama | std | medyan | min | max | carpiklik | gecme_yuzde |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Matematik | G1 | 395 | 10.91 | 3.32 | 11 | 3 | 19 | 0.24 | 64.05 |
| Matematik | G2 | 395 | 10.71 | 3.76 | 11 | 0 | 19 | -0.43 | 63.04 |
| Matematik | G3 | 395 | 10.42 | 4.58 | 11 | 0 | 20 | -0.73 | 67.09 |
| Portekizce | G1 | 649 | 11.4 | 2.75 | 11 | 0 | 19 | -0 | 75.81 |
| Portekizce | G2 | 649 | 11.57 | 2.91 | 11 | 0 | 19 | -0.36 | 77.66 |
| Portekizce | G3 | 649 | 11.91 | 3.23 | 12 | 0 | 19 | -0.91 | 84.59 |

| not_bandi | Matematik | Portekizce |
| --- | --- | --- |
| Başarısız | 32.9 | 15.4 |
| Yeterli | 41.8 | 54.7 |
| İyi | 15.2 | 17.3 |
| Çok iyi | 5.6 | 10 |
| Mükemmel | 4.6 | 2.6 |

### Normallik

| ders | grup | n | shapiro_p | dagostino_p | normal_mi |
| --- | --- | --- | --- | --- | --- |
| Matematik | tümü | 395 | 8.8e-13 | 1.1e-07 | Hayır |
| Matematik | finale girenler | 370 | 2.2e-08 | 6.4e-06 | Hayır |
| Portekizce | tümü | 649 | 2.4e-17 | 1.6e-25 | Hayır |
| Portekizce | finale girenler | 641 | 1.2e-13 | 8.4e-14 | Hayır |

Final notları normal dağılmıyor (sola çarpık, 0'da yığılma). Bu yüzden her parametrik testin (t-testi, ANOVA) yanında dağılım varsaymayan karşılığı (Mann-Whitney U, Kruskal-Wallis) da raporlandı; sonuçlar tutarlı.

### Dönemler arası

| ders | G1_ort | G2_ort | G3_ort | r_G1_G3 | r_G2_G3 | yukselen_yuzde | dusen_yuzde | ayni_yuzde |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Matematik | 11.135 | 10.959 | 11.119 | 0.836 | 0.976 | 38.649 | 36.216 | 25.135 |
| Portekizce | 11.446 | 11.626 | 12.055 | 0.849 | 0.946 | 53.666 | 17.473 | 28.861 |

### Finale girmeyen öğrenciler

| index | Finale giren | Finale girmeyen |
| --- | --- | --- |
| 1. dönem notu | 11.33 | 7.58 |
| 2. dönem notu | 11.38 | 7.09 |
| Devamsızlık | 4.58 | 0 |
| Geçmiş başarısızlık | 0.24 | 0.88 |
| Haftalık çalışma süresi | 1.97 | 1.91 |
| Yaş | 16.7 | 17.45 |
| Üniversite hedefi | 0.92 | 0.82 |
| Hafta sonu alkol | 2.29 | 2.15 |

Finale girmeyen öğrencilerin devamsızlığı **0** görünüyor; muhtemelen okulu bıraktıkları için devamsızlık kaydı tutulmamış. Bu öğrenciler not ortalaması ve grup karşılaştırmalarında hariç tutuldu.

## 3. Matematik

### Sayısal değişkenler – final notu korelasyonu (Spearman)

| degisken | etiket | spearman_r | p | p_duzeltilmis | anlamli |
| --- | --- | --- | --- | --- | --- |
| failures | Geçmiş başarısızlık | -0.308 | 0 | 0 | ✔ |
| goout | Arkadaşlarla dışarı çıkma | -0.209 | 0 | 3.0e-04 | ✔ |
| parent_edu | Ebeveyn eğitimi (en yüksek) | 0.207 | 1.0e-04 | 3.0e-04 | ✔ |
| Medu | Anne eğitimi | 0.191 | 2.0e-04 | 8.0e-04 | ✔ |
| alc_total | Toplam alkol tüketimi | -0.155 | 0.003 | 0.008 | ✔ |
| Fedu | Baba eğitimi | 0.152 | 0.003 | 0.008 | ✔ |
| Walc | Hafta sonu alkol | -0.148 | 0.004 | 0.009 | ✔ |
| absences | Devamsızlık | -0.143 | 0.006 | 0.011 | ✔ |
| traveltime | Okula ulaşım süresi | -0.133 | 0.011 | 0.016 | ✔ |
| age | Yaş | -0.132 | 0.011 | 0.016 | ✔ |
| Dalc | Hafta içi alkol | -0.131 | 0.012 | 0.016 | ✔ |
| studytime | Haftalık çalışma süresi | 0.121 | 0.02 | 0.025 | ✔ |
| health | Sağlık durumu | -0.082 | 0.115 | 0.132 |  |
| freetime | Boş zaman | -0.038 | 0.462 | 0.495 |  |
| famrel | Aile ilişkisi kalitesi | 0.018 | 0.723 | 0.723 |  |

### İkili değişkenler (Welch t-testi + Cohen's d, BH düzeltmeli p)

| degisken | etiket | grup_a | grup_b | ort_a | ort_b | cohens_d | etki | p_duzeltilmis | anlamli |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| higher | Üniversite hedefi | Evet | Hayır | 11.237 | 8.5 | 0.724 | Orta | 0.072 |  |
| schoolsup | Okul ek desteği | Evet | Hayır | 9.62 | 11.353 | -0.459 | Küçük | 0.001 | ✔ |
| address | Yerleşim | Kentsel | Kırsal | 11.379 | 10.207 | 0.309 | Küçük | 0.072 |  |
| internet | Evde internet | Evet | Hayır | 11.304 | 10.18 | 0.296 | Küçük | 0.112 |  |
| romantic | Romantik ilişki | Evet | Hayır | 10.533 | 11.4 | -0.228 | Küçük | 0.12 |  |
| sex | Cinsiyet | Kız | Erkek | 10.797 | 11.466 | -0.176 | İhmal edilebilir | 0.2 |  |
| famsup | Aile eğitim desteği | Evet | Hayır | 10.903 | 11.465 | -0.147 | İhmal edilebilir | 0.305 |  |
| famsize | Aile büyüklüğü | ≤3 kişi | >3 kişi | 11.505 | 10.958 | 0.143 | İhmal edilebilir | 0.315 |  |
| nursery | Anaokulu | Evet | Hayır | 11.214 | 10.747 | 0.122 | İhmal edilebilir | 0.398 |  |
| paid | Ücretli özel ders | Evet | Hayır | 11.362 | 10.903 | 0.12 | İhmal edilebilir | 0.347 |  |
| activities | Sosyal etkinlik | Evet | Hayır | 11.333 | 10.902 | 0.113 | İhmal edilebilir | 0.361 |  |
| Pstatus | Ebeveyn birlikteliği | Birlikte | Ayrı | 11.076 | 11.475 | -0.104 | İhmal edilebilir | 0.547 |  |
| school | Okul | Gabriel Pereira | Mousinho da Silveira | 11.162 | 10.786 | 0.098 | İhmal edilebilir | 0.511 |  |

### Çok gruplu değişkenler (ANOVA + η², BH düzeltmeli p)

| degisken | etiket | grup_sayisi | eta_kare | etki | p_duzeltilmis | anlamli |
| --- | --- | --- | --- | --- | --- | --- |
| failures | Geçmiş başarısızlık | 4 | 0.1 | Orta | 0 | ✔ |
| goout | Arkadaşlarla dışarı çıkma | 5 | 0.046 | Küçük | 0.006 | ✔ |
| Medu | Anne eğitimi | 4 | 0.045 | Küçük | 0.004 | ✔ |
| Fedu | Baba eğitimi | 4 | 0.028 | Küçük | 0.045 | ✔ |
| health | Sağlık durumu | 5 | 0.027 | Küçük | 0.069 |  |
| studytime | Haftalık çalışma süresi | 4 | 0.024 | Küçük | 0.068 |  |
| absence_group | Devamsızlık grubu | 4 | 0.021 | Küçük | 0.073 |  |
| Walc | Hafta sonu alkol | 5 | 0.02 | Küçük | 0.161 |  |
| freetime | Boş zaman | 5 | 0.018 | Küçük | 0.197 |  |
| Dalc | Hafta içi alkol | 5 | 0.014 | Küçük | 0.303 |  |
| famrel | Aile ilişkisi kalitesi | 5 | 0.006 | İhmal edilebilir | 0.668 |  |

### Risk faktörleri

| faktor | ogrenci | pay_yuzde | gecme_var | gecme_yok | fark_puan |
| --- | --- | --- | --- | --- | --- |
| Geçmiş başarısızlık var | 83 | 21 | 37.3 | 75 | -37.7 |
| Üniversite hedefi yok | 20 | 5.1 | 35 | 68.8 | -33.8 |
| Arkadaşlarla çok sık dışarı çıkıyor (5) | 53 | 13.4 | 52.8 | 69.3 | -16.5 |
| Devamsızlık 10+ | 66 | 16.7 | 54.5 | 69.6 | -15.1 |
| Hafta sonu alkol ≥ 4 | 79 | 20 | 62 | 68.4 | -6.3 |
| Haftada 2 saatten az çalışıyor | 105 | 26.6 | 64.8 | 67.9 | -3.2 |

| risk_faktoru_sayisi | ogrenci | gecme_yuzde |
| --- | --- | --- |
| 0 | 185 | 74.6 |
| 1 | 111 | 69.4 |
| 2 | 63 | 60.3 |
| 3+ | 36 | 33.3 |

## 4. Portekizce

### Sayısal değişkenler – final notu korelasyonu (Spearman)

| degisken | etiket | spearman_r | p | p_duzeltilmis | anlamli |
| --- | --- | --- | --- | --- | --- |
| failures | Geçmiş başarısızlık | -0.444 | 0 | 0 | ✔ |
| Medu | Anne eğitimi | 0.291 | 0 | 0 | ✔ |
| parent_edu | Ebeveyn eğitimi (en yüksek) | 0.279 | 0 | 0 | ✔ |
| studytime | Haftalık çalışma süresi | 0.266 | 0 | 0 | ✔ |
| Fedu | Baba eğitimi | 0.229 | 0 | 0 | ✔ |
| Dalc | Hafta içi alkol | -0.209 | 0 | 0 | ✔ |
| alc_total | Toplam alkol tüketimi | -0.191 | 0 | 0 | ✔ |
| absences | Devamsızlık | -0.188 | 0 | 0 | ✔ |
| Walc | Hafta sonu alkol | -0.168 | 0 | 0 | ✔ |
| traveltime | Okula ulaşım süresi | -0.139 | 4.0e-04 | 7.0e-04 | ✔ |
| freetime | Boş zaman | -0.126 | 0.001 | 0.002 | ✔ |
| goout | Arkadaşlarla dışarı çıkma | -0.107 | 0.006 | 0.008 | ✔ |
| health | Sağlık durumu | -0.102 | 0.01 | 0.012 | ✔ |
| famrel | Aile ilişkisi kalitesi | 0.056 | 0.161 | 0.172 |  |
| age | Yaş | -0.048 | 0.227 | 0.227 |  |

### İkili değişkenler (Welch t-testi + Cohen's d, BH düzeltmeli p)

| degisken | etiket | grup_a | grup_b | ort_a | ort_b | cohens_d | etki | p_duzeltilmis | anlamli |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| higher | Üniversite hedefi | Evet | Hayır | 12.404 | 9.06 | 1.202 | Büyük | 0 | ✔ |
| school | Okul | Gabriel Pereira | Mousinho da Silveira | 12.607 | 10.991 | 0.564 | Orta | 0 | ✔ |
| internet | Evde internet | Evet | Hayır | 12.321 | 11.175 | 0.392 | Küçük | 5.0e-04 | ✔ |
| address | Yerleşim | Kentsel | Kırsal | 12.318 | 11.435 | 0.301 | Küçük | 0.003 | ✔ |
| sex | Cinsiyet | Kız | Erkek | 12.35 | 11.624 | 0.246 | Küçük | 0.006 | ✔ |
| schoolsup | Okul ek desteği | Evet | Hayır | 11.448 | 12.125 | -0.229 | Küçük | 0.022 | ✔ |
| paid | Ücretli özel ders | Evet | Hayır | 11.5 | 12.09 | -0.199 | İhmal edilebilir | 0.204 |  |
| romantic | Romantik ilişki | Evet | Hayır | 11.719 | 12.249 | -0.179 | İhmal edilebilir | 0.068 |  |
| activities | Sosyal etkinlik | Evet | Hayır | 12.221 | 11.897 | 0.11 | İhmal edilebilir | 0.24 |  |
| famsize | Aile büyüklüğü | ≤3 kişi | >3 kişi | 12.194 | 11.996 | 0.067 | İhmal edilebilir | 0.538 |  |
| nursery | Anaokulu | Evet | Hayır | 12.091 | 11.905 | 0.063 | İhmal edilebilir | 0.538 |  |
| famsup | Aile eğitim desteği | Evet | Hayır | 12.119 | 11.951 | 0.057 | İhmal edilebilir | 0.538 |  |
| Pstatus | Ebeveyn birlikteliği | Birlikte | Ayrı | 12.075 | 11.912 | 0.055 | İhmal edilebilir | 0.671 |  |

### Çok gruplu değişkenler (ANOVA + η², BH düzeltmeli p)

| degisken | etiket | grup_sayisi | eta_kare | etki | p_duzeltilmis | anlamli |
| --- | --- | --- | --- | --- | --- | --- |
| failures | Geçmiş başarısızlık | 4 | 0.197 | Büyük | 0 | ✔ |
| Medu | Anne eğitimi | 5 | 0.08 | Orta | 0 | ✔ |
| studytime | Haftalık çalışma süresi | 4 | 0.065 | Orta | 0 | ✔ |
| Fedu | Baba eğitimi | 5 | 0.046 | Küçük | 0 | ✔ |
| Dalc | Hafta içi alkol | 5 | 0.045 | Küçük | 0 | ✔ |
| goout | Arkadaşlarla dışarı çıkma | 5 | 0.043 | Küçük | 0 | ✔ |
| Walc | Hafta sonu alkol | 5 | 0.038 | Küçük | 1.0e-04 | ✔ |
| freetime | Boş zaman | 5 | 0.03 | Küçük | 8.0e-04 | ✔ |
| absence_group | Devamsızlık grubu | 4 | 0.025 | Küçük | 0.002 | ✔ |
| famrel | Aile ilişkisi kalitesi | 5 | 0.022 | Küçük | 0.008 | ✔ |
| health | Sağlık durumu | 5 | 0.013 | Küçük | 0.07 |  |

### Risk faktörleri

| faktor | ogrenci | pay_yuzde | gecme_var | gecme_yok | fark_puan |
| --- | --- | --- | --- | --- | --- |
| Geçmiş başarısızlık var | 100 | 15.4 | 51 | 90.7 | -39.7 |
| Üniversite hedefi yok | 69 | 10.6 | 52.2 | 88.4 | -36.3 |
| Haftada 2 saatten az çalışıyor | 212 | 32.7 | 76.4 | 88.6 | -12.1 |
| Arkadaşlarla çok sık dışarı çıkıyor (5) | 110 | 16.9 | 74.5 | 86.6 | -12.1 |
| Devamsızlık 10+ | 49 | 7.6 | 75.5 | 85.3 | -9.8 |
| Hafta sonu alkol ≥ 4 | 132 | 20.3 | 78.8 | 86.1 | -7.3 |

| risk_faktoru_sayisi | ogrenci | gecme_yuzde |
| --- | --- | --- |
| 0 | 314 | 94.9 |
| 1 | 176 | 83.5 |
| 2 | 105 | 70.5 |
| 3+ | 54 | 55.6 |

## 5. Aynı Öğrenci, İki Ders

| Metrik | Değer |
| --- | --- |
| Eşleşen öğrenci (ikisinde de finale giren) | 335 |
| Ortalama: Matematik / Portekizce | 11.2 / 12.81 |
| Ortalama fark | +1.61 puan (Portekizce lehine) |
| Portekizcede daha yüksek alan | %63.6 |
| Eşleştirilmiş t-testi p | 3.0e-17 |
| Wilcoxon p | 5.7e-17 |
| Etki büyüklüğü (Cohen's dz) | 0.488 |
| İki dersin notları arasındaki korelasyon | r = 0.529 |

## 6. Tahmin Modelleri

### Final notu (regresyon, 5 katlı çapraz doğrulama)

**Matematik**

| senaryo | model | rmse | rmse_std | r2 |
| --- | --- | --- | --- | --- |
| Sadece profil | Taban (ortalama) | 3.805 | 0.269 | -0.004 |
| Sadece profil | Doğrusal regresyon | 3.656 | 0.169 | 0.068 |
| Sadece profil | Random Forest | 3.528 | 0.236 | 0.133 |
| Dönem notları ile | Taban (ortalama) | 3.805 | 0.269 | -0.004 |
| Dönem notları ile | Doğrusal regresyon | 0.889 | 0.071 | 0.943 |
| Dönem notları ile | Random Forest | 0.864 | 0.036 | 0.947 |

**Portekizce**

| senaryo | model | rmse | rmse_std | r2 |
| --- | --- | --- | --- | --- |
| Sadece profil | Taban (ortalama) | 2.953 | 0.22 | -0.003 |
| Sadece profil | Doğrusal regresyon | 2.547 | 0.215 | 0.253 |
| Sadece profil | Random Forest | 2.464 | 0.136 | 0.297 |
| Dönem notları ile | Taban (ortalama) | 2.953 | 0.22 | -0.003 |
| Dönem notları ile | Doğrusal regresyon | 0.976 | 0.129 | 0.89 |
| Dönem notları ile | Random Forest | 0.951 | 0.128 | 0.896 |

### Doğrusal modelin en etkili değişkenleri (Portekizce, sadece profil)

| ozellik | katsayi | etiket |
| --- | --- | --- |
| higher_True | 1.754 | Üniversite hedefi = Evet |
| schoolsup_True | -1.198 | Okul ek desteği = Evet |
| Fjob_teacher | 1 | Baba mesleği = Öğretmen |
| school_MS | -0.992 | Okul = Mousinho da Silveira |
| failures | -0.787 | Geçmiş başarısızlık |
| sex_M | -0.618 | Cinsiyet = Erkek |
| Fjob_services | -0.46 | Baba mesleği = Kamu hizmeti |
| Fjob_health | -0.433 | Baba mesleği = Sağlık |
| Mjob_at_home | -0.421 | Anne mesleği = Evde |
| romantic_True | -0.42 | Romantik ilişki = Evet |
| Mjob_health | 0.397 | Anne mesleği = Sağlık |
| internet_True | 0.354 | Evde internet = Evet |

### Geçer / kalır (lojistik regresyon, sadece profil)

| ders | dogruluk | dengeli_dogruluk | roc_auc | kalanlari_yakalama | taban_dogruluk |
| --- | --- | --- | --- | --- | --- |
| Matematik | 0.651 | 0.628 | 0.684 | 0.562 | 0.671 |
| Portekizce | 0.767 | 0.728 | 0.793 | 0.67 | 0.846 |

Dönem notları olmadan, sadece öğrenci profiliyle final notundaki değişimin yaklaşık %25-30'u açıklanabiliyor. Bu düşük görünse de dönem başında riskli öğrenciyi tespit etmek için anlamlı bir sinyal. Dönem notları eklendiğinde R² 0,85'in üzerine çıkıyor; ancak o noktada müdahale için geç kalınmış olabilir.
