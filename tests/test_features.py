"""Testes da Fase 2 — engenharia de features."""

import numpy as np

from obesity.config import load_config
from obesity.data import load_clean
from obesity.features import build_xy, engineer

CFG = load_config()


def test_bmi_correto():
    df = engineer(load_clean(CFG))
    esperado = df["Weight"] / (df["Height"] ** 2)
    assert np.allclose(df["BMI"], esperado)


def test_age_truncada_para_inteiro():
    df = engineer(load_clean(CFG))
    assert df["Age"].dtype.kind in "iu"
    assert (df["Age"] >= 14).all() and (df["Age"] <= 61).all()


def test_track_b_nao_tem_antropometria():
    X, _ = build_xy(CFG, track="B")
    assert not ({"Weight", "Height", "BMI"} & set(X.columns))


def test_track_a_tem_bmi():
    X, _ = build_xy(CFG, track="A")
    assert "BMI" in X.columns


def test_alvo_tem_7_classes():
    _, y = build_xy(CFG, track="B")
    assert y.nunique() == 7
