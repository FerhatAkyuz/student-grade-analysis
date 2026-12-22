"""
Final notu tahmini.

Veri setinin yazarlarının da belirttiği gibi G1 ve G2 (dönem notları)
finalle çok güçlü ilişkilidir. Bu yüzden iki senaryo karşılaştırılır:

1. Dönem notları OLMADAN (sadece öğrenci profili): Dönem başında riskli
   öğrenciyi erken tespit etmek için gerçekten faydalı olan senaryo.
2. Dönem notları İLE: Üst sınır, "dönem notları bilinince ne kadar
   iyi tahmin edilir?"

Her senaryoda: taban model (ortalamayı tahmin et), doğrusal regresyon
ve Random Forest; 5 katlı çapraz doğrulama ile RMSE / R².
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import KFold, StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src import config
from src.cleaning import exclude_dropouts

PROFILE_NUMERIC = config.NUMERIC_FEATURES
PROFILE_CATEGORICAL = config.CATEGORICAL_FEATURES + config.BINARY_YES_NO


def _preprocessor(numeric: list[str], categorical: list[str]) -> ColumnTransformer:
    return ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), categorical),
    ])


def _features(with_period_grades: bool) -> tuple[list[str], list[str]]:
    numeric = PROFILE_NUMERIC + (["G1", "G2"] if with_period_grades else [])
    return numeric, PROFILE_CATEGORICAL


def _prep(df: pd.DataFrame, subject: str) -> pd.DataFrame:
    d = exclude_dropouts(df[df["subject"] == subject]).copy()
    for c in config.BINARY_YES_NO:
        d[c] = d[c].astype(str)
    return d


def evaluate_regression(df: pd.DataFrame, subject: str,
                        seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """İki senaryo × üç model için 5 katlı çapraz doğrulama sonuçları."""
    d = _prep(df, subject)
    y = d["G3"]
    cv = KFold(n_splits=5, shuffle=True, random_state=seed)
    rows = []
    for with_grades in (False, True):
        numeric, categorical = _features(with_grades)
        X = d[numeric + categorical]
        models = {
            "Taban (ortalama)": DummyRegressor(),
            "Doğrusal regresyon": LinearRegression(),
            "Random Forest": RandomForestRegressor(n_estimators=300, min_samples_leaf=3,
                                                   random_state=seed, n_jobs=-1),
        }
        for name, est in models.items():
            pipe = Pipeline([("prep", _preprocessor(numeric, categorical)), ("model", est)])
            res = cross_validate(pipe, X, y, cv=cv,
                                 scoring=("neg_root_mean_squared_error", "r2"))
            rows.append({
                "senaryo": "Dönem notları ile" if with_grades else "Sadece profil",
                "model": name,
                "rmse": -res["test_neg_root_mean_squared_error"].mean(),
                "rmse_std": res["test_neg_root_mean_squared_error"].std(),
                "r2": res["test_r2"].mean(),
            })
    return pd.DataFrame(rows).set_index(["senaryo", "model"]).round(3)


def linear_coefficients(df: pd.DataFrame, subject: str, top: int = 12) -> pd.DataFrame:
    """Profil değişkenleriyle kurulan doğrusal modelin standartlaştırılmış katsayıları.

    Sayısal değişkenler standartlaştırıldığı için katsayı "1 standart sapma
    artışın final notuna etkisi (puan)" olarak okunur.
    """
    d = _prep(df, subject)
    numeric, categorical = _features(False)
    pipe = Pipeline([("prep", _preprocessor(numeric, categorical)),
                     ("model", LinearRegression())]).fit(d[numeric + categorical], d["G3"])
    names = pipe.named_steps["prep"].get_feature_names_out()
    coef = pd.Series(pipe.named_steps["model"].coef_, index=names)
    coef.index = [n.split("__", 1)[1] for n in coef.index]
    out = coef.reindex(coef.abs().sort_values(ascending=False).index).head(top).to_frame("katsayi")
    out["etiket"] = [_readable(n) for n in out.index]
    out.index.name = "ozellik"
    return out.round(3)


def _readable(name: str) -> str:
    """'Mjob_at_home' -> 'Anne mesleği = at_home', 'failures' -> 'Geçmiş başarısızlık'"""
    if name in config.LABELS:
        return config.LABELS[name]
    for col in sorted(PROFILE_CATEGORICAL, key=len, reverse=True):
        if name.startswith(col + "_"):
            value = name[len(col) + 1:]
            value = {"True": "Evet", "False": "Hayır"}.get(value, value)
            value = config.VALUE_LABELS.get(col, {}).get(value, value)
            return f"{config.LABELS.get(col, col)} = {value}"
    return name


def evaluate_pass_classifier(df: pd.DataFrame, subject: str,
                             seed: int = config.RANDOM_SEED) -> dict:
    """Sadece profil bilgisiyle 'geçer / kalır' tahmini (lojistik regresyon)."""
    d = df[df["subject"] == subject].copy()
    for c in config.BINARY_YES_NO:
        d[c] = d[c].astype(str)
    numeric, categorical = _features(False)
    X, y = d[numeric + categorical], d["passed"]
    pipe = Pipeline([("prep", _preprocessor(numeric, categorical)),
                     ("model", LogisticRegression(max_iter=2000, class_weight="balanced"))])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    res = cross_validate(pipe, X, y, cv=cv,
                         scoring=("accuracy", "roc_auc", "recall", "balanced_accuracy"))
    # "kalacak" sınıfı için duyarlılık: riskli öğrencilerin ne kadarı yakalanıyor?
    res_fail = cross_validate(pipe, X, ~y, cv=cv, scoring="recall")
    return {
        "ders": subject,
        "dogruluk": round(float(res["test_accuracy"].mean()), 3),
        "dengeli_dogruluk": round(float(res["test_balanced_accuracy"].mean()), 3),
        "roc_auc": round(float(res["test_roc_auc"].mean()), 3),
        "kalanlari_yakalama": round(float(res_fail["test_score"].mean()), 3),
        "taban_dogruluk": round(float(max(y.mean(), 1 - y.mean())), 3),
    }
