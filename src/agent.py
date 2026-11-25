"""Agent d'explication : pourquoi le LSTM juge un bloc anormal, avec citations.

Usage :
  python src/agent.py                     # 1er bloc anormal du test
  python src/agent.py --block blk_xxx     # bloc impose
  python src/agent.py --no-llm            # explication par regles (hors-ligne)

Le prompt liste les lignes du bloc numerotees [L<n>] (n = n° de ligne dans le
fichier, base 1). L'explication doit citer ces lignes. Le verificateur impose
que chaque [L<n>] designe une ligne reellement presente dans le bloc
(cle de l'A3 : taux de citations valides = 100 %).
"""
import argparse
import json
import os
import re
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import torch

import deep_model as dm

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "raw" / "anomaly_label.csv"
RUNS_LOG = ROOT / "eval" / "runs_log.csv"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:1.5b")


def block_lines(block_id: str) -> tuple[list[int], str]:
    """(line_nos 0-based du bloc, chemin du fichier de log)"""
    events = pd.read_parquet(
        ROOT / "data" / "processed" / "events.parquet",
        columns=["block_id", "line_no"],
    )
    line_nos = sorted(
        events.loc[events["block_id"] == block_id, "line_no"].astype(int).tolist()
    )
    jeu = json.loads((ROOT / "data" / "processed" / "stats.json").read_text())["input"]
    return line_nos, str(ROOT / jeu)


def read_file_lines(path: str, wanted: list[int]) -> dict[int, str]:
    """Lit uniquement les lignes demandees (passage unique)."""
    want = set(wanted)
    out: dict[int, str] = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i in want:
                out[i] = line.rstrip("\n")
            if i >= max(want):
                break
    return out


def pick_block() -> str:
    """Bloc anormal du test, privilegie celui que le LSTM detecte (deterministe)."""
    seq = pd.read_parquet(dm.SEQUENCES, columns=["block_id", "split", "template_ids"])
    labels = pd.read_csv(LABELS).rename(columns={"BlockId": "block_id"})
    anom = set(labels.loc[labels["Label"] == "Anomaly", "block_id"])
    cand = seq[(seq["split"] == "test") & (seq["block_id"].isin(anom))]
    cand = cand.sort_values("block_id")
    first = str(cand.iloc[0]["block_id"])
    for _, row in cand.head(30).iterrows():
        p = lstm_score(row["block_id"], row["template_ids"])
        if p and p["pred_anomalie"]:
            return str(row["block_id"])
    return first


def lstm_score(block_id: str, template_ids) -> dict | None:
    """Score du LSTM fige (lstm.pt). None si modele absent."""
    path = dm.SEQUENCES.parent / "lstm.pt"
    if not path.exists():
        return None
    blob = torch.load(path, map_location="cpu", weights_only=False)
    model = dm.LstmAnomaly()
    model.load_state_dict(blob["state_dict"])
    model.eval()
    enc = dm.encode(template_ids)[: blob["max_len"]]
    x = torch.zeros((1, blob["max_len"]), dtype=torch.long)
    if enc:
        x[0, : len(enc)] = torch.tensor(enc, dtype=torch.long)
    with torch.no_grad():
        score = float(torch.sigmoid(model(x)).item())
    return {"score": round(score, 4), "pred_anomalie": score > blob["seuil"]}


def build_prompt(block_id: str, lines: dict[int, str], sorted_nos: list[int]) -> str:
    listing = "\n".join(f"[L{n + 1}] {lines[n]}" for n in sorted_nos)
    return (
        "Tu es un analyste de logs HDFS. Voici les lignes du bloc "
        f"{block_id} (numero [L<n>] = numero de ligne dans le fichier) :\n\n"
        f"{listing}\n\n"
        "Explique en francais, en 4 phrases maximum, pourquoi ce bloc est "
        "anormal. Cite tes preuves avec le format [L<n>] (au moins une cite). "
        "Ne cite que des lignes qui figurent ci-dessus."
    )


