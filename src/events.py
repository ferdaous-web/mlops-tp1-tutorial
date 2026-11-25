"""Pipeline Spark : parsing HDFS + Drain (fit train uniquement) -> events + sequences.

Usage :
  python src/events.py --input data/raw/HDFS_sample.log --out data/processed

Sorties :
  data/processed/events.parquet      (block_id, line_no, ts, level, component, template_id, split)
  data/processed/sequences.parquet   (block_id, template_ids[], split)
  data/processed/drain_templates.json (templates appris sur le train, traçabilité)

Anti-fuite (protocole §4) : Drain3 n'est appris que sur les blocs du split train ;
l'application sur val/test est un match figé (dict), sans apprentissage.
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import (
    ArrayType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
    TimestampType,
)

LINE_RE = re.compile(r"^(\d{6}) (\d{6}) (\d+) (\S+) (\S+):\s?(.*)$")
BLOCK_RE = re.compile(r"blk_-?\d+")


def parse_line(line: str):
    """-> (ts, level, component, block_id, content) ou None."""
    m = LINE_RE.match(line)
    if not m:
        return None
    date_s, time_s, _pid, level, component, content = m.groups()
    try:
        ts = datetime.strptime("20" + date_s + time_s, "%Y%m%d%H%M%S")
    except ValueError:
        return None
    b = BLOCK_RE.search(content)
    if not b:
        return None
    return ts, level, component, b.group(0), content


def norm_token(tok: str) -> str:
    """Tout token contenant un chiffre devient un parametre <-> (aligne Drain)."""
    return "<*>" if any(c.isdigit() for c in tok) else tok


def norm_content(content: str) -> str:
    return " ".join(norm_token(t) for t in content.split())


def fit_drain(train_blocks: set, input_path: Path):
    """Apprend Drain3 sur les lignes des blocs train uniquement (streaming fichier)."""
    from drain3.template_miner import TemplateMiner
    from drain3.template_miner_config import TemplateMinerConfig

    config = TemplateMinerConfig()  # defauts : sim_th=0.4, depth=4
    miner = TemplateMiner(config=config)
    n_train_lines = 0
    with open(input_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            p = parse_line(line)
            if p is None or p[3] not in train_blocks:
                continue
            miner.add_log_message(p[4])
            n_train_lines += 1

    # Extraction [(cluster_id, tokens)] — drain3 expose id_to_cluster
    clusters = getattr(miner.drain, "id_to_cluster", None)
    if clusters is None:
        raise RuntimeError("drain3 : id_to_cluster absent, API inattendue")
    templates = sorted(
        (cid, " ".join(c.log_template_tokens)) for cid, c in clusters.items()
    )
    return miner, templates, n_train_lines


def build_matcher(templates) -> dict:
    """dict normalise(cle) -> template_id (match figé, O(1) par ligne).

    ponytail : match exact apres normalisation — fuite nulle, rapide, mais
    ~22 % de UNK mesuré sur l'echantillon (le fuzzy Drain sim_th=0.4 couperait
    mieux). A monter en flexibilite si le F1 baseline est bancale :
    deepcopy(miner) par partition + add_log_message (change_type='created' -> -1).
    """
    return {norm_content(tpl): cid for cid, tpl in templates}


def run(input_path: str, out_dir: str) -> dict:
    input_path = Path(input_path)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # les workers Python doivent pouvoir importer ce module (UDF)
    # et doivent pointer sur CE python (sinon PYTHON_VERSION_MISMATCH :
    # PYSPARK_PYTHON=python est preset sur la machine -> Python 3.13)
    src_dir = str(Path(__file__).resolve().parent)
    os.environ["PYTHONPATH"] = src_dir + os.pathsep + os.environ.get("PYTHONPATH", "")
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

    spark = (
        SparkSession.builder.master("local[2]")
        .appName("i5b05-events")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    t0 = time.time()

    # --- 1. Lecture + parsing (Spark) ---
    parsed = (
        spark.read.text(str(input_path))
        .rdd.map(lambda r: r.value)
        .zipWithIndex()
        .map(lambda ri: (ri[1], parse_line(ri[0])))
        .filter(lambda x: x[1] is not None)
        .map(
            lambda x: (
                x[0],
                x[1][0],
                x[1][1],
                x[1][2],
                x[1][3],
                x[1][4],
            )
        )
    )
    schema = StructType(
        [
            StructField("line_no", LongType()),
            StructField("ts", TimestampType()),
            StructField("level", StringType()),
            StructField("component", StringType()),
            StructField("block_id", StringType()),
            StructField("content", StringType()),
        ]
    )
    events = spark.createDataFrame(parsed, schema=schema)

    # --- 2. Split chronologique par bloc 70/10/20 ---
    blocks = events.groupBy("block_id").agg(F.min("ts").alias("first_ts"))
    n_blocks = blocks.count()
    win = Window.orderBy("first_ts", "block_id")
    blocks = (
        blocks.withColumn("rank", F.row_number().over(win))
        .withColumn("frac", F.col("rank") / F.lit(n_blocks))
        .withColumn(
            "split",
            F.when(F.col("frac") <= 0.7, "train")
            .when(F.col("frac") <= 0.8, "val")
            .otherwise("test"),
        )
        .drop("rank", "frac", "first_ts")
    )
    events = events.join(F.broadcast(blocks), on="block_id")
    n_lines = events.count()
    split_counts = {
        r["split"]: r["n"]
        for r in blocks.groupBy("split").count().withColumnRenamed("count", "n").collect()
    }

    # --- 3. Fit Drain3 (train uniquement, hors Spark) ---
    train_blocks = {
        r["block_id"] for r in blocks.filter(F.col("split") == "train").collect()
    }
    _, templates, n_train_lines = fit_drain(train_blocks, input_path)
    print(
        f"Drain fit : {len(templates)} templates sur {n_train_lines} lignes train "
        f"({len(train_blocks)} blocs)"
    )
    (out / "drain_templates.json").write_text(
        json.dumps(templates, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    # --- 4. Application figée (match O(1)) ---
    matcher = build_matcher(templates)
    bc = spark.sparkContext.broadcast(matcher)

    @F.udf(IntegerType())
    def template_id(content: str) -> int:
        return bc.value.get(norm_content(content), -1)

    events = events.withColumn("template_id", template_id("content")).drop(
        "content"
    )

    # --- 5. Ecritures ---
    unk = events.filter(F.col("template_id") == -1).count()
    events.write.mode("overwrite").parquet(str(out / "events.parquet"))
    sequences = (
        events.groupby("block_id", "split")
        .agg(
            F.sort_array(
                F.collect_list(F.struct("line_no", "template_id"))
            ).alias("pairs")
        )
        .select(
            "block_id",
            "split",
            F.transform("pairs", lambda p: p["template_id"]).alias("template_ids"),
        )
    )
    sequences.write.mode("overwrite").parquet(str(out / "sequences.parquet"))
    t1 = time.time()

    stats = {
        "input": str(input_path),
        "lines_parsed": n_lines,
        "blocks": n_blocks,
        "split_blocks": split_counts,
        "templates": len(templates),
        "unk_rate": round(unk / n_lines, 4) if n_lines else None,
        "spark_seconds": round(t1 - t0, 1),
    }
    print("STATS " + json.dumps(stats))
    (out / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    spark.stop()
    return stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/raw/HDFS_sample.log")
    ap.add_argument("--out", default="data/processed")
    args = ap.parse_args()
    run(args.input, args.out)


if __name__ == "__main__":
    main()
