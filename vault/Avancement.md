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

## ✅ Sprint 3 fait (25/11/2026)

- **Modèle profond (LSTM)** : `src/deep_model.py` — Embedding + LSTM packé sur `sequences.parquet`, seuil sur val, seed 42. **F1 test = 0,3517 · PR-AUC 0,2318** → **bat la baseline (0,2962)** ✅ critère A1 atteint. Modèle figé dans `data/processed/lstm.pt`.
- **A2 (temps Spark, 3 volumes)** : `src/a2.py` → **1M = 708,6 s · 5M = 3289,3 s · 11,2M = 4401,6 s** (journalisé dans `eval/runs_log.csv`).
- **Agent d'explication** : `src/agent.py` — liste les lignes du bloc `[L<n>]`, demande une explication en français à Ollama (`qwen2.5:1.5b` en conteneur), **vérificateur de citations** (chaque `[L<n>]` doit exister dans le bloc) → **100 % de citations valides** mesuré. Repli automatique en mode règles sans LLM.
- Fixes : `PYSPARK_PYTHON` forcé au venv (sinon mismatch Python 3.13 système), workers Spark importent `src/`.
- tout en local (branche `sprint3`), aucun push.

## ⬜ À faire ensuite

- **Séance 3 (30 nov–5 déc)** : démo `python src/main.py` + `src/deep_model.py` + `src/agent.py`, fiche d'avancement prête (`docs/seance3/fiche_avancement.md`).
- **Optionnel Jalon 2** : entraîner le LSTM sur le jeu complet (`data/processed_full` déjà produit par A2) pour des mesures A1 complètes.
- Rapport final (Hajar) + infrastructure/évaluation (Ferdaous).

## 🚫 Bloqué

- **Aucun blocage technique.**
- Vigilance : volume HDFS vs machine locale → échantillon pour dev, Colab/Kaggle pour les mesures complètes.
- Point mineur : nom de Ferdaous déjà dans README ; à propager dans `docs/jalon1/note_de_cadrage.md` §5.

## Mesures

- Baseline IF : F1 = 0,2962 (échantillon 300k) — `eval/runs_log.csv`.
- **LSTM sample : F1 = 0,3517 ≥ baseline ✅** (échantillon 300k).
- **LSTM jeu complet : F1 = 0,4306 · PR-AUC 0,9992 · rappel 1,0 (115 013 blocs test) ✅** — modèle dans `data/processed_full/lstm.pt`.
- Agent : citations valides = **100 %** (LLM réel).
- A2 : 708,6 s / 3289,3 s / 4401,6 s sur 1M / 5M / 11,2M lignes.
- **Rapport LaTeX → PDF** : `docs/rapport/rapport.pdf` (7 pages, figures A1/A2).
- **Grille A3** : 30 explications annotées (2 passes) dans `eval/a3_grille.md` — citations **100 %** (144 cites, 0 invalide, tout Qwen) ; moyennes combinées exact 1,367 / cit 1,467 / util 1,300 (sous la cible 1,5, limite modèle 1,5B) ; relecture humaine en séance.
