"""
Veri temizleme ve özellik türetme.

Önemli bir veri kalitesi notu: Bazı öğrencilerin final notu (G3) 0'dır
ama 1. ve 2. dönem notları 0 değildir. Bu öğrenciler büyük olasılıkla
final sınavına girmemiş / okulu bırakmıştır; "sıfır alan" değil
"sınava girmeyen" olarak işaretlenir (`dropout`). Not ortalaması ve
korelasyon analizleri bu öğrenciler hariç tutularak da tekrarlanır.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config


def grade_band(grade: pd.Series) -> pd.Series:
    """0-20 notu Portekiz not bantlarına çevirir."""
    bins = [b[0] for b in config.GRADE_BANDS] + [config.GRADE_BANDS[-1][1]]
    labels = config.GRADE_BAND_ORDER
    return pd.cut(grade, bins=bins, labels=labels, ordered=True)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Analize hazır tablo.

    Eklenen sütunlar:
        passed, grade_band, dropout, g1_to_g3, alc_total, parent_edu,
        absence_group, has_failures, student_key
    """
    out = df.copy()
    for col in config.BINARY_YES_NO:
        out[col] = out[col].map({"yes": True, "no": False})

    out["passed"] = out["G3"] >= config.PASS_GRADE
    out["grade_band"] = grade_band(out["G3"])
    out["dropout"] = (out["G3"] == 0) & (out["G2"] > 0)
    out["g1_to_g3"] = out["G3"] - out["G1"]
    out["alc_total"] = out["Dalc"] + out["Walc"]
    out["parent_edu"] = out[["Medu", "Fedu"]].max(axis=1)
    out["has_failures"] = out["failures"] > 0
    out["absence_group"] = pd.cut(out["absences"], bins=[-1, 0, 5, 10, 100],
                                  labels=["Hiç", "1-5", "6-10", "10+"])
    # Aynı öğrenciyi iki derste eşleştirmek için anahtar
    out["student_key"] = out[config.MERGE_KEYS].astype(str).agg("|".join, axis=1)
    return out


def exclude_dropouts(df: pd.DataFrame) -> pd.DataFrame:
    return df[~df["dropout"]]


def match_students(df: pd.DataFrame) -> pd.DataFrame:
    """Her iki dersi de alan öğrencileri eşleştirir (geniş tablo).

    Veri setinde öğrenci kimliği yoktur; yazarların önerdiği 13 demografik
    sütun anahtar olarak kullanılır. Anahtarı bir derste birden fazla
    öğrenciyle eşleşen (benzersiz olmayan) kayıtlar belirsiz oldukları
    için dışarıda bırakılır.
    """
    keep = []
    for subject in config.SUBJECTS:
        s = df[df["subject"] == subject]
        counts = s["student_key"].value_counts()
        keep.append(s[s["student_key"].isin(counts[counts == 1].index)])
    math, por = keep
    cols = ["student_key", "G1", "G2", "G3", "absences", "studytime", "failures",
            "passed", "dropout"]
    merged = math[cols].merge(por[cols], on="student_key", suffixes=("_mat", "_por"))
    return merged


def cleaning_summary(df: pd.DataFrame) -> dict:
    by = df.groupby("subject")
    return {
        "toplam_kayit": int(len(df)),
        "ders_bazinda": by.size().to_dict(),
        "eksik_deger": int(df[config.EXPECTED_COLUMNS].isna().sum().sum()),
        "finale_girmeyen": by["dropout"].sum().astype(int).to_dict(),
        "g3_sifir": by["G3"].apply(lambda s: int((s == 0).sum())).to_dict(),
        "iki_derste_eslesen": int(len(match_students(df))),
    }
