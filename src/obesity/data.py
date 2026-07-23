"""Fase 1 — camada de dados.

Limpeza determinística e tipagem da base bruta. A função canônica é
`load_clean(cfg)`: sempre parte do CSV cru e reaplica as mesmas transformações,
então nenhuma etapa posterior depende dos dtypes do checkpoint em disco.

Transformações (documentadas no dicionário de dados):
  1. remove duplicatas exatas (24 linhas);
  2. arredonda ordinais ruidosos (ruído decimal do dado sintético) pro inteiro
     mais próximo — FCVC, NCP, CH2O, FAF, TUE;
  3. faz clip desses ordinais pros intervalos válidos da escala;
  4. tipa categóricas nominais e ordinais (com ordem) e o alvo.

CLI:
    python -m obesity.data          # limpa e grava data/interim/obesity_clean.csv
"""

from __future__ import annotations

import pandas as pd

from obesity.config import Config, load_config

# Intervalos válidos das escalas ordinais (dicionário de dados).
ORDINAL_BOUNDS: dict[str, tuple[int, int]] = {
    "FCVC": (1, 3),
    "NCP": (1, 4),
    "CH2O": (1, 3),
    "FAF": (0, 3),
    "TUE": (0, 2),
}

# Ordem clínica natural do alvo (abaixo do peso -> obesidade III).
TARGET_ORDER: list[str] = [
    "Insufficient_Weight",
    "Normal_Weight",
    "Overweight_Level_I",
    "Overweight_Level_II",
    "Obesity_Type_I",
    "Obesity_Type_II",
    "Obesity_Type_III",
]


def load_raw(cfg: Config) -> pd.DataFrame:
    """Lê o CSV bruto sem nenhuma transformação."""
    return pd.read_csv(cfg.path("raw"))


def _round_ordinals(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Arredonda e faz clip dos ordinais ruidosos pros limites da escala."""
    for col in cols:
        rounded = df[col].round().astype("int64")
        if col in ORDINAL_BOUNDS:
            lo, hi = ORDINAL_BOUNDS[col]
            rounded = rounded.clip(lower=lo, upper=hi)
        df[col] = rounded
    return df


def _type_categoricals(df: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    """Converte nominais e ordinais pra `category` (ordinais com ordem)."""
    for col in cfg["categorical_nominal"]:
        df[col] = df[col].astype("category")

    for col, order in cfg["categorical_ordinal"].items():
        df[col] = pd.Categorical(df[col], categories=order, ordered=True)

    df[cfg.target] = pd.Categorical(df[cfg.target], categories=TARGET_ORDER, ordered=True)
    return df


def clean(df: pd.DataFrame, cfg: Config) -> tuple[pd.DataFrame, dict]:
    """Aplica a limpeza completa. Retorna (df_limpo, relatório)."""
    n_before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    n_after_dedup = len(df)

    df = _round_ordinals(df, cfg["round_to_int"])
    df = _type_categoricals(df, cfg)

    report = {
        "rows_raw": n_before,
        "rows_deduped": n_after_dedup,
        "duplicates_removed": n_before - n_after_dedup,
        "rounded_ordinals": cfg["round_to_int"],
        "nulls_remaining": int(df.isna().sum().sum()),
    }
    return df, report


def load_clean(cfg: Config | None = None) -> pd.DataFrame:
    """Fonte de verdade pras etapas seguintes: bruto -> limpo, em memória."""
    cfg = cfg or load_config()
    df, _ = clean(load_raw(cfg), cfg)
    return df


def main() -> None:
    cfg = load_config()
    df, report = clean(load_raw(cfg), cfg)

    out = cfg.path("interim") / "obesity_clean.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)

    print("=== Fase 1 — limpeza ===")
    for k, v in report.items():
        print(f"  {k}: {v}")
    print(f"  checkpoint: {out.relative_to(out.parents[2])}")
    print(f"  shape final: {df.shape}")


if __name__ == "__main__":
    main()
