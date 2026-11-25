"""Telechargement Loghub HDFS_v1 (Zenodo) + extraction + echantillon dev.

Usage : python src/download.py
Sorties dans data/raw/ (jamais commite) :
  HDFS_v1.zip, HDFS.log, anomaly_label.csv, HDFS_sample.log (300 000 lignes).
"""
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

URL = "https://zenodo.org/records/8196385/files/HDFS_v1.zip?download=1"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
ZIP = RAW / "HDFS_v1.zip"
LOG = RAW / "HDFS.log"
LABELS = RAW / "anomaly_label.csv"
SAMPLE = RAW / "HDFS_sample.log"
SAMPLE_LINES = 300_000


def ensure_zip() -> None:
    if ZIP.exists() and zipfile.is_zipfile(ZIP):
        print(f"[1/3] archive deja la : {ZIP}")
        return
    RAW.mkdir(parents=True, exist_ok=True)
    print(f"[1/3] telechargement {URL}")
    # curl -C - reprend un telechargement interrompu
    subprocess.run(
        ["curl", "-L", "-C", "-", "--retry", "3", "-o", str(ZIP), URL],
        check=True,
    )


def extract() -> None:
    if LOG.exists() and LABELS.exists():
        print("[2/3] deja extrait")
        return
    try:
        with zipfile.ZipFile(ZIP) as z:
            for name in z.namelist():
                base = Path(name).name
                if base in ("HDFS.log", "anomaly_label.csv"):
                    print(f"[2/3] extraction {base}")
                    with z.open(name) as src, open(RAW / base, "wb") as dst:
                        shutil.copyfileobj(src, dst)
    except zipfile.BadZipFile:
        print("[2/3] archive corrompue -> suppression et retelechargement", file=sys.stderr)
        ZIP.unlink(missing_ok=True)
        ensure_zip()
        with zipfile.ZipFile(ZIP) as z:
            for name in z.namelist():
                base = Path(name).name
                if base in ("HDFS.log", "anomaly_label.csv"):
                    with z.open(name) as src, open(RAW / base, "wb") as dst:
                        shutil.copyfileobj(src, dst)
    if not (LOG.exists() and LABELS.exists()):
        raise SystemExit("HDFS.log ou anomaly_label.csv absent du zip")


def make_sample() -> None:
    if SAMPLE.exists():
        n = sum(1 for _ in open(SAMPLE, encoding="utf-8", errors="replace"))
        print(f"[3/3] echantillon deja la : {SAMPLE} ({n} lignes)")
        return
    print(f"[3/3] echantillon {SAMPLE_LINES} premieres lignes -> {SAMPLE.name}")
    with open(LOG, encoding="utf-8", errors="replace") as src, open(
        SAMPLE, "w", encoding="utf-8"
    ) as dst:
        for i, line in enumerate(src):
            if i >= SAMPLE_LINES:
                break
            dst.write(line)


def main() -> None:
    ensure_zip()
    extract()
    make_sample()
    print("OK.")


if __name__ == "__main__":
    main()
