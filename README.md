# I5-B05 · Anomalies dans les logs Loghub avec Spark : Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log

Projet encadré S9 · EMSI · 2026/2027 · Sujet 15
Encadrement : Pr. Lalla Amina Charaf

## Équipe et rôles

| Membre | Rôle(s) |
|---|---|
| Hajar Benlemlih | Chef de projet, responsable rapport |
| El moussati Ferdaous | Responsable évaluation, responsable infrastructure |

## Organisation du travail

- Tableau du sprint : voir [`SPRINT.md`](SPRINT.md) (GitHub Projects, un sprint par semaine).
- Règles du dépôt : voir [`REGLES_DU_DEPOT.md`](REGLES_DU_DEPOT.md).
- Tâches et blocages : onglet *Issues*, modèles « Tâche de sprint » et « Point de blocage ».

## Objectif

Traiter au moins 1 million de lignes de logs Loghub avec Spark, comparer une baseline Isolation Forest à un modèle séquentiel profond (LSTM/transformeur), et produire via un agent en lecture seule des explications d'anomalies qui citent les lignes de log. On mesure la détection (précision, rappel, F1, PR-AUC), le temps de traitement Spark et la qualité des explications.

## Architecture

`HDFS.log → Spark (lecture, parsing) → Drain → table events → séquences par block_id → {Isolation Forest, LSTM} → agent d'explication (lecture seule) → vérificateur de citations → évaluation`

Détails et périmètre : voir [`docs/jalon1/note_de_cadrage.md`](docs/jalon1/note_de_cadrage.md).

## Données

Loghub HDFS v1 (~11,2 M lignes, ~575 000 blocs, ~2,9 % anormaux), plan B BGL (4,7 M lignes). Origine, licence et usage : voir [`data/README.md`](data/README.md).

## Installation (une seule commande)

```bash
cp .env.example .env      # puis compléter .env, jamais commité
docker compose up --build
```

Sous Windows PowerShell : `Copy-Item .env.example .env`, puis `docker compose up --build`.

**Modèle choisi et versions exactes** : LLM `qwen2.5:1.5b` (Ollama, local) ; Python 3.11.9 ·
Java 17 · pyspark 3.5.6 · drain3 0.9.11 · scikit-learn 1.9.1 · torch 2.15.0+cpu
(détail figé dans [`requirements.txt`](requirements.txt)).

Modèle de langage utilisé : à définir dans `.env` (`LLM_PROVIDER=ollama`, `LLM_MODEL=`).

## Utilisation

```bash
python src/main.py               # échantillon 300k : téléchargement → Spark/Drain → baseline IF
python src/main.py --full        # jeu complet HDFS (11,2 M lignes)
python src/main.py --skip-download
python src/deep_model.py         # LSTM sur les séquences (F1 0,3517 > baseline 0,2962)
python src/agent.py              # agent d'explication + vérificateur de citations (Ollama)
python src/agent.py --no-llm     # même chose sans LLM (explication par règles)
python src/a2.py                 # A2 : temps Spark sur 3 volumes (1M/5M/11M)
python src/a3.py                 # A3 : grille de 30 explications (eval/a3_grille.md)
```

Sous Windows, avec le venv du dépôt : `.venv\Scripts\python.exe src\main.py`.
Java 17 requis (déjà présent sur la machine de dev ; installé dans le Dockerfile).
L'agent utilise Ollama (`docker compose up -d ollama` + modèle
`qwen2.5:1.5b`), sinon il bascule automatiquement en mode règles.

## Tester

```bash
python src/main.py
```

La commande doit afficher `Projet S9 : pipeline complet OK.` avec les métriques
`RESULTATS {...}` en fin d'exécution (les étapes sont idempotentes : un second
lançement réutilise données et parquets déjà produits).

## Reproduire l'évaluation

```bash
python src/main.py --skip-download   # ou --skip-download --full
```

Le protocole est décrit dans `eval/protocole.md`. Chaque exécution est notée dans `eval/runs_log.csv`.

## Résultats

| Système | Métrique | Valeur | Jeu de test |
|---|---|---|---|
| Baseline Isolation Forest | F1 | 0,2962 (PR-AUC 0,0350) | HDFS échantillon 300k, 4 669 blocs test (sprint 2) |
| Notre système (LSTM) | F1 | **0,3517** (PR-AUC 0,2318) — F1 ≥ baseline ✅ | HDFS échantillon 300k (sprint 3) |
| Notre système (LSTM, jeu complet) | F1 | **0,4306** (PR-AUC 0,9992, rappel 1,0) | HDFS v1 complet, 115 013 blocs test (sprint 3) |
| Agent d'explication | Citations valides | 100 % (LLM qwen2.5:1.5b) | blocs anormaux du test |
| Grille A3 (30 explications) | Citations valides | **100 %** (144 citations, 0 invalide) | `eval/a3_grille.md` |
| Grille A3 — notes (2 passes) | moyennes /2 | exact 1,367 · cit 1,467 · util 1,300 | `eval/a3_grille.md`, `eval/runs_log.csv` |
| Temps Spark (A2) | secondes | 1M = 708,6 · 5M = 3289,3 · 11M = 4401,6 | HDFS v1 complet |

## Page web de démonstration

[`docs/index.html`](docs/index.html) — page statique autonome (double-clic, aucune installation) :
pipeline illustré, graphiques de résultats, liste des 30 anomalies avec explications et citations.
Régénérer après changement de données : `python src/build_site.py`.

## Rapport

Rapport complet (LaTeX + PDF) : [`docs/rapport/rapport.pdf`](docs/rapport/rapport.pdf)
(source : `docs/rapport/rapport.tex`, figures : `python docs/rapport/figs.py`).

## Limites, sécurité et éthique

Le système ne bloque ni ne remédie : il alerte et explique, en lecture seule. Aucune donnée personnelle réelle ; données publiques (Loghub, usage recherche et académique). Toute explication doit citer des lignes existantes, vérifiées automatiquement.
