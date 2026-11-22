# Fiche d'avancement — Séance 2 (Jalon 1)

Équipe : I5-B05 · Sujet 15 — Anomalies dans les logs Loghub avec Spark : Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log
Séance n° 2 · Date : 16–21 novembre 2026

> Réponses aux champs 5 à 11, prêtes à coller dans la fiche (les champs 1 à 4 sont l'en-tête équipe / sujet / séance / date).

## 5. Fait cette semaine

- Cadrage du sujet validé : objectif, périmètre inclus et exclus, architecture et rôles définis.
- Jeu choisi : Loghub HDFS v1 (~11,2 M lignes, ~575 000 blocs, ~2,9 % anormaux), plan B BGL (4,7 M lignes).
- Pipeline dessiné : HDFS.log → Spark → Drain → table events → séquences par block_id → Isolation Forest + LSTM → agent d'explication en lecture seule → vérificateur de citations → évaluation.
- Protocole d'évaluation fixé : découpage chronologique 70/10/20 par bloc sans fuite, baseline Isolation Forest, métriques A1, performance A2 sur 3 volumes, grille A3 (30 explications, 2 annotateurs, 0–2), démonstration A4, traçabilité N5.
- Pile technique et reproductibilité : PySpark local, Drain3, scikit-learn, PyTorch (Colab/Kaggle), docker compose, versions figées, graines fixées.
- Dépôt documenté (README, règles, sprint, protocole, données) ; note de cadrage et fiche rédigées dans `docs/jalon1/`.

## 6. Non fait, et pourquoi

- Pipeline Spark non implémenté : le Jalon 1 est un livrable de cadrage ; le code est prévu aux séances 3 et 4 (Jalon 2).
- Téléchargement et traitement du jeu HDFS non lancés : dépendent de l'implémentation du pipeline.
- Aucune mesure de détection ni de performance : rien d'exécutable à ce stade, `src/main.py` est un squelette.
- Agent d'explication non démarré : prévu après la baseline.

## 7. Point de blocage

- Aucun blocage technique à ce jour.
- Point de vigilance : volume HDFS (11,2 M lignes) face à la machine locale ; développement sur un échantillon de 100k–500k lignes, mesures sur le volume complet via Colab/Kaggle.
- Nom de la coéquipière à compléter dans les documents (non bloquant).

## 8. Dernière mesure obtenue

Non mesuré cette semaine. Raison : le Jalon 1 est documentaire et le pipeline n'est pas encore codé ; le dépôt ne contient aucun jeu de test exécutable (`src/main.py` est un squelette). Première mesure prévue au Jalon 2 : baseline Isolation Forest sur l'échantillon HDFS.

## 9. Lien vers le code (commit)

Commit de référence du code : `fb722f4` (Initial commit, modèle commun) — https://github.com/emsi-projets-s9-2026/I5-B05/commit/fb722f4f5c176f0149db9d59746c76c70affc587
Les livrables du Jalon 1 (`docs/jalon1/`) sont inclus dans le commit courant.

## 10. Tâches fixées pour la semaine suivante

- Mettre en place l'environnement (`docker compose`, `requirements.txt` figé, `.env`).
- Télécharger HDFS v1 (script dédié) et préparer un échantillon de 100k–500k lignes.
- Implémenter le parsing Spark + Drain3, la table events et les séquences par `block_id`.
- Produire un squelette de bout en bout (lecture → séquences) pour la démonstration de la séance 3.
- Préparer la baseline Isolation Forest sur les compteurs par bloc.
- Ajouter une ligne dans `eval/runs_log.csv` dès la première mesure.

## 11. Remarques / validation du Jalon 1

- Jalon 1 conforme au cahier des charges 15 : jeu choisi et pipeline dessiné.
- Données publiques (Loghub, licence recherche/académique), aucune donnée personnelle, coût nul.
- Prochaine étape : Jalon 2 (séance 4), MVP avec pipeline Spark et baseline fonctionnels.
