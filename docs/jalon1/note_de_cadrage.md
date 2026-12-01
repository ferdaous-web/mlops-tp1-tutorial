# Note de cadrage — Jalon 1

**Équipe I5-B05 · Sujet 15 — Anomalies dans les logs Loghub avec Spark : Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log**
EMSI · Filière IA & Data · S9 2026/2027 · Encadrement : Pr. Lalla Amina Charaf
Livrable de la séance 2 (jalon 1) · 2 pages maximum

## 1. Objectif

Combiner trois briques : (1) un pipeline Big Data Spark qui traite au moins 1 million de lignes de logs ; (2) deux détecteurs d'anomalies, une baseline Isolation Forest sur compteurs d'événements et un modèle séquentiel profond (LSTM ou transformeur) sur séquences d'événements ; (3) un agent d'explication en lecture seule qui justifie chaque anomalie en citant les lignes de log concernées. On mesure la qualité de détection (précision, rappel, F1, PR-AUC), le temps de traitement Spark sur plusieurs volumes, et la qualité des explications (grille humaine + taux de citations valides). Le système ne bloque ni ne remédie : il alerte et explique, avec des preuves vérifiables.

## 2. Périmètre

**Inclus :**
- Jeu public étiqueté Loghub, HDFS v1 : environ 11,2 millions de lignes, environ 575 000 blocs (`block_id`), dont environ 2,9 % étiquetés anormaux — plus de 10 fois le minimum exigé d'un million de lignes.
- Pipeline Spark : lecture, parsing, extraction des modèles de logs (Drain3), construction de la table `events` et des séquences d'événements par `block_id`.
- Deux détecteurs : baseline Isolation Forest sur compteurs d'événements par bloc, et modèle séquentiel profond (LSTM ou transformeur).
- Agent d'explication en lecture seule (Spark SQL ou fonctions dédiées) produisant une explication avec citation des lignes, plus un vérificateur automatique de citations.
- Protocole d'évaluation, traçabilité des exécutions, installation par `docker compose`, dépôt Git documenté.

**Hors périmètre :**
- Blocage, remédiation ou toute action automatique à effet réel.
- Déploiement sur un cluster de production.
- Collecte de logs réels de l'école ou d'un tiers.
- Données personnelles réelles.

**Plan B :** jeu BGL (4,7 millions de lignes) si HDFS pose problème. Le développement se fait sur un échantillon de 100 000 à 500 000 lignes, puis les mesures sont prises sur le volume complet.

**Données et licence :** Loghub est diffusé pour un usage de recherche et académique. Le dépôt Loghub et les articles associés (He et al., Zhu et al.) seront cités dans le rapport. Données publiques, aucune donnée personnelle.

## 3. Architecture

Flux de données :

`HDFS.log → Spark (lecture, parsing) → Drain → table events → séquences par block_id → {Isolation Forest, LSTM} → agent d'explication (lecture seule) → vérificateur de citations → évaluation`

Composants :
1. **Ingestion** — lecture du fichier HDFS.log de Loghub par Spark.
2. **Parsing et Drain** — extraction des modèles de logs ; chaque ligne devient un événement typé.
3. **Agrégation** — table `events` et séquences ordonnées d'événements par `block_id`.
4. **Détection** — Isolation Forest sur les compteurs d'événements par bloc (baseline) et modèle séquentiel profond sur les séquences.
5. **Agent d'explication** — lecture seule via Spark SQL ; produit une explication en citant les lignes concernées.
6. **Vérificateur de citations** — contrôle automatique que chaque ligne citée existe réellement (anti-hallucination).
7. **Évaluation** — calcul des métriques A1 à A4 et journalisation dans `eval/runs_log.csv`.

**Frontières de confiance :** l'agent lit uniquement ; il n'écrit pas dans les données et ne déclenche aucune action. Toute explication doit citer des lignes existantes, vérifiées automatiquement.

**Pile technique :** PySpark (mode local), Drain3, scikit-learn, PyTorch (Google Colab ou Kaggle si GPU nécessaire), `docker compose`, Git. Coût nul. Versions figées dans `requirements.txt`, graines aléatoires fixées.

