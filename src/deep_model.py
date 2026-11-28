"""LSTM sur sequences.parquet — meme protocole que baseline.py.

Usage : python src/deep_model.py                 (echantillon 300k)
        python src/deep_model.py --data data/processed_full   (jeu complet)

Protocole §4 : entrainement supervise sur train (labels HDFS), modele retenu
sur val (PR-AUC), seuil maximisant le F1 sur val applique une fois au test ;
metriques P/R/F1/PR-AUC ; trace dans eval/runs_log.csv.
"""
import argparse
import json
import random
import subprocess
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
)
from torch.utils.data import DataLoader, TensorDataset

ROOT = Path(__file__).resolve().parent.parent
SEQUENCES = ROOT / "data" / "processed" / "sequences.parquet"
LABELS = ROOT / "data" / "raw" / "anomaly_label.csv"
RUNS_LOG = ROOT / "eval" / "runs_log.csv"
SEED = 42
UNK_IDX = 26  # pad=0, templates 1..25, UNK(-1) -> 26
VOCAB = 27
EPOCHS = 30
BATCH = 256
LR = 1e-3
HIDDEN = 64
EMBED = 32


def load_seed() -> int:
    try:
        for line in open(ROOT / ".env", encoding="utf-8"):
            if line.startswith("RANDOM_SEED="):
                return int(line.split("=", 1)[1].strip())
    except (OSError, ValueError):
        pass
    return SEED


def load_dataset() -> pd.DataFrame:
    seq = pd.read_parquet(SEQUENCES)
    labels = pd.read_csv(LABELS).rename(columns={"BlockId": "block_id"})
    labels["y"] = (labels["Label"] == "Anomaly").astype(int)
    df = seq.merge(labels[["block_id", "y"]], on="block_id", how="left")
    df = df.dropna(subset=["y"])
    df["y"] = df["y"].astype(int)
    return df


def encode(ids) -> list:
    # pad=0 ; template t -> t ; UNK(-1) -> UNK_IDX
    return [UNK_IDX if t < 0 else int(t) for t in ids]


def to_tensor(ids_lists, max_len) -> torch.Tensor:
    # uint8 : ids <= 255, divise par 8 la RAM (jeu complet = 575k sequences)
    x = torch.zeros((len(ids_lists), max_len), dtype=torch.uint8)
    for i, ids in enumerate(ids_lists):
        enc = encode(ids)[:max_len]
        if enc:
            x[i, : len(enc)] = torch.tensor(enc, dtype=torch.uint8)
    return x


