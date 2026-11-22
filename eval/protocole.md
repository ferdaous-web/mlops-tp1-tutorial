# Protocole d'évaluation

À fixer **avant** de développer. Toute modification ultérieure est justifiée et datée ici.

| Élément | Choix |
|---|---|
| Question posée | Les deux détecteurs (baseline Isolation Forest et modèle séquentiel profond) séparent-ils correctement les blocs anormaux des blocs normaux, et l'agent produit-il des explications exactes, citées et utiles ? |
| Métrique(s) | A1 : précision, rappel, F1, PR-AUC. A2 : temps de traitement Spark. A3 : notes humaines 0–2 (exactitude, citation des preuves, utilité) et taux de citations valides. |
| Jeu de test | Loghub HDFS v1 (~11,2 M lignes, ~575 000 blocs, ~2,9 % anormaux). Découpage chronologique par bloc selon l'heure du premier événement : 70 % entraînement, 10 % validation, 20 % test. Drain et vocabulaire appris sur l'entraînement uniquement. |
| Baseline | Isolation Forest sur les compteurs d'événements par bloc. |
| Conditions | PySpark local, Drain3, scikit-learn, PyTorch (Colab/Kaggle si GPU). Versions figées, plusieurs graines fixées. Seuils réglés sur la validation, jamais sur le test. |
| Critère de succès | F1 du modèle profond ≥ F1 baseline ; note moyenne A3 ≥ 1,5/2 par critère ; taux de citations valides = 100 % ; A2 mesuré sur ≥ 3 volumes (ex. 1 M, 5 M, 11 M lignes). |
| Traçabilité | Chaque exécution ajoutée à `eval/runs_log.csv` : date, commit, modèle, version, paramètres, résultat. |

## Historique des modifications

| Date | Modification | Raison |
|---|---|---|
| 2026-11-22 | Création du protocole (Jalon 1) | Cadrage initial, avant tout développement. |
