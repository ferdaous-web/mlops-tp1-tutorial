"""A3 : 30 explications de blocs anormaux pour la grille d'annotation humaine.

Usage : python src/a3.py [--n 30] [--no-llm]

Produit eval/a3_grille.md (a remplir par 2 annotateurs, notes 0-2) et
eval/a3_explanations.json ; journalise le taux de citations dans runs_log.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

import agent as ag
import deep_model as dm

ROOT = Path(__file__).resolve().parent.parent
OUT_MD = ROOT / "eval" / "a3_grille.md"
OUT_JSON = ROOT / "eval" / "a3_explanations.json"


def pick_blocks(n: int) -> list[str]:
    """n blocs anormaux du test, deterministes, escales regulierement."""
    seq = pd.read_parquet(dm.SEQUENCES, columns=["block_id", "split", "template_ids"])
    labels = pd.read_csv(ag.LABELS).rename(columns={"BlockId": "block_id"})
    anom = set(labels.loc[labels["Label"] == "Anomaly", "block_id"])
    cand = seq[(seq["split"] == "test") & (seq["block_id"].isin(anom))]
    cand = cand.sort_values("block_id").reset_index(drop=True)
    if len(cand) <= n:
        return cand["block_id"].tolist()
    idx = [round(i * (len(cand) - 1) / (n - 1)) for i in range(n)]
    return [str(cand.iloc[i]["block_id"]) for i in idx]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--no-llm", action="store_true")
    ap.add_argument(
        "--retry",
        action="store_true",
        help="re-pose les explications sans citation ou en repli regles",
    )
    args = ap.parse_args()

    if args.retry:
        expls = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        todo = [
            e
            for e in expls
            if e["verification_citations"]["total"] == 0 or "regles" in e["llm"]
        ]
        print(f"retry sur {len(todo)} explications")
        for e in todo:
            bid = e["block_id"]
            sorted_nos, log_path = ag.block_lines(bid)
            lines = ag.read_file_lines(log_path, sorted_nos)
            prompt = (
                ag.build_prompt(bid, lines, sorted_nos)
                + "\nIMPORTANT : ta réponse DOIT contenir au moins une citation [L<n>]."
            )
            try:
                text, llm = ag.ask_ollama(prompt), ag.OLLAMA_MODEL
            except Exception as ex:
                print(f"  {bid}: ollama KO ({ex}) -> garde l'ancien")
                continue
            check = ag.verify_citations(text, sorted_nos)
            if check["total"] == 0:
                print(f"  {bid}: toujours aucune citation, on garde l'ancien")
                continue
            e["explication"], e["llm"] = text, llm
            e["verification_citations"] = check
            print(f"  {bid}: cites={check['total']} valides={check['taux_valides_pct']}%")
        blocks = None
    else:
        blocks = pick_blocks(args.n)
        expls = None

    if blocks is not None:
        seq = pd.read_parquet(dm.SEQUENCES)
        labels = pd.read_csv(ag.LABELS).rename(columns={"BlockId": "block_id"})
        expls = []
        for i, bid in enumerate(blocks, 1):
            sorted_nos, log_path = ag.block_lines(bid)
            lines = ag.read_file_lines(log_path, sorted_nos)
            prompt = ag.build_prompt(bid, lines, sorted_nos)
            if args.no_llm:
                text, llm = ag.rule_explanation(lines, sorted_nos), "regles"
            else:
                try:
                    text, llm = ag.ask_ollama(prompt), ag.OLLAMA_MODEL
                except Exception as e:
                    print(f"[{i}/{args.n}] ollama KO ({e}) -> regles")
                    text, llm = ag.rule_explanation(lines, sorted_nos), "regles(repli)"
            check = ag.verify_citations(text, sorted_nos)
            row = seq[seq["block_id"] == bid].iloc[0]
            lab = labels.loc[labels["block_id"] == bid, "Label"]
            expls.append(
                {
                    "n": i,
                    "block_id": bid,
                    "label": lab.iloc[0] if len(lab) else "?",
                    "lstm": ag.lstm_score(bid, row["template_ids"]),
                    "llm": llm,
                    "n_lignes": len(sorted_nos),
                    "explication": text,
                    "verification_citations": check,
                }
            )
            print(f"[{i}/{args.n}] cites={check['total']} valides={check['taux_valides_pct']}%")

    OUT_JSON.write_text(json.dumps(expls, ensure_ascii=False, indent=1), encoding="utf-8")

    # Grille markdown : 2 annotateurs, 3 criteres notes 0-2
    L = [
        "# Grille A3 — annotation de 30 explications",
        "",
        "Pour chaque explication, 2 annotateurs notent **0, 1 ou 2** :",
        "- **Exactitude** : l'explication est-elle fidèle aux lignes du bloc ?",
        "- **Citations** : les preuves [L<n>] citées existent-elles et prouvent-elles l'anomalie ?",
        "- **Utilité** : l'explication aide-t-elle un opérateur à comprendre/corriger ?",
        "",
        "Légende : 0 = non, 1 = partiel, 2 = oui. Total max par explication = 6.",
        "",
        "| # | Bloc | LSTM score | Explication (LLM) | Exact. A1 | Cit. A1 | Utile A1 | Exact. A2 | Cit. A2 | Utile A2 |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for e in expls:
        score = e["lstm"]["score"] if e["lstm"] else "?"
        exp = e["explication"].replace("|", "/").replace("\n", " ")
        if len(exp) > 220:
            exp = exp[:220] + "…"
        L.append(
            f"| {e['n']} | `{e['block_id'][:20]}…` | {score} | {exp} | | | | | | |"
        )
    L += ["", "## Détail complet (citations vérifiées)", ""]
    for e in expls:
        v = e["verification_citations"]
        L += [
            f"### {e['n']}. `{e['block_id']}` — score LSTM {e['lstm']['score'] if e['lstm'] else '?'}",
            "",
            f"- lignes du bloc : {e['n_lignes']} · citations : {v['total']} "
            f"(valides {v['taux_valides_pct']} %, invalides {v['invalides']})",
            f"- {e['explication']}",
            "",
        ]
    OUT_MD.write_text("\n".join(L), encoding="utf-8")

    taux = [e["verification_citations"]["taux_valides_pct"] for e in expls]
    n_cites = sum(e["verification_citations"]["total"] for e in expls)
    invalides = sum(len(e["verification_citations"]["invalides"]) for e in expls)
    mean_taux = round(sum(taux) / len(taux), 1)
    print(f"MOYENNE citations valides = {mean_taux}% (n={args.n}, {n_cites} cites, {invalides} invalides)")
    print(f"ecrit : {OUT_MD.relative_to(ROOT)} et {OUT_JSON.relative_to(ROOT)}")

    # pas de doublon : on remplace d'eventuelles lignes a3 precedentes
    existing = ag.RUNS_LOG.read_text(encoding="utf-8").splitlines(keepends=True)
    kept = [l for l in existing if ",a3," not in l]
    if len(kept) != len(existing):
        ag.RUNS_LOG.write_text("".join(kept), encoding="utf-8")

    pd.DataFrame(
        [
            {
                "date": date.today().isoformat(),
                "commit": "",
                "modele": "a3",
                "version": expls[0]["llm"],
                "temperature": "0",
                "jeu_de_test": "HDFS_v1_sample300k",
                "metrique": "citations_valides_pct",
                "valeur": mean_taux,
                "remarque": f"n={args.n}; cites={n_cites}; invalides={invalides}",
            }
        ]
    ).to_csv(ag.RUNS_LOG, mode="a", header=False, index=False)


if __name__ == "__main__":
    main()
