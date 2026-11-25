# Fiche d'avancement — Séance 3 (Sprint 2)

Équipe : I5-B05 · Sujet 15 — Anomalies dans les logs Loghub avec Spark : Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log
Séance n° 3 · Date : 30 novembre – 5 décembre 2026

> Réponses aux champs 5 à 11, prêtes à coller dans la fiche (les champs 1 à 4 sont l'en-tête équipe / sujet / séance / date).

## 5. Fait cette semaine

- **Environnement opérationnel** : venv Python 3.11.9 + Java 17, `requirements.txt` figé (pyspark 3.5.6, drain3 0.9.11, scikit-learn 1.9.1…), `.env` créé, image Docker `python:3.11-slim-bookworm` + JDK 17 **buildée et vérifiée** (règle de reproductibilité du dépôt).
- **Données HDFS v1 téléchargées** (`src/download.py`, reprise `-C -`) : `HDFS.log` 1 505 Mo / 11,2 M lignes, `anomaly_label.csv` 575 061 blocs, échantillon de dev `HDFS_sample.log` 300 000 lignes.
- **Pipeline Spark de bout en bout** (`src/events.py`) : parsing (timestamp, niveau, composant, `block_id`), split chronologique par bloc **70/10/20 sans fuite**, **Drain3 ajusté sur le train uniquement** (25 templates, application figée en UDF), sorties `events.parquet` + `sequences.parquet`. ~196 s sur l'échantillon.
- **Baseline Isolation Forest** (`src/baseline.py`) : compteurs de templates par bloc, seuil choisi sur la validation (F1 max), métriques sur le test.
- **Orchestration** : `python src/main.py` = démo bout en bout (téléchargement → Spark → Drain → baseline), idempotente.
- **Traçabilité** : 4 lignes dans `eval/runs_log.csv` ; branche `sprint2` avec 4 commits, relue par Ferdaous (PR).

## 6. Non fait, et pourquoi

- **Modèle séquentiel profond (LSTM)** : pas encore implémenté — prévu en Sprint 3 (7–12 déc), la baseline devait être figée d'abord pour servir de référence.
- **Agent d'explication + vérificateur de citations** : dépend du modèle profond (il explique ses prédictions) ; Sprint 3.
- **Mesures A2** (temps Spark sur 3 volumes) : le pipeline n'a été chronométré que sur 300k lignes ; les autres volumes sont à lancer en Sprint 3.
- **Mesures A1 complètes** : seules les métriques de la baseline sont disponibles pour l'instant.

## 7. Point de blocage

- Aucun blocage technique.
- Points de vigilance documentés : taux UNK de 22,5 % sur le matching exact de Drain (plafond noté dans `src/events.py`, montée en fuzzy possible si le F1 du LSTM est bancale) ; volume complet HDFS (11,2 M lignes) trop long en local (~2 h) → mesures complètes sur Colab/Kaggle.

## 8. Dernière mesure obtenue

**Baseline Isolation Forest, échantillon HDFS 300k** (jeu `HDFS_v1_sample300k`, 4 669 blocs de test dont 244 anormaux, seed 42) :
- Precision 0,2215 · Recall 0,4467 · **F1 0,2962** · PR-AUC 0,0350 (seuil = F1 max sur la validation).
- Détail dans `eval/runs_log.csv` (4 lignes, commit `f9f0dfe`).

## 9. Lien vers le code (commit)

Dernier commit du sprint : `4bc9728` — https://github.com/emsi-projets-s9-2026/I5-B05/commit/4bc9728
Branche : `sprint2` (4 commits : `13ba3fc` environnement, `686defb` pipeline, `f9f0dfe` baseline, `4bc9728` correctifs + docs).

## 10. Tâches fixées pour la semaine suivante

- **Démonstration en séance** : `python src/main.py` de bout en bout + `eval/runs_log.csv`.
- **Sprint 3 (Jalon 2)** : LSTM sur `sequences.parquet` (F1 ≥ 0,2962, même protocole), mesures A1 complètes et A2 sur 3 volumes, agent d'explication citant les lignes de log + vérificateur de citations.

## 11. Remarques / validation

- Sprint 2 conforme au protocole (`eval/protocole.md`) : split chronologique sans fuite, Drain ajusté sur le train seul, seuil sur la validation, graines fixées, chaque mesure journalisée.
- Données publiques (Loghub/Zenodo), aucune donnée personnelle, coût nul.
- Prochaine étape : Sprint 3, Jalon 2 (séance 4).
