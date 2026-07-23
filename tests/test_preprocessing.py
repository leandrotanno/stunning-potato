"""Testes da Fase 2 — pré-processamento e garantia de não-vazamento."""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split

from obesity.config import load_config
from obesity.features import build_xy
from obesity.preprocessing import build_preprocessor, make_pipeline

CFG = load_config()


def test_binarias_viram_uma_coluna():
    X, _ = build_xy(CFG, track="B")
    prep = build_preprocessor(CFG, track="B").fit(X)
    nomes = list(prep.get_feature_names_out())
    # yes/no e Gender colapsam pra coluna única com drop='if_binary'
    assert "family_history_yes" in nomes
    assert "Gender_Male" in nomes
    assert "family_history_no" not in nomes


def test_sem_vazamento_scaler_so_ve_treino():
    """A média do StandardScaler tem que vir SÓ do treino, não da base toda."""
    X, y = build_xy(CFG, track="B")
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=CFG.seed, stratify=y
    )
    prep = build_preprocessor(CFG, track="B").fit(X_tr)  # fit SÓ no treino
    scaler = prep.named_transformers_["num"]

    media_treino = X_tr["Age"].mean()
    media_total = X["Age"].mean()
    idx_age = list(build_preprocessor(CFG, "B").fit(X_tr).transformers_[0][2]).index("Age")

    # a média aprendida bate com a do treino, não com a da base completa
    assert np.isclose(scaler.mean_[idx_age], media_treino)
    assert not np.isclose(scaler.mean_[idx_age], media_total)


def test_pipeline_treina_e_preve():
    X, y = build_xy(CFG, track="B")
    pipe = make_pipeline(LogisticRegression(max_iter=1000), CFG, track="B")
    scores = cross_val_score(pipe, X, y, cv=3, scoring="accuracy")
    assert scores.mean() > 0.5  # bem acima do acaso (1/7 ~ 14%)
