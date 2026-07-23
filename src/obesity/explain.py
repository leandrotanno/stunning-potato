"""Fase 4 — explicabilidade do Track B (risco comportamental) com SHAP.

O Track A é uma calculadora de IMC — não há nada interessante a explicar.
O valor clínico está no Track B: *quais hábitos* empurram o risco. Usamos
TreeExplainer no XGBoost (dentro do pipeline) e agregamos a importância por
|SHAP| médio entre amostras e classes, gerando um ranking legível pra equipe médica.
"""

from __future__ import annotations

import joblib
import matplotlib.pyplot as plt
import numpy as np
import shap

from obesity.config import load_config
from obesity.evaluate import rebuild_split

ACCENT = "#E8A33D"


def shap_importance(cfg, fig_dir):
    art = joblib.load(cfg.path("models") / "track_b.pkl")
    pipe = art["pipeline"]
    prep, model = pipe.named_steps["prep"], pipe.named_steps["model"]

    X_te, _, _ = rebuild_split(cfg, "B")
    X_t = prep.transform(X_te)
    feat_names = list(prep.get_feature_names_out())

    explainer = shap.TreeExplainer(model)
    sv = explainer.shap_values(X_t)  # multiclass -> lista ou array 3D

    # normaliza pra array (n_amostras, n_features, n_classes)
    arr = np.stack(sv, axis=-1) if isinstance(sv, list) else np.asarray(sv)
    if arr.ndim == 2:  # binário improvável aqui, mas por segurança
        arr = arr[..., None]
    # importância global = média de |SHAP| sobre amostras e classes
    importance = np.abs(arr).mean(axis=(0, 2))
    ordem = np.argsort(importance)[::-1]

    fig, ax = plt.subplots(figsize=(9, 6))
    top = ordem[::-1]  # pra barh crescente
    ax.barh([feat_names[i] for i in top], importance[top], color=ACCENT)
    ax.set_xlabel("Importância média |SHAP| (impacto no risco)")
    ax.set_title("Track B — o que empurra o risco de obesidade (comportamental)")
    plt.tight_layout()
    out = fig_dir / "09_shap_importance_b.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    plt.close()

    ranking = [(feat_names[i], round(float(importance[i]), 4)) for i in ordem]
    return out, ranking


def main():
    cfg = load_config()
    fig_dir = cfg.path("figures")
    out, ranking = shap_importance(cfg, fig_dir)
    print("=== Track B — ranking de importância (SHAP) ===")
    for nome, val in ranking:
        print(f"  {nome:32s} {val:.4f}")
    print(f"\nfigura -> {out.name}")


if __name__ == "__main__":
    main()
