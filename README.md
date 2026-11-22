# I5-B05 · Anomalies dans les logs Loghub avec Spark : Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log

Projet encadré S9 · EMSI · 2026/2027 · Sujet 15
Encadrement : Pr. Lalla Amina Charaf

## Équipe et rôles

| Membre | Rôle(s) |
|---|---|
| Hajar Benlemlih | Chef de projet, responsable rapport |
| Coéquipière (nom à confirmer) | Responsable évaluation, responsable infrastructure |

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

Modèle de langage utilisé : à définir dans `.env` (`LLM_PROVIDER=ollama`, `LLM_MODEL=`).

## Utilisation

```bash
python src/main.py
```

## Tester

Aucun test automatisé à ce stade (Jalon 1). Vérification de l'environnement :

```bash
python src/main.py
```

La commande doit afficher `Projet S9 : environnement prêt.`

## Reproduire l'évaluation

```bash
# à compléter au Jalon 2 (pipeline Spark + baseline)
```

Le protocole est décrit dans `eval/protocole.md`. Chaque exécution est notée dans `eval/runs_log.csv`.

## Résultats

| Système | Métrique | Valeur | Jeu de test |
|---|---|---|---|
| Baseline | F1 | non mesuré (Jalon 1) | Loghub HDFS v1 |
| Notre système | F1 | non mesuré (Jalon 1) | Loghub HDFS v1 |

## Limites, sécurité et éthique

Le système ne bloque ni ne remédie : il alerte et explique, en lecture seule. Aucune donnée personnelle réelle ; données publiques (Loghub, usage recherche et académique). Toute explication doit citer des lignes existantes, vérifiées automatiquement.
