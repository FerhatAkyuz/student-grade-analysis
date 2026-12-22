"""
Ham veriyi okuma ve doğrulama.

İki dosya (Matematik ve Portekizce dersleri) aynı şemaya sahiptir ve `;`
ile ayrılmıştır. Bazı not sütunları tırnak içinde metin olarak gelir
("11"), bu yüzden okuma sonrasında sayıya çevrilir.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import config


class DataValidationError(ValueError):
    """Veri beklenen şemaya veya değer aralıklarına uymadığında fırlatılır."""


def read_subject(path: str | Path, subject: str) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Veri dosyası bulunamadı: {path}\n"
            "UCI 'Student Performance' veri setini indirip data/raw/ altına koyun.")
    df = pd.read_csv(path, sep=";")
    for col in config.GRADE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="raise").astype(int)
    validate(df, subject)
    df.insert(0, "subject", subject)
    return df


def validate(df: pd.DataFrame, name: str = "veri") -> None:
    """Sütunları, eksik değerleri, değer aralıklarını ve kategorileri kontrol eder."""
    missing = [c for c in config.EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"{name}: eksik sütun(lar) {missing}")
    if df[config.EXPECTED_COLUMNS].isna().any().any():
        cols = df.columns[df.isna().any()].tolist()
        raise DataValidationError(f"{name}: eksik değer içeren sütunlar {cols}")
    for col, (lo, hi) in config.VALUE_RANGES.items():
        bad = ~df[col].between(lo, hi)
        if bad.any():
            raise DataValidationError(
                f"{name}: '{col}' sütununda {bad.sum()} değer {lo}-{hi} aralığı dışında")
    for col in config.BINARY_YES_NO:
        if not df[col].isin(["yes", "no"]).all():
            raise DataValidationError(f"{name}: '{col}' sadece yes/no içermeli")


def load_all() -> pd.DataFrame:
    """İki dersi `subject` sütunuyla tek tabloda birleştirir."""
    frames = [read_subject(path, subject) for subject, path in config.RAW_FILES.items()]
    return pd.concat(frames, ignore_index=True)
