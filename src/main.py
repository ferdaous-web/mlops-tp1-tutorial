"""Point d'entree du systeme : telechargement -> pipeline Spark -> baseline.

Usage :
  python src/main.py               # echantillon 300k (dev / demo seance 3)
  python src/main.py --full        # jeu complet HDFS (11,2 M lignes)
  python src/main.py --skip-download
"""
import argparse

import baseline
import download
import events


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="jeu complet au lieu du sample 300k")
    ap.add_argument("--skip-download", action="store_true")
    args = ap.parse_args()

    if not args.skip_download:
        download.main()
    input_path = "data/raw/HDFS.log" if args.full else "data/raw/HDFS_sample.log"
    events.run(input_path, "data/processed")
    baseline.run()
    print("Projet S9 : pipeline complet OK.")


if __name__ == "__main__":
    main()
