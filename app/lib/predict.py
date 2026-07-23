"""Lógica de predição pura (sem Streamlit) — carrega artefatos e prevê.

O artefato .pkl guarda {pipeline, classes, features, track}. O pipeline já
contém o pré-processamento, então basta montar um DataFrame de 1 linha com as
colunas de `features` e chamar predict_proba.
"""

from __future__ import annotations

from functools import lru_cache

import joblib
import pandas as pd
from app.lib.paths import MODELS
from app.lib.schema import CATEGORICAL, RISK_CLASSES


@lru_cache(maxsize=2)
def load_artifact(track: str) -> dict:
    return joblib.load(MODELS / f"track_{track.lower()}.pkl")


def _build_row(track: str, values: dict) -> pd.DataFrame:
    art = load_artifact(track)
    row = {}
    for col in art["features"]:
        if col == "BMI":
            row[col] = values["Weight"] / (values["Height"] ** 2)
        else:
            row[col] = values[col]
    X = pd.DataFrame([row])[art["features"]]
    for c in CATEGORICAL:
        if c in X.columns:
            X[c] = X[c].astype(str)
    return X


def predict(track: str, values: dict) -> dict:
    """Retorna classe prevista, probabilidades por classe e (Track A) o IMC."""
    art = load_artifact(track)
    X = _build_row(track, values)
    proba = art["pipeline"].predict_proba(X)[0]
    probs = dict(zip(art["classes"], (float(p) for p in proba), strict=False))
    top = max(probs, key=probs.get)
    out = {"classe": top, "probs": probs}
    if track.upper() == "A":
        out["bmi"] = float(values["Weight"] / (values["Height"] ** 2))
    if track.upper() == "B":
        out["risco"] = float(sum(p for c, p in probs.items() if c in RISK_CLASSES))
    return out
