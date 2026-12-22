import pandas as pd
import pytest

from src import config
from src.cleaning import clean
from src.data_loader import load_all

BASE_ROW = {
    "school": "GP", "sex": "F", "age": 16, "address": "U", "famsize": "GT3", "Pstatus": "T",
    "Medu": 2, "Fedu": 2, "Mjob": "other", "Fjob": "other", "reason": "home",
    "guardian": "mother", "traveltime": 1, "studytime": 2, "failures": 0, "schoolsup": "no",
    "famsup": "yes", "paid": "no", "activities": "yes", "nursery": "yes", "higher": "yes",
    "internet": "yes", "romantic": "no", "famrel": 4, "freetime": 3, "goout": 3, "Dalc": 1,
    "Walc": 1, "health": 3, "absences": 2, "G1": 12, "G2": 12, "G3": 12,
}


def make_raw(rows: list[dict], subject: str = "Matematik") -> pd.DataFrame:
    df = pd.DataFrame([{**BASE_ROW, **r} for r in rows])[config.EXPECTED_COLUMNS]
    df.insert(0, "subject", subject)
    return df


@pytest.fixture
def raw_row() -> dict:
    return dict(BASE_ROW)


@pytest.fixture(scope="session")
def full() -> pd.DataFrame:
    if not all(p.exists() for p in config.RAW_FILES.values()):
        pytest.skip("Ham veri bulunamadı")
    return clean(load_all())
