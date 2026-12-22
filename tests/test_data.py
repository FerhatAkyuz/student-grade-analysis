"""Veri yükleme, doğrulama ve temizleme testleri."""
import pandas as pd
import pytest

from src import config
from src.cleaning import clean, exclude_dropouts, grade_band, match_students
from src.data_loader import DataValidationError, validate
from tests.conftest import make_raw


def test_validate_accepts_valid_row():
    validate(make_raw([{}]).drop(columns="subject"))


@pytest.mark.parametrize("override,message", [
    ({"G3": 21}, "G3"), ({"age": 30}, "age"), ({"Walc": 0}, "Walc"),
    ({"internet": "maybe"}, "internet"),
])
def test_validate_rejects_bad_values(override, message):
    with pytest.raises(DataValidationError, match=message):
        validate(make_raw([override]).drop(columns="subject"))


def test_validate_missing_column():
    with pytest.raises(DataValidationError, match="eksik sütun"):
        validate(make_raw([{}]).drop(columns=["subject", "G2"]))


@pytest.mark.parametrize("grade,band", [
    (0, "Başarısız"), (9, "Başarısız"), (10, "Yeterli"), (13, "Yeterli"), (14, "İyi"),
    (16, "Çok iyi"), (18, "Mükemmel"), (20, "Mükemmel"),
])
def test_grade_band(grade, band):
    assert grade_band(pd.Series([grade])).iloc[0] == band


def test_clean_derived_columns():
    df = clean(make_raw([
        {"G1": 8, "G2": 9, "G3": 0},                       # finale girmemiş
        {"G1": 0, "G2": 0, "G3": 0},                       # gerçekten 0
        {"G1": 9, "G3": 11, "Dalc": 2, "Walc": 4, "Medu": 1, "Fedu": 3, "failures": 2},
    ]))
    assert df["dropout"].tolist() == [True, False, False]
    assert df["passed"].tolist() == [False, False, True]
    assert df.loc[2, "g1_to_g3"] == 2
    assert df.loc[2, "alc_total"] == 6
    assert df.loc[2, "parent_edu"] == 3
    assert bool(df.loc[2, "has_failures"]) is True
    assert df["internet"].dtype == bool


def test_exclude_dropouts():
    df = clean(make_raw([{"G2": 9, "G3": 0}, {}]))
    assert len(exclude_dropouts(df)) == 1


def test_match_students_skips_ambiguous_keys():
    math = make_raw([{"age": 15}, {"age": 16}, {"age": 16}], "Matematik")
    por = make_raw([{"age": 15}, {"age": 16}], "Portekizce")
    m = match_students(clean(pd.concat([math, por], ignore_index=True)))
    # age=16 matematikte iki kez geçiyor -> belirsiz, eşleşmez
    assert len(m) == 1


def test_full_dataset(full):
    assert full.groupby("subject").size().to_dict() == {"Matematik": 395, "Portekizce": 649}
    assert full[config.EXPECTED_COLUMNS].isna().sum().sum() == 0
    assert full["G3"].between(0, 20).all()


def test_full_dropouts_have_zero_absences(full):
    """Veri kalitesi notu: finale girmeyenlerin devamsızlık kaydı 0."""
    assert (full.loc[full["dropout"], "absences"] == 0).all()
