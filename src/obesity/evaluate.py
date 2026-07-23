"""Fase 4 — avaliação aprofundada dos dois tracks.

Gera, a partir dos artefatos treinados:
  - matrizes de confusão no teste held-out (Track A e B);
  - relatório por classe (precision/recall/f1);
  - a **ablação do IMC**: acurácia com todas as features -> sem BMI ->
    sem antropometria (= comportamental), provando que o desempenho do
    Track A vem da antropometria.

Reconstrói o mesmo split do train.py (mesma seed) — o teste continua o mesmo.
"""

from __future__ import annotations

import joblib
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import LabelEncoder

from obesity.config import load_config
from obesity.data import TARGET_ORDER
from obesity.features import build_xy

ACCENT, ACCENT2 = "#E8A33D", "#2A7F8C"


def rebuild_split(cfg, track: str):
    """Reproduz exatamente o split do train.py."""
    X, y_str = build_xy(cfg, track)
    le = LabelEncoder().fit(y_str)
    y = le.transform(y_str)
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=cfg["split"]["test_size"], random_state=cfg.seed, stratify=y
    )
    return X_te, y_te, le


def confusion_figures(cfg, fig_dir):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    for ax, track, titulo in zip(
        axes,
        ("A", "B"),
        ("Track A — diagnóstico (com IMC)", "Track B — comportamental"),
        strict=False,
    ):
        art = joblib.load(cfg.path("models") / f"track_{track.lower()}.pkl")
        X_te, y_te, le = rebuild_split(cfg, track)
        pred = art["pipeline"].predict(X_te)
        # reordena rótulos pra ordem clínica
        order_idx = [list(le.classes_).index(c) for c in TARGET_ORDER]
        cm = confusion_matrix(y_te, pred, labels=order_idx)
        labels = [c.replace("_", "\n") for c in TARGET_ORDER]
        ConfusionMatrixDisplay(cm, display_labels=labels).plot(
            ax=ax, cmap="YlGnBu", colorbar=False, values_format="d"
        )
        ax.set_title(titulo, fontsize=12)
        ax.tick_params(axis="x", labelrotation=90, labelsize=7)
        ax.tick_params(axis="y", labelsize=7)
    plt.tight_layout()
    out = fig_dir / "06_matrizes_confusao.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    plt.close()
    return out


def ablacao_imc(cfg, fig_dir):
    """Prova formal: remover antropometria derruba a acurácia até o nível comportamental."""
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

    X_full, y = build_xy(cfg, "A")  # já contém BMI, Weight, Height
    seed = cfg.seed
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    rf = RandomForestClassifier(n_estimators=400, random_state=seed, n_jobs=-1)

    # split de colunas dirigido pelo config (não por dtype)
    num_all = cfg["features_a"]["numeric"]
    cat_all = cfg["features_a"]["categorical"]
    ordinal_cfg = cfg["categorical_ordinal"]

    cenarios = {
        "Todas as features\n(+ IMC)": X_full,
        "Sem IMC": X_full.drop(columns=["BMI"]),
        "Sem IMC, peso\ne altura\n(= comportamental)": X_full.drop(
            columns=["BMI", "Weight", "Height"]
        ),
    }
    accs = {}
    for nome, Xc in cenarios.items():
        cols = set(Xc.columns)
        num = [c for c in num_all if c in cols]
        ordc = [c for c in cat_all if c in ordinal_cfg and c in cols]
        nom = [c for c in cat_all if c not in ordinal_cfg and c in cols]
        prep = ColumnTransformer(
            [
                ("num", StandardScaler(), num),
                (
                    "nom",
                    OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False),
                    nom,
                ),
                (
                    "ord",
                    OrdinalEncoder(
                        categories=[ordinal_cfg[c] for c in ordc],
                        handle_unknown="use_encoded_value",
                        unknown_value=-1,
                    ),
                    ordc,
                ),
            ],
            remainder="drop",
            verbose_feature_names_out=False,
        )
        pipe = Pipeline([("prep", prep), ("model", rf)])
        accs[nome] = cross_val_score(pipe, Xc, y, cv=cv, scoring="accuracy", n_jobs=-1).mean()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    cores = [ACCENT2, "#6d9aa3", ACCENT]
    bars = ax.bar(range(len(accs)), list(accs.values()), color=cores)
    ax.axhline(0.75, ls="--", color="red", alpha=0.6)
    ax.text(2.4, 0.76, "meta 75%", color="red", fontsize=8)
    for b, v in zip(bars, accs.values(), strict=False):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.01, f"{v:.1%}", ha="center", fontsize=10)
    ax.set_xticks(range(len(accs)))
    ax.set_xticklabels(list(accs), fontsize=8)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Acurácia (CV 5-fold)")
    ax.set_title("Ablação do IMC: o desempenho do Track A é a antropometria")
    plt.tight_layout()
    out = fig_dir / "08_ablacao_imc.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    plt.close()
    return out, accs


def main():
    cfg = load_config()
    fig_dir = cfg.path("figures")
    fig_dir.mkdir(parents=True, exist_ok=True)

    print("=== Relatórios por classe (teste held-out) ===")
    for track in ("A", "B"):
        art = joblib.load(cfg.path("models") / f"track_{track.lower()}.pkl")
        X_te, y_te, le = rebuild_split(cfg, track)
        pred = art["pipeline"].predict(X_te)
        print(f"\n--- Track {track} ---")
        print(
            classification_report(y_te, pred, target_names=le.classes_, zero_division=0, digits=3)
        )

    cm_out = confusion_figures(cfg, fig_dir)
    print(f"matriz de confusão -> {cm_out.name}")

    abl_out, accs = ablacao_imc(cfg, fig_dir)
    print("\n=== Ablação do IMC ===")
    for k, v in accs.items():
        print(f"  {k.replace(chr(10), ' '):40s} {v:.1%}")
    print(f"figura -> {abl_out.name}")


if __name__ == "__main__":
    main()