class LstmAnomaly(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(VOCAB, EMBED, padding_idx=0)
        self.lstm = nn.LSTM(EMBED, HIDDEN, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(HIDDEN, 32), nn.ReLU(), nn.Linear(32, 1)
        )

    def forward(self, x):
        # pack : backward dense sur les vrais pas (h[:,-1] sur tenser padde
        # declenche un chemin autograd 47x plus lent + etat pollue par le pad)
        lens = (x != 0).sum(1).clamp(min=1).cpu()
        packed = nn.utils.rnn.pack_padded_sequence(
            self.emb(x.long()), lens, batch_first=True, enforce_sorted=False
        )
        _, (h, _) = self.lstm(packed)
        return self.head(h[0]).squeeze(1)


def predict(model, loader) -> np.ndarray:
    model.eval()
    out = []
    with torch.no_grad():
        for xb, _ in loader:
            out.append(torch.sigmoid(model(xb)).numpy())
    return np.concatenate(out)


def run(data_dir: str | None = None) -> dict:
    global SEQUENCES, VOCAB, UNK_IDX
    if data_dir:
        SEQUENCES = Path(data_dir) / "sequences.parquet"
    t0 = time.time()
    seed = load_seed()
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    df = load_dataset()
    # vocab dynamique : le jeu complet a 45 templates (le sample 25)
    max_t = max((max(ids) for ids in df["template_ids"] if len(ids)), default=1)
    UNK_IDX = int(max_t) + 1
    VOCAB = UNK_IDX + 1
    tr_mask = df["split"] == "train"
    va_mask = df["split"] == "val"
    te_mask = df["split"] == "test"
    y = df["y"].to_numpy()

    max_len = int(df["template_ids"].apply(len).max())
    x_all = to_tensor(list(df["template_ids"]), max_len)
    ds = TensorDataset(x_all, torch.tensor(y, dtype=torch.float32))
    n = len(df)
    idx = np.arange(n)
    loaders = {}
    for name, mask in (("train", tr_mask), ("val", va_mask), ("test", te_mask)):
        sub = torch.utils.data.Subset(ds, idx[mask.to_numpy()])
        loaders[name] = DataLoader(
            sub,
            batch_size=BATCH,
            shuffle=(name == "train"),
            generator=torch.Generator().manual_seed(seed),
        )

    model = LstmAnomaly()
    n_pos = int(y[tr_mask.to_numpy()].sum())
    n_neg = int(tr_mask.sum()) - n_pos
    pos_weight = torch.tensor(n_neg / max(n_pos, 1))
    crit = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    opt = torch.optim.Adam(model.parameters(), lr=LR)

    best_auc, best_state = -1.0, None
    for ep in range(EPOCHS):
        t_ep = time.time()
        model.train()
        for xb, yb in loaders["train"]:
            opt.zero_grad()
            loss = crit(model(xb), yb)
            loss.backward()
            opt.step()
        s_val = predict(model, loaders["val"])
        auc = average_precision_score(y[va_mask.to_numpy()], s_val)
        if auc > best_auc:
            best_auc, best_state = auc, {k: v.clone() for k, v in model.state_dict().items()}
        if (ep + 1) % 5 == 0:
            print(f"epoch {ep + 1}/{EPOCHS} auc_val={auc:.4f} ({time.time() - t_ep:.1f}s)", flush=True)
    model.load_state_dict(best_state)

    # seuil sur val : anomalous si score > seuil (score = proba anomalie)
    s_val = predict(model, loaders["val"])
    y_va = y[va_mask.to_numpy()]
    best_f1, best_t = -1.0, 0.5
    for q in np.linspace(0.5, 0.99, 50):
        t = float(np.quantile(s_val, q))
        f1 = f1_score(y_va, s_val > t, zero_division=0)
        if f1 > best_f1:
            best_f1, best_t = f1, t

    # modele + seuil figes pour l'agent d'explication
    torch.save(
        {"state_dict": model.state_dict(), "seuil": best_t, "max_len": max_len},
        SEQUENCES.parent / "lstm.pt",
    )

    s_te = predict(model, loaders["test"])
    y_te = y[te_mask.to_numpy()]
    pred = s_te > best_t
    metrics = {
        "precision": float(precision_score(y_te, pred, zero_division=0)),
        "recall": float(recall_score(y_te, pred, zero_division=0)),
        "f1": float(f1_score(y_te, pred, zero_division=0)),
        "pr_auc": float(average_precision_score(y_te, s_te)),
    }

    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout.strip()
    try:
        jeu_src = json.loads((SEQUENCES.parent / "stats.json").read_text())["input"]
    except (OSError, KeyError, json.JSONDecodeError):
        jeu_src = ""
    jeu = f"HDFS_v1_{'sample300k' if 'sample' in jeu_src else 'full'}"
    rows = [
        {
            "date": date.today().isoformat(),
            "commit": commit,
            "modele": "lstm",
            "version": f"torch-{torch.__version__}",
            "temperature": "",
            "jeu_de_test": jeu,
            "metrique": k,
            "valeur": round(v, 4),
            "remarque": (
                f"seed={seed}; epochs={EPOCHS}; seuil_val={best_t:.4f}; "
                f"max_len={max_len}; val_auc={best_auc:.4f}; "
                f"n_test={int(te_mask.sum())}; anormaux_test={int(y_te.sum())}"
            ),
        }
        for k, v in metrics.items()
    ]
    pd.DataFrame(rows).to_csv(RUNS_LOG, mode="a", header=False, index=False)

    # comparaison directe avec la baseline (dernier f1 isolation_forest logged)
    base_f1 = None
    try:
        log = pd.read_csv(RUNS_LOG)
        b = log[(log["modele"] == "isolation_forest") & (log["metrique"] == "f1")]
        if len(b):
            base_f1 = float(b.iloc[-1]["valeur"])
    except (OSError, pd.errors.ParserError):
        pass

    stats = {
        **metrics,
        "val_f1_best": round(best_f1, 4),
        "val_auc_best": round(best_auc, 4),
        "seuil_val": round(best_t, 4),
        "n_blocks": int(n),
        "n_test": int(te_mask.sum()),
        "seconds": round(time.time() - t0, 1),
        "baseline_f1": base_f1,
        "bat_baseline": None if base_f1 is None else bool(metrics["f1"] > base_f1),
    }
    print("RESULTATS " + json.dumps(stats))
    return stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=None, help="dossier data/processed* a utiliser")
    args = ap.parse_args()
    run(args.data)


if __name__ == "__main__":
    main()
