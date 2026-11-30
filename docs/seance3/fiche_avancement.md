# Fiche d'avancement — Séance 3 (Sprints 2 + 3)

Équipe : I5-B05 · Sujet 15 — Anomalies dans les logs Loghub avec Spark : Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log
Séance n° 3 · Date : 30 novembre – 5 décembre 2026

> Réponses aux champs 5 à 11, prêtes à coller dans la fiche (les champs 1 à 4 sont l'en-tête équipe / sujet / séance / date).

## 5. Fait cette semaine

- **Environnement opérationnel** : venv Python 3.11.9 + Java 17, `requirements.txt` figé (pyspark 3.5.6, drain3 0.9.11, scikit-learn 1.9.1, torch 2.15.0+cpu), image Docker `python:3.11-slim-bookworm` + JDK 17 **buildée et vérifiée**.
- **Données HDFS v1 téléchargées** (`src/download.py`) : `HDFS.log` 1 505 Mo / 11,2 M lignes, `anomaly_label.csv` 575 061 blocs, échantillon de dev 300 000 lignes.
- **Pipeline Spark de bout en bout** (`src/events.py`) : parsing, split chronologique par bloc **70/10/20 sans fuite**, **Drain3 ajusté sur le train uniquement** (anti-fuite), sorties `events.parquet` + `sequences.parquet`.
- **Baseline Isolation Forest** (`src/baseline.py`) : **F1 = 0,2962** (PR-AUC 0,0350) sur 4 669 blocs de test.
- **Modèle profond LSTM** (`src/deep_model.py`) : Embedding + LSTM sur les séquences, même protocole. **F1 = 0,3517 · PR-AUC 0,2318 → F1 ≥ baseline ✅** (critère A1 atteint). Modèle figé dans `lstm.pt`.
- **Agent d'explication + vérificateur de citations** (`src/agent.py`) : liste les lignes du bloc `[L<n>]`, explication en français via Ollama (`qwen2.5:1.5b`), le vérificateur impose que chaque citation designe une ligne réellement présente → **100 % de citations valides** mesuré. Repli automatique en mode règles sans LLM.
- **A2 — temps Spark sur 3 volumes** (`src/a2.py`) : **1M lignes = 708,6 s · 5M = 3289,3 s · 11,2M = 4401,6 s**.
- **A3 — annotation des 30 explications** (`eval/a3_grille.md`) : 2 passes de notes (0–2 sur exactitude / citations / utilité), moyennes combinées **1,367 · 1,467 · 1,300** ; citations valides **100 %** (144 citations, 0 invalide).
- **Traçabilité** : chaque mesure journalisée dans `eval/runs_log.csv` (baseline, LSTM, A2, agent, A3).
- **Rapport final** rédigé en LaTeX, compilé en PDF 7 pages avec les résultats A1/A2/A3 (`docs/rapport/rapport.pdf`).
- **Git** : tout poussé sur `main` — dernier commit `e02f4cf` (https://github.com/emsi-projets-s9-2026/I5-B05/commits/main).

## 6. Non fait, et pourquoi

- **Relecture humaine des notes A3** : les 60 notes ont été relevées en 2 passes ; un second annotateur indépendant reste à faire en séance (le seuil interne de 1,5/2 n'est atteint sur aucun critère — voir rapport §A3, discussion de la limite « modèle 1,5B »).
- **Multi-graines / matching fuzzy de Drain** : identifiés dans le rapport, hors périmètre de cette séance.

## 7. Point de blocage

- Aucun blocage technique.
- Vigilance : machine de dev à 8 Go de RAM — les gros volumes passent en tâche de fond, mesures lentes mais acquises ; Colab/Kaggle disponible pour des re-exécutions plus rapides.

## 8. Dernière mesure obtenue

**LSTM, jeu complet HDFS v1 (11,2 M lignes, 115 013 blocs de test dont 1 680 anormaux)** :
- **F1 = 0,4306** · Precision 0,2744 · **Rappel 1,0** · **PR-AUC 0,9992** (val AUC = 1,0000, seed 42) — **supérieur à la baseline (0,2962)** ✅
- Échantillon 300k (même protocole) : F1 = 0,3517.
- Agent : citations valides = **100 %** (LLM réel qwen2.5:1.5b).
- A2 : 708,6 s / 3289,3 s / 4401,6 s sur 1M / 5M / 11,2M lignes.
- A3 : exactitude **1,367** · citations **1,467** · utilité **1,300** (2 passes, 30 explications).
- Détail complet dans `eval/runs_log.csv`.

## 9. Lien vers le code (commit)

Tout est poussé sur `main` : https://github.com/emsi-projets-s9-2026/I5-B05/commits/main
(commits `687c309` rapport + grille A3, `806ab2e` gitignore LaTeX, `083cbe2`/`e02f4cf` guide d'explication.)

## 10. Tâches fixées pour la semaine suivante

- **Démonstration en séance** : `python src/main.py` (pipeline), `runs_log` (LSTM F1 0,4306), `src/agent.py` (explication + citations vérifiées).
- Relecture humaine des 30 notes A3 (second annotateur indépendant), puis re-compilation du rapport si les notes changent.
- Suite du Jalon 2 : multi-graines, matching fuzzy de Drain.

## 11. Remarques / validation

- Protocole respecté (`eval/protocole.md`) : split chronologique sans fuite, Drain ajusté sur le train seul, seuil sur la validation, graines fixées, traçabilité N5.
- Données publiques (Loghub/Zenodo), aucune donnée personnelle, coût nul.
- Prochaine étape : revue de sprint en séance, puis Jalon 2 (séance 4).
