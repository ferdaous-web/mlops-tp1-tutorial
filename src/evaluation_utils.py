"""Fonctions communes pour evaluer les detecteurs d'anomalies binaires."""
import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def compute_binary_metrics(y_true, y_pred, anomaly_scores) -> dict:
    """Calcule P/R/F1, PR-AUC et matrice de confusion (classe positive = anomalie)."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    anomaly_scores = np.asarray(anomaly_scores, dtype=float)

    if not (len(y_true) == len(y_pred) == len(anomaly_scores)):
        raise ValueError("y_true, y_pred et anomaly_scores doivent avoir la meme longueur.")
    if len(y_true) == 0:
        raise ValueError("Les donnees d'evaluation ne doivent pas etre vides.")

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "pr_auc": float(average_precision_score(y_true, anomaly_scores)),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }
