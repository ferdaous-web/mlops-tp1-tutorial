# Avancement

## ✅ Fait

- Dépôt Git initialisé et documenté : `README.md`, `REGLES_DU_DEPOT.md`, `SPRINT.md`, `eval/protocole.md`, `data/README.md`, `.env.example`, `Dockerfile`, `docker-compose.yml`, `requirements.txt`.
- **Jalon 1 livré** : `docs/jalon1/note_de_cadrage.md` + `docs/jalon1/fiche_avancement.md`.
- Jeu choisi : HDFS v1 (Loghub), plan B BGL ; pipeline dessiné de bout en bout dans la note.
- Rôles figés (voir [[Equipe]]).
- PDF d'avancement généré : `docs/Avancement_Projet_PFA.pdf`.
- Vault Obsidian du PFA créé : `vault/` (ce dossier).

## ✅ Sprint 2 fait (25/11/2026)

- **Environnement** : venv Python 3.11.9 + Java 17 (host), `requirements.txt` figé (pyspark 3.5.6, drain3 0.9.11, sklearn 1.9.1…), `.env` créé, Dockerfile `python:3.11-slim-bookworm` + JDK 17, `.dockerignore` — **build Docker vérifié** (règle 4).
- **Données** : `src/download.py` → HDFS_v1.zip (Zenodo) + `HDFS.log` (1,5 Go) + `anomaly_label.csv` (575 061 blocs) + échantillon `HDFS_sample.log` (300 000 lignes). Sorties dans `data/raw/` (ignoré par git).
- **Pipeline Spark** : `src/events.py` — parsing (ts, level, composant, `block_id`), split chronologique par bloc 70/10/20, **Drain3 fit sur le train uniquement** (25 templates, anti-fuite), application figée en UDF → `events.parquet` + `sequences.parquet`. ~196 s sur le sample. UNK mesuré : 22,5 % (match exact ; plafond noté dans le code, montée en fuzzy si F1 bancale).
- **Baseline** : `src/baseline.py` — IsolationForest (seed 42) sur compteurs/bloc, seuil sur val (max F1), test : **P 0,2215 · R 0,4467 · F1 0,2962 · PR-AUC 0,0350** (4 669 blocs test, 244 anormaux). 4 lignes dans `eval/runs_log.csv`.
- **Orchestration** : `src/main.py` → `python src/main.py` = démo bout en bout (`Projet S9 : pipeline complet OK.`). README à jour.
- **Git** : branche `sprint2`, 3 commits (`13ba3fc` env, `686defb` pipeline, `f9f0dfe` baseline) → PR pour relecture Ferdaous.

## ⬜ À faire ensuite

- **Séance 3 (30 nov–5 déc)** : démo `python src/main.py`, fiche d'avancement à rendre avant le 29.
- **Sprint 3 / Jalon 2 (7–12 déc)** : LSTM/transformeur sur séquences, agent d'explication + vérificateur de citations, mesures A1 complètes (F1 profond ≥ baseline), A2 temps Spark 3 volumes.
- Rapport final (Hajar) + infrastructure/évaluation (Ferdaous).

## 🚫 Bloqué

- **Aucun blocage technique.**
- Vigilance : volume HDFS vs machine locale → échantillon pour dev, Colab/Kaggle pour les mesures complètes.
- Point mineur : nom de Ferdaous déjà dans README ; à propager dans `docs/jalon1/note_de_cadrage.md` §5.

## Non mesuré / mesures en cours

- Première mesure obtenue (sprint 2) : baseline IF F1 = 0,2962 sur échantillon 300k — voir `eval/runs_log.csv`.
- Modèle profond et agent d'explication : pas encore mesurés (sprint 3).