## 4. Protocole d'évaluation

- **Séparation sans fuite :** découpage chronologique par bloc selon l'heure de son premier événement, 70 % entraînement, 10 % validation, 20 % test. Drain et le vocabulaire d'événements sont appris sur l'entraînement uniquement. Les seuils sont réglés sur la validation, jamais sur le test.
- **Baseline :** Isolation Forest sur les compteurs d'événements par bloc.
- **A1 — Détection :** précision, rappel, F1 et PR-AUC (vu le déséquilibre) des deux détecteurs sur le jeu de test, avec plusieurs graines fixées.
- **A2 — Performance Spark :** temps de traitement mesuré sur au moins 3 volumes (par exemple 1 M, 5 M et 11 M de lignes).
- **A3 — Explications :** au moins 30 anomalies expliquées, notées par au moins deux personnes de 0 à 2 sur trois critères : exactitude, citation des preuves, utilité pour l'analyste. Indicateur automatique en complément : taux de citations valides.
- **A4 — Démonstration :** une anomalie détectée puis expliquée avec lignes citées, plus une vidéo de secours.
- **N5 — Traçabilité :** chaque exécution journalisée (date, commit, modèle, paramètres, métriques) dans `eval/runs_log.csv`.

**Seuil de décision :** maximisation du F1 sur la validation, appliqué une seule fois au test.
**Cibles internes (à confirmer après la première mesure) :** F1 du modèle profond supérieur ou égal à celui de la baseline ; note moyenne A3 supérieure ou égale à 1,5/2 par critère ; taux de citations valides égal à 100 %.

## 5. Rôles

| Membre | Rôle(s) |
|---|---|
| Hajar Benlemlih | Chef de projet |
| Hajar Benlemlih | Responsable rapport |
| Coéquipière (nom à confirmer) | Responsable évaluation |
| Coéquipière (nom à confirmer) | Responsable infrastructure |

## 6. Planning jusqu'au jalon 2

- **Séance 2 (16–21 nov. 2026) — Jalon 1 :** cadrage validé, jeu choisi, pipeline dessiné. *(réalisé)*
- **Sprint 2 (23–28 nov., pas de séance) :** environnement `docker compose`, téléchargement HDFS et échantillon, parsing Spark + Drain.
- **Séance 3 (30 nov.–5 déc.) :** démonstration du squelette de bout en bout.
- **Sprint 3 / Séance 4 (7–12 déc.) — Jalon 2 :** MVP démontré en direct, pipeline Spark et baseline Isolation Forest fonctionnels.

## 7. Risques et parades

| Risque | Parade |
|---|---|
| Machine trop faible pour le volume complet | Développer sur un échantillon 100k–500k, mesurer sur le volume complet via Colab/Kaggle. |
| L'agent invente des explications | Citation obligatoire des lignes + vérificateur automatique (taux de citations valides). |
| HDFS problématique (format, volume) | Plan B : BGL (4,7 M lignes). |
| Fuite entraînement/test | Découpage chronologique par bloc, Drain appris sur l'entraînement uniquement. |
| Retard de mise en place | Prioriser le squelette bout en bout pour la séance 3. |

Les 3 risques les plus pertinents au regard de l'**OWASP Top 10 for LLM Applications** :

| Risque OWASP | Parade |
|---|---|
| **LLM01 — Prompt injection** : une ligne de log malveillante contient des instructions qui parasitent le prompt | Agent en lecture seule (aucune action), prompt isolé du contenu des logs, sortie limitée à une explication + citations |
| **LLM05 — Mauvaise gestion des sorties** : l'explication du LLM est crue telle quelle (hallucination) | Vérificateur automatique : chaque `[L<n>]` citée doit exister dans le bloc (100 % mesuré, 0 tolérance) |
| **LLM02 — Divulgation d'informations sensibles** : les logs internes (adresses IP, chemins) partiraient vers un service externe | LLM 100 % local via Ollama : aucune donnée ne quitte la machine |
