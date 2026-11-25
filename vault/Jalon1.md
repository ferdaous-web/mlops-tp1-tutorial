# Jalon 1 — séance 2 (16–21 nov. 2026)

Livrables : `docs/jalon1/note_de_cadrage.md` + `docs/jalon1/fiche_avancement.md` (voir aussi [[Avancement]]).

## Résumé de la note de cadrage

**Objectif :** 3 briques — pipeline Spark ≥ 1 M lignes ; 2 détecteurs (baseline Isolation Forest sur compteurs d'événements par bloc, vs LSTM/transformeur sur séquences) ; agent d'explication lecture seule qui cite les lignes de log, avec vérificateur automatique de citations. Le système alerte et explique, il ne bloque ni ne remédie.

**Périmètre inclus :** Loghub HDFS v1 (~11,2 M lignes, ~575 000 blocs `block_id`, ~2,9 % anormaux), pipeline Spark (lecture, Drain3, table `events`, séquences par bloc), les 2 détecteurs, agent lecture seule (Spark SQL) + vérificateur, protocole d'évaluation, `docker compose`, dépôt documenté.
**Exclus :** blocage/remédiation, cluster de production, logs réels de l'école, données personnelles.
**Plan B :** BGL (4,7 M lignes). Dev sur échantillon 100k–500k lignes, mesures sur volume complet.

**Architecture :**
`HDFS.log → Spark (lecture, parsing) → Drain → table events → séquences par block_id → {Isolation Forest, LSTM} → agent d'explication (lecture seule) → vérificateur de citations → évaluation`

**Protocole :**
- Split **chronologique par bloc** (heure du premier événement) 70/10/20, sans fuite ; Drain et vocabulaire appris sur l'entraînement ; seuils réglés sur la validation.
- A1 détection : précision, rappel, F1, PR-AUC (déséquilibre 2,9 %), plusieurs graines.
- A2 performance Spark : ≥ 3 volumes (1 M / 5 M / 11 M lignes).
- A3 explications : ≥ 30 anomalies, 2 annotateurs, grille 0–2 sur exactitude / citation / utilité ; taux de citations valides en complément.
- A4 démo : anomalie détectée + expliquée avec lignes citées (+ vidéo de secours).
- N5 traçabilité : chaque exécution dans `eval/runs_log.csv` (date, commit, modèle, params, métriques).
- Seuil : F1 max sur validation, appliqué une seule fois au test.

**Pile :** PySpark local, Drain3, scikit-learn, PyTorch (Colab/Kaggle si GPU), docker compose, Git. Coût nul. Versions figées, graines fixées.

**Planning :** séance 2 = Jalon 1 ✅ → sprint 2 = env + données + parsing → séance 3 = squelette bout en bout → séance 4 (7–12 déc.) = Jalon 2 (MVP).

**Risques :** machine faible (→ échantillon/Colab), hallucination de l'agent (→ citations + vérificateur), HDFS (→ BGL), fuite train/test (→ split chronologique), retard (→ squelette prioritaire).

## Champs 5-11 du formulaire (prêts à coller)

| Champ | Réponse |
|---|---|
| **5. Fait cette semaine** | Cadrage validé (objectif, périmètre, architecture, rôles) ; jeu choisi HDFS v1 + plan B BGL ; pipeline dessiné ; protocole 70/10/20 + A1-A4/N5 fixé ; pile technique figée ; dépôt documenté ; note de cadrage et fiche rédigées dans `docs/jalon1/`. |
| **6. Non fait, pourquoi** | Pipeline Spark non implémenté (Jalon 1 = cadrage ; code aux séances 3-4) ; téléchargement HDFS non lancé ; aucune mesure (rien d'exécutable, `src/main.py` squelette) ; agent d'explication non démarré (après la baseline). |
| **7. Point de blocage** | Aucun blocage technique. Vigilance volume HDFS vs machine locale (échantillon 100k–500k, mesures via Colab/Kaggle). Nom de la coéquipière à compléter (non bloquant). |
| **8. Dernière mesure** | **Non mesuré cette semaine** — Jalon 1 documentaire, pipeline pas encore codé. Première mesure au Jalon 2 : baseline Isolation Forest sur échantillon HDFS. |
| **9. Lien code (commit)** | `fb722f4` (Initial commit, modèle commun) ; livrables Jalon 1 dans `docs/jalon1/`. *État réel git : voir [[Notes]].* |
| **10. Tâches semaine suivante** | env `docker compose` + `.env` ; téléchargement HDFS + échantillon ; parsing Spark + Drain3 + table events + séquences ; squelette bout en bout (séance 3) ; baseline Isolation Forest ; 1re ligne `eval/runs_log.csv`. |
| **11. Remarques / validation** | Jalon 1 conforme au CDC 15 (jeu choisi, pipeline dessiné) ; données publiques Loghub, aucune donnée personnelle, coût nul ; prochaine étape = Jalon 2 (séance 4), MVP pipeline Spark + baseline. |
