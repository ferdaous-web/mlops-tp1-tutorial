"""A2 : temps de traitement Spark sur 3 volumes (1M, 5M, 11M lignes).

Usage : python src/a2.py
Tranche 1M/5M depuis HDFS.log, lance events.py sur chaque volume puis
journalise spark_seconds dans eval/runs_log.csv (modele=pipeline).
"""
import json
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
LOG = RAW / "HDFS.log"
RUNS_LOG = ROOT / "eval" / "runs_log.csv"
VOLUMES = [("1M", 1_000_000), ("5M", 5_000_000), ("full", None)]


def slice_log(n: int, dst: Path) -> None:
    if dst.exists() and dst.stat().st_size > 0:
        return
    with open(LOG, encoding="utf-8", errors="replace") as f, open(
        dst, "w", encoding="utf-8"
    ) as o:
        for i, line in enumerate(f):
            if i >= n:
                break
            o.write(line)


def main() -> None:
    jeu = "HDFS_v1_full"  # A2 = volumes reels du jeu complet

    for name, n in VOLUMES:
        if n:
            inp = RAW / f"HDFS_{name}.log"
            slice_log(n, inp)
        else:
            inp = LOG
        out = ROOT / "data" / f"processed_{name}"
        print(f"A2 {name} : {inp.name} -> {out.name}", flush=True)
        t0 = time.time()
        r = subprocess.run(
            [
                sys.executable,
                str(ROOT / "src" / "events.py"),
                "--input",
                str(inp),
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
        )
        wall = time.time() - t0
        if r.returncode != 0:
            print(f"A2 {name} ECHEC\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}", flush=True)
            continue
        stats = json.loads((out / "stats.json").read_text())
        spark_s = stats.get("spark_seconds", round(wall, 1))
        row = {
            "date": date.today().isoformat(),
            "commit": subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"],
                cwd=ROOT,
                capture_output=True,
                text=True,
            ).stdout.strip(),
            "modele": "pipeline",
            "version": "pyspark-3.5.6",
            "temperature": "",
            "jeu_de_test": jeu,
            "metrique": f"spark_seconds_{name}",
            "valeur": round(spark_s, 1),
            "remarque": (
                f"lignes={stats.get('lines_parsed')}; blocs={stats.get('blocks')}; "
                f"templates={stats.get('templates')}; wall={round(wall, 1)}s"
            ),
        }
        header = not RUNS_LOG.exists()
        pd.DataFrame([row]).to_csv(RUNS_LOG, mode="a", header=header, index=False)
        print(f"A2 {name} OK : spark={spark_s}s wall={wall:.0f}s", flush=True)
    print("A2 TERMINE", flush=True)


if __name__ == "__main__":
    main()