def ask_ollama(prompt: str) -> str:
    body = json.dumps(
        {
            "model": OLLAMA_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0},
        }
    ).encode()
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat", data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["message"]["content"]


def rule_explanation(lines: dict[int, str], sorted_nos: list[int]) -> str:
    """Hors-ligne : explication deterministic qui cite les lignes d'erreur."""
    errs = [n for n in sorted_nos if " ERROR " in lines[n] or " FATAL " in lines[n]]
    warns = [n for n in sorted_nos if " WARN " in lines[n]]
    cites = (errs or warns or sorted_nos)[:3]
    parts = [
        f"Ce bloc contient {len(errs)} ligne(s) ERROR et {len(warns)} WARN "
        f"sur {len(sorted_nos)} lignes."
    ]
    if errs:
        parts.append("Les erreurs apparaissent notamment aux preuves "
                     + ", ".join(f"[L{n + 1}]" for n in cites) + ".")
        parts.append("Cette concentration d'erreurs signale une anomalie du bloc.")
    else:
        parts.append("Les lignes atypiques sont citees en preuve : "
                     + ", ".join(f"[L{n + 1}]" for n in cites) + ".")
        parts.append("La structure inhabituelle de ces lignes signale une anomalie du bloc.")
    return " ".join(parts)


def verify_citations(text: str, sorted_nos: list[int]) -> dict:
    valid_set = {n + 1 for n in sorted_nos}  # n° fichier base 1
    cited = [int(m) for m in re.findall(r"\[L(\d+)\]", text)]
    valides = [c for c in cited if c in valid_set]
    invalides = [c for c in cited if c not in valid_set]
    return {
        "cites": cited,
        "total": len(cited),
        "valides": len(valides),
        "invalides": invalides,
        "taux_valides_pct": round(100 * len(valides) / len(cited), 1) if cited else 0.0,
    }


def main() -> None:
    if hasattr(__import__("sys").stdout, "reconfigure"):
        __import__("sys").stdout.reconfigure(encoding="utf-8")  # accents console
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", default=None)
    ap.add_argument("--no-llm", action="store_true", help="explication par regles")
    args = ap.parse_args()

    block_id = args.block or pick_block()
    sorted_nos, log_path = block_lines(block_id)
    lines = read_file_lines(log_path, sorted_nos)
    seq = pd.read_parquet(dm.SEQUENCES)
    row = seq[seq["block_id"] == block_id].iloc[0]
    labels = pd.read_csv(LABELS).rename(columns={"BlockId": "block_id"})
    lab = labels.loc[labels["block_id"] == block_id, "Label"]
    label = lab.iloc[0] if len(lab) else "?"
    pred = lstm_score(block_id, row["template_ids"])

    prompt = build_prompt(block_id, lines, sorted_nos)
    if args.no_llm:
        explication, llm = rule_explanation(lines, sorted_nos), "regles"
    else:
        try:
            explication, llm = ask_ollama(prompt), OLLAMA_MODEL
        except Exception as e:  # ollama absent -> repli regles, jamais de crash
            print(f"(ollama indisponible : {e} -> repli regles)")
            explication, llm = rule_explanation(lines, sorted_nos), "regles(repli)"

    check = verify_citations(explication, sorted_nos)
    rapport = {
        "block_id": block_id,
        "label": label,
        "lstm": pred,
        "llm": llm,
        "n_lignes": len(sorted_nos),
        "explication": explication,
        "verification_citations": check,
    }
    print(json.dumps(rapport, ensure_ascii=False, indent=1))

    row_log = {
        "date": date.today().isoformat(),
        "commit": "",
        "modele": "agent",
        "version": llm,
        "temperature": "0",
        "jeu_de_test": "HDFS_v1_sample300k",
        "metrique": "citations_valides_pct",
        "valeur": check["taux_valides_pct"],
        "remarque": f"block={block_id}; cites={check['total']}; invalides={check['invalides']}",
    }
    pd.DataFrame([row_log]).to_csv(RUNS_LOG, mode="a", header=False, index=False)


if __name__ == "__main__":
    main()
