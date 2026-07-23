"""Fase 2 — pré-processamento sem vazamento.

`build_preprocessor` devolve um `ColumnTransformer` que ainda **não foi fitado**.
Ele só vê os dados de treino quando embrulhado num `Pipeline` dentro do
cross-validation / `.fit()` — então StandardScaler (médias/desvios) e as
categorias do OneHot vêm exclusivamente do treino. É a diferença em relação a
codificar a base inteira antes do split.

Divisão das categóricas:
  - nominais  -> OneHotEncoder (sem ordem; `drop='if_binary'` enxuga yes/no e Gender)
  - ordinais  -> OrdinalEncoder com a ordem explícita do config (CAEC, CALC)
  - numéricas -> StandardScaler (inócuo pra árvores, necessário pra LogReg)
"""

from __future__ import annotations

from sklearn.base import BaseEstimator
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from obesity.config import Config, load_config


def build_preprocessor(cfg: Config | None = None, track: str = "A") -> ColumnTransformer:
    cfg = cfg or load_config()
    feats = cfg[f"features_{track.lower()}"]
    numeric = list(feats["numeric"])

    ordinal_cfg: dict[str, list[str]] = cfg["categorical_ordinal"]
    categorical = list(feats["categorical"])
    nominal = [c for c in categorical if c not in ordinal_cfg]
    ordinal = [c for c in categorical if c in ordinal_cfg]
    ordinal_categories = [ordinal_cfg[c] for c in ordinal]

    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric),
            (
                "nom",
                OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False),
                nominal,
            ),
            (
                "ord",
                OrdinalEncoder(
                    categories=ordinal_categories,
                    handle_unknown="use_encoded_value",
                    unknown_value=-1,
                ),
                ordinal,
            ),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def make_pipeline(model: BaseEstimator, cfg: Config | None = None, track: str = "A") -> Pipeline:
    """Embrulha (preprocessor -> model) num Pipeline pronto pra fit/CV sem vazamento."""
    return Pipeline([("prep", build_preprocessor(cfg, track)), ("model", model)])


def main() -> None:
    from sklearn.dummy import DummyClassifier

    from obesity.features import build_xy

    cfg = load_config()
    for track in ("A", "B"):
        X, y = build_xy(cfg, track)
        pipe = make_pipeline(DummyClassifier(), cfg, track)
        Xt = pipe.named_steps["prep"].fit_transform(X)
        names = pipe.named_steps["prep"].get_feature_names_out()
        print(f"Track {track}: {X.shape[1]} cols de entrada -> {Xt.shape[1]} features pós-encoding")
        print(f"   saída: {list(names)}\n")


if __name__ == "__main__":
    main()
