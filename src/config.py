"""
Proje genelinde kullanılan sabitler ve ayarlar.
"""
from pathlib import Path

# ---------------------------------------------------------------------------
# Dosya yolları
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw"
RAW_FILES = {"Matematik": RAW_DIR / "student-mat.csv",
             "Portekizce": RAW_DIR / "student-por.csv"}
PROCESSED_DATA_PATH = ROOT_DIR / "data" / "processed" / "students_clean.csv"
REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"
REPORT_PATH = REPORTS_DIR / "analysis_report.md"

SUBJECTS = list(RAW_FILES.keys())

# ---------------------------------------------------------------------------
# Not sistemi (Portekiz: 0-20)
# ---------------------------------------------------------------------------
PASS_GRADE = 10
GRADE_COLUMNS = ["G1", "G2", "G3"]
# Portekiz ortaöğretim not bantları
GRADE_BANDS = [(-1, 9, "Başarısız"), (9, 13, "Yeterli"), (13, 15, "İyi"),
               (15, 17, "Çok iyi"), (17, 20, "Mükemmel")]
GRADE_BAND_ORDER = [b[2] for b in GRADE_BANDS]

# ---------------------------------------------------------------------------
# Sütunlar
# ---------------------------------------------------------------------------
BINARY_YES_NO = ["schoolsup", "famsup", "paid", "activities", "nursery", "higher",
                 "internet", "romantic"]
NUMERIC_FEATURES = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures",
                    "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences"]
CATEGORICAL_FEATURES = ["school", "sex", "address", "famsize", "Pstatus", "Mjob", "Fjob",
                        "reason", "guardian"]
EXPECTED_COLUMNS = [
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu", "Mjob", "Fjob",
    "reason", "guardian", "traveltime", "studytime", "failures", "schoolsup", "famsup",
    "paid", "activities", "nursery", "higher", "internet", "romantic", "famrel",
    "freetime", "goout", "Dalc", "Walc", "health", "absences", "G1", "G2", "G3",
]

# Değer aralıkları (doğrulama için)
VALUE_RANGES = {
    "age": (15, 22), "Medu": (0, 4), "Fedu": (0, 4), "traveltime": (1, 4),
    "studytime": (1, 4), "failures": (0, 4), "famrel": (1, 5), "freetime": (1, 5),
    "goout": (1, 5), "Dalc": (1, 5), "Walc": (1, 5), "health": (1, 5),
    "absences": (0, 93), "G1": (0, 20), "G2": (0, 20), "G3": (0, 20),
}

# İki dosyada da yer alan öğrencileri eşleştirmek için kullanılan sütunlar
# (veri setinin yazarlarının önerdiği birleştirme anahtarı)
MERGE_KEYS = ["school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
              "Mjob", "Fjob", "reason", "nursery", "internet"]

# Türkçe etiketler
LABELS = {
    "school": "Okul", "sex": "Cinsiyet", "age": "Yaş", "address": "Yerleşim",
    "famsize": "Aile büyüklüğü", "Pstatus": "Ebeveyn birlikteliği",
    "Medu": "Anne eğitimi", "Fedu": "Baba eğitimi", "Mjob": "Anne mesleği",
    "Fjob": "Baba mesleği", "reason": "Okul seçme nedeni", "guardian": "Veli",
    "traveltime": "Okula ulaşım süresi", "studytime": "Haftalık çalışma süresi",
    "failures": "Geçmiş başarısızlık", "schoolsup": "Okul ek desteği",
    "famsup": "Aile eğitim desteği", "paid": "Ücretli özel ders", "activities": "Sosyal etkinlik",
    "nursery": "Anaokulu", "higher": "Üniversite hedefi", "internet": "Evde internet",
    "romantic": "Romantik ilişki", "famrel": "Aile ilişkisi kalitesi",
    "freetime": "Boş zaman", "goout": "Arkadaşlarla dışarı çıkma",
    "Dalc": "Hafta içi alkol", "Walc": "Hafta sonu alkol", "health": "Sağlık durumu",
    "absences": "Devamsızlık", "G1": "1. dönem notu", "G2": "2. dönem notu",
    "G3": "Final notu", "absence_group": "Devamsızlık grubu", "alc_total": "Toplam alkol tüketimi", "parent_edu": "Ebeveyn eğitimi (en yüksek)",
}

VALUE_LABELS = {
    "sex": {"F": "Kız", "M": "Erkek"},
    "address": {"U": "Kentsel", "R": "Kırsal"},
    "school": {"GP": "Gabriel Pereira", "MS": "Mousinho da Silveira"},
    "famsize": {"LE3": "≤3 kişi", "GT3": ">3 kişi"},
    "Pstatus": {"T": "Birlikte", "A": "Ayrı"},
    "studytime": {1: "<2 saat", 2: "2-5 saat", 3: "5-10 saat", 4: ">10 saat"},
    "Mjob": {"teacher": "Öğretmen", "health": "Sağlık", "services": "Kamu hizmeti",
             "at_home": "Evde", "other": "Diğer"},
    "Fjob": {"teacher": "Öğretmen", "health": "Sağlık", "services": "Kamu hizmeti",
             "at_home": "Evde", "other": "Diğer"},
    "edu": {0: "Yok", 1: "İlkokul", 2: "Ortaokul", 3: "Lise", 4: "Üniversite"},
}

# Çoklu karşılaştırma düzeltmesi için anlamlılık düzeyi
ALPHA = 0.05
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Grafik ayarları
# ---------------------------------------------------------------------------
COLOR_MATH = "#257de0"
COLOR_POR = "#f47230"
SUBJECT_COLORS = {"Matematik": COLOR_MATH, "Portekizce": COLOR_POR}
COLOR_PASS = "#00b894"
COLOR_FAIL = "#ec4647"
COLOR_NEUTRAL = "#bdbdbd"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID_COLOR = "#e6e6e6"
FIGURE_DPI = 150
