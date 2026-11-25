"""Baseline Isolation Forest sur compteurs d'evenements par bloc.

Usage : python src/baseline.py   (attend data/processed/events.parquet)

Protocole §4 : fit sur train sans labels ; seuil maximisant le F1 sur val,
applique une fois au test ; metriques P/R/F1/PR-AUC ; trace dans eval/runs_log.csv.
"""
import json
import subprocess
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
)

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "data" / "processed" / "events.parquet"
LABELS = ROOT / "data" / "raw" / "anomaly_label.csv"
RUNS_LOG = ROOT / "eval" / "runs_log.csv"
SEED = 42


def load_seed() -> int:
    try:
        for line in open(ROOT / ".env", encoding="utf-8"):
            if line.startswith("RANDOM_SEED="):
                return int(line.split("=", 1)[1].strip())
    except (OSError, ValueError):
        pass
    return SEED


def load_dataset() -> pd.DataFrame:
    events = pd.read_parquet(EVENTS)
    # compteurs de templates par bloc (UNK -1 compris comme caractéristique)
    counts = (
        pd.crosstab(events["block_id"], events["template_id"])
        .rename(columns=lambda c: f"t{c}")
        .reset_index()
    )
    labels = pd.read_csv(LABELS).rename(columns={"BlockId": "block_id"})
    labels["y"] = (labels["Label"] == "Anomaly").astype(int)
    split = events[["block_id", "split"]].drop_duplicates("block_id")
    df = counts.merge(split, on="block_id").merge(
        labels[["block_id", "y"]], on="block_id", how="left"
    )
    df = df.dropna(subset=["y"])
    df["y"] = df["y"].astype(int)
    return df


def run() -> dict:
    t0 = time.time()
    seed = load_seed()
    df = load_dataset()
    feature_cols = [c for c in df.columns if c.startswith("t")]
    X = df[feature_cols].to_numpy(dtype=float)
    y = df["y"].to_numpy()

    tr, va, te = (df["split"] == s for s in ("train", "val", "test"))
    clf = IsolationForest(n_estimators=100, random_state=seed, n_jobs=-1)
    clf.fit(X[tr])

    # seuil sur val : anomalous si score < seuil (score = decision_function)
    s_val = clf.decision_function(X[va])
    best_f1, best_t = -1.0, 0.0
    for q in np.linspace(0.01, 0.5, 50):
        t = float(np.quantile(s_val, q))
        f1 = f1_score(y[va], s_val < t, zero_division=0)
        if f1 > best_f1:
            best_f1, best_t = f1, t

    s_te = clf.decision_function(X[te])
    pred = s_te < best_t
    metrics = {
        "precision": float(precision_score(y[te], pred, zero_division=0)),
        "recall": float(recall_score(y[te], pred, zero_division=0)),
        "f1": float(f1_score(y[te], pred, zero_division=0)),
        "pr_auc": float(average_precision_score(y[te], s_te)),
    }

    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout.strip()
    try:
        jeu_src = json.loads((EVENTS.parent / "stats.json").read_text())["input"]
    except (OSError, KeyError, json.JSONDecodeError):
        jeu_src = ""
    jeu = f"HDFS_v1_{'sample300k' if 'sample' in jeu_src else 'full'}"
    rows = [
        {
            "date": date.today().isoformat(),
            "commit": commit,
            "modele": "isolation_forest",
            "version": f"sklearn-{sklearn.__version__}",
            "temperature": "",
            "jeu_de_test": jeu,
            "metrique": k,
            "valeur": round(v, 4),
            "remarque": (
                f"seed={seed}; seuil_val={best_t:.4f}; "
                f"templates={len(feature_cols)}; n_test={int(te.sum())}; "
                f"anormaux_test={int(y[te].sum())}"
            ),
        }
        for k, v in metrics.items()
    ]
    header = not RUNS_LOG.exists()
    pd.DataFrame(rows).to_csv(
        RUNS_LOG, mode="a", header=header, index=False
    )

    stats = {
        **metrics,
        "val_f1_best": round(best_f1, 4),
        "seuil_val": round(best_t, 4),
        "n_blocks": int(len(df)),
        "n_test": int(te.sum()),
        "seconds": round(time.time() - t0, 1),
    }
    print("RESULTATS " + json.dumps(stats))
    return stats


def main() -> None:
    run()


if __name__ == "__main__":
    main()
