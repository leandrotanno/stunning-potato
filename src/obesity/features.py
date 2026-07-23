"""Fase 2 — engenharia de features e construção dos conjuntos X/y por track.

Filosofia: este dataset **não pede** feature engineering pesada. Composições
lineares (ex.: TUE-FAF) são redundantes pra modelos de árvore e só sujam a
atribuição do SHAP. A engenharia honesta aqui é:

  1. derivar `BMI` (feature central do Track A; removida do Track B);
  2. normalizar `Age` pra anos completos (truncar, não arredondar);
  3. encoding ordinal/nominal/binário disciplinado (em `preprocessing.py`);
  4. construir os dois conjuntos de features (A = diagnóstico, B = comportamental).

A separação treino/teste e o *fit* dos encoders acontecem depois, dentro do
Pipeline — nunca aqui — pra garantir zero vazamento.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from obesity.config import Config, load_config
from obesity.data import load_clean


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    """Adiciona features derivadas. Não faz split nem fit de nada."""
    df = df.copy()
    df["BMI"] = df["Weight"] / (df["Height"] ** 2)
    # idade em anos completos (trunca, não arredonda: 24.9 anos -> 24)
    df["Age"] = np.trunc(df["Age"]).astype("int64")
    return df


def _feature_cols(cfg: Config, track: str) -> list[str]:
    feats = cfg[f"features_{track.lower()}"]
    return list(feats["numeric"]) + list(feats["categorical"])


def build_xy(
    cfg: Config | None = None,
    track: str = "A",
    df: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.Series]:
    """Monta (X, y) pro track pedido ('A' diagnóstico | 'B' comportamental).

    X sai com categóricas como `str` (object) — o `ColumnTransformer` cuida do
    encoding. y sai como `str`. Garante que o Track B não contém antropometria.
    """
    cfg = cfg or load_config()
    df = engineer(df if df is not None else load_clean(cfg))

    cols = _feature_cols(cfg, track)
    X = df[cols].copy()

    # categóricas -> str puro, pra não depender de dtype category no encoder
    cat_cols = cfg[f"features_{track.lower()}"]["categorical"]
    for c in cat_cols:
        X[c] = X[c].astype(str)

    y = df[cfg.target].astype(str)

    if track.upper() == "B":
        vazamento = {"Weight", "Height", "BMI"} & set(X.columns)
        if vazamento:
            raise ValueError(f"Track B não pode conter antropometria: {vazamento}")

    return X, y


def main() -> None:
    cfg = load_config()
    for track in ("A", "B"):
        X, y = build_xy(cfg, track)
        print(f"Track {track}: X={X.shape}  |  {len(X.columns)} features -> {list(X.columns)}")
    print(f"\ny: {y.nunique()} classes -> {sorted(y.unique())}")


if __name__ == "__main__":
    main()
