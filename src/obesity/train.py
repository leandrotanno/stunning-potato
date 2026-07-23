"""Fase 3 — modelagem dos dois tracks.

Fluxo (por track):
  1. split estratificado treino/teste (teste nunca é tocado até o fim);
  2. bake-off honesto: Dummy (baseline) vs LogReg vs RandomForest vs XGBoost,
     comparados por f1_macro em StratifiedKFold no treino;
  3. Optuna afina o XGBoost (finalista) no treino;
  4. refit no treino inteiro e avaliação única no teste held-out;
  5. persiste o pipeline (.pkl) + metadata.json.

Tudo dentro de Pipeline(prep -> model): o pré-processamento é fitado por fold,
sem vazamento. Track A embute antropometria (~diagnóstico); Track B não
(~risco comportamental). O contraste A vs B é a própria ablação do IMC.
"""

from __future__ import annotations

import json
import platform
import warnings
from datetime import UTC, datetime

import joblib
import numpy as np
import optuna
import sklearn
import xgboost
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

from obesity.config import load_config
from obesity.features import build_xy
from obesity.preprocessing import make_pipeline

warnings.filterwarnings("ignore")
optuna.logging.set_verbosity(optuna.logging.WARNING)


def _cv(seed: int) -> StratifiedKFold:
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)


def bakeoff(X_tr, y_tr, cfg, track: str) -> dict[str, dict]:
    """Compara famílias de modelo por f1_macro/accuracy no treino (CV)."""
    seed = cfg.seed
    n_classes = len(np.unique(y_tr))
    candidatos = {
        "Dummy": DummyClassifier(strategy="most_frequent"),
        "LogReg": LogisticRegression(max_iter=2000, random_state=seed),
        "RandomForest": RandomForestClassifier(n_estimators=400, random_state=seed, n_jobs=-1),
        "XGBoost": XGBClassifier(
            tree_method="hist",
            num_class=n_classes,
            random_state=seed,
            n_estimators=400,
            eval_metric="mlogloss",
        ),
    }
    resultados = {}
    for nome, modelo in candidatos.items():
        pipe = make_pipeline(modelo, cfg, track)
        f1 = cross_val_score(pipe, X_tr, y_tr, cv=_cv(seed), scoring="f1_macro", n_jobs=-1)
        acc = cross_val_score(pipe, X_tr, y_tr, cv=_cv(seed), scoring="accuracy", n_jobs=-1)
        resultados[nome] = {
            "f1_macro": round(float(f1.mean()), 4),
            "f1_std": round(float(f1.std()), 4),
            "accuracy": round(float(acc.mean()), 4),
        }
    return resultados


def tune_xgb(X_tr, y_tr, cfg, track: str) -> dict:
    """Optuna afina o XGBoost por f1_macro (CV no treino)."""
    seed = cfg.seed
    n_classes = len(np.unique(y_tr))
    opt = cfg["models"]["optuna"]

    def objective(trial: optuna.Trial) -> float:
        params = {
            "n_estimators": trial.suggest_int("n_estimators", 200, 800, step=100),
            "max_depth": trial.suggest_int("max_depth", 3, 10),
            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
            "subsample": trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
            "min_child_weight": trial.suggest_int("min_child_weight", 1, 10),
            "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10.0, log=True),
        }
        model = XGBClassifier(
            tree_method="hist",
            num_class=n_classes,
            random_state=seed,
            eval_metric="mlogloss",
            **params,
        )
        pipe = make_pipeline(model, cfg, track)
        score = cross_val_score(pipe, X_tr, y_tr, cv=_cv(seed), scoring="f1_macro", n_jobs=-1)
        return float(score.mean())

    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(
        objective, n_trials=opt["n_trials"], timeout=opt["timeout"], show_progress_bar=False
    )
    return {
        "best_params": study.best_params,
        "best_cv_f1_macro": round(study.best_value, 4),
        "n_trials": len(study.trials),
    }


def train_track(track: str, cfg) -> dict:
    titulo = "diagnóstico (com IMC)" if track == "A" else "risco comportamental"
    print(f"\n{'=' * 60}\n  TRACK {track} — {titulo}\n{'=' * 60}")
    X, y_str = build_xy(cfg, track)
    le = LabelEncoder().fit(y_str)
    y = le.transform(y_str)

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=cfg["split"]["test_size"], random_state=cfg.seed, stratify=y
    )

    print("  [1/3] bake-off...")
    bake = bakeoff(X_tr, y_tr, cfg, track)
    for nome, m in bake.items():
        print(f"        {nome:13s} f1_macro={m['f1_macro']:.3f}  acc={m['accuracy']:.3f}")

    print("  [2/3] Optuna (XGBoost)...")
    tuned = tune_xgb(X_tr, y_tr, cfg, track)
    print(
        f"        melhor CV f1_macro={tuned['best_cv_f1_macro']:.3f} em {tuned['n_trials']} trials"
    )

    print("  [3/3] refit + avaliação no teste held-out...")
    final = XGBClassifier(
        tree_method="hist",
        num_class=len(le.classes_),
        random_state=cfg.seed,
        eval_metric="mlogloss",
        **tuned["best_params"],
    )
    pipe = make_pipeline(final, cfg, track).fit(X_tr, y_tr)
    pred = pipe.predict(X_te)
    test_acc = round(float(accuracy_score(y_te, pred)), 4)
    test_f1 = round(float(f1_score(y_te, pred, average="macro")), 4)
    print(
        f"        TESTE: accuracy={test_acc:.3f}  f1_macro={test_f1:.3f}  "
        f"{'✅' if test_acc >= 0.75 else '⚠️'} (meta >75%)"
    )

    # persiste o artefato self-contained pro app
    out = cfg.path("models") / f"track_{track.lower()}.pkl"
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "pipeline": pipe,
            "classes": list(le.classes_),
            "features": list(X.columns),
            "track": track,
        },
        out,
    )

    report = classification_report(
        y_te, pred, target_names=le.classes_, output_dict=True, zero_division=0
    )
    return {
        "track": track,
        "bakeoff": bake,
        "optuna": tuned,
        "test": {"accuracy": test_acc, "f1_macro": test_f1},
        "n_features": X.shape[1],
        "classes": list(le.classes_),
        "per_class_f1": {k: round(v["f1-score"], 3) for k, v in report.items() if k in le.classes_},
        "artifact": out.name,
    }


def main() -> None:
    cfg = load_config()
    meta = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "seed": cfg.seed,
        "versions": {
            "python": platform.python_version(),
            "sklearn": sklearn.__version__,
            "xgboost": xgboost.__version__,
            "optuna": optuna.__version__,
        },
        "tracks": {},
    }
    for track in ("A", "B"):
        meta["tracks"][track] = train_track(track, cfg)

    out = cfg.path("models") / "metadata.json"
    out.write_text(json.dumps(meta, indent=2, ensure_ascii=False))

    print(f"\n{'=' * 60}\n  RESUMO\n{'=' * 60}")
    for t, r in meta["tracks"].items():
        print(f"  Track {t}: teste acc={r['test']['accuracy']:.1%}  f1={r['test']['f1_macro']:.1%}")
    print(f"  metadata: {out.relative_to(out.parents[2])}")


if __name__ == "__main__":
    main()
