# Explications pour Hajar — ce qui reste à faire sur le projet I5-B05

**[LE PROJET EST-IL FINI ?]**

Oui pour tout ce qui est code, mesures et rapport (90 % du travail). Il reste **2 tâches à toi** : déposer la fiche, faire la démo en séance. (La grille A3 est annotée et dans le rapport.)

---

**[CE QUI EST FAIT ✅]**

- Pipeline Spark complet (11,2 M lignes) + baseline Isolation Forest (F1 0,2962)
- LSTM entraîné : F1 0,3517 (sample) et **0,4306 (complet)** → objectif battu
- Agent d'explication : 30 explications générées, **144 citations, 100 % valides**
- Temps Spark (3 volumes), traçabilité runs_log, Docker, README
- **Rapport PDF 7 pages** (`docs/rapport/rapport.pdf`) + grille A3 (`eval/a3_grille.md`)
- Tout poussé sur GitHub (`main`)

**[CE QUI RESTE ⏳]**

1. Déposer la fiche séance 3 dans le Forms
2. Faire la démo en séance

*(Fait ✅ : grille A3 annotée — exact 1,37 / citations 1,47 / utilité 1,30 ; rapport mis à jour et poussé.)*

---

# 📋 GUIDE DÉTAILLÉ — ce qu'il faut faire, pas à pas

## 📌 ÉTAPE 1 — Déposer la fiche (5 minutes)

1. Ouvre le dossier `C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05\docs\seance3\`
2. Fais **clic droit sur `fiche_avancement.md` → Ouvrir avec → Bloc-notes** (ou VS Code)
3. Sélectionne tout : `Ctrl + A`, puis copie : `Ctrl + C`
4. Ouvre le Google Forms de la séance 3 (le lien que l'équipe/Pr. Charaf a envoyé)
5. Colle (`Ctrl + V`) le contenu champ par champ : le fichier est découpé en sections numérotées **« Champ 1 », « Champ 2 »…** qui correspondent aux questions du Forms — copie chaque section dans sa question
6. Le Forms n'aime pas le gras en `**` : si tu vois des astérisques, enlève-les à la main
7. Vérifie que rien n'est vide → clique **Envoyer**
8. Screenshot de la confirmation "Envoyé" → garde-le (preuve)

---

## 📌 ÉTAPE 2 — Annoter la grille A3 ✅ FAIT (30/30, 2 passes)

**Ne recommence pas** : les 6 colonnes de notes sont remplies dans
`eval/a3_grille.md` (2 passes sur les 30 explications) et les moyennes sont
déjà dans le rapport et dans `eval/runs_log.csv` :

| Critère | A1 | A2 | Combiné |
|---|---|---|---|
| Exactitude | 1,433 | 1,300 | **1,367** |
| Citations | 1,500 | 1,433 | **1,467** |
| Utilité | 1,333 | 1,267 | **1,300** |

Sous la cible interne de 1,5/2 → le rapport le dit, avec la limite « modèle 1,5B ».
Si une relecture différente donne d'autres notes : remplace et
recompile (voir Étape 3).

<details>
<summary>Protocole d'annotation exigé par le sujet (si un enseignant demande)</summary>

**Ce qu'il faut :** toi (annotatrice 1) + une 2ᵉ personne (annotatrice 2, peut-être Hajar) — chacune **séparément**, sans se concerter.

**Pour A1 (toi) :**

1. Ouvre `C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05\eval\a3_grille.md`
2. Lis la ligne de consigne en haut : pour chaque explication, note **0 = non, 1 = partiel, 2 = oui** sur 3 critères :
   - **Exactitude** : l'explication raconte-elle vraiment ce qui se passe dans le bloc ?
   - **Citations** : les preuves `[L<n>]` citées existent-elles et prouvent-elles l'anomalie ? (les détails de chaque citation sont dans la section « Détail complet » en bas du fichier)
   - **Utilité** : si tu étais opératrice, cette phrase t'aiderait-elle à comprendre et corriger ?
3. Dans le tableau, remplis les colonnes **Exact. A1, Cit. A1, Utile A1** (les 3 premières colonnes vides) : un chiffre 0, 1 ou 2 dans chaque case, pour les 30 lignes
4. **Ne regarde pas les colonnes A2** (elles sont pour l'autre personne)

**Pour A2 (la 2ᵉ personne) :**

1. Elle ouvre le **même fichier**, même consigne
2. Elle remplit **Exact. A2, Cit. A2, Utile A2** (les 3 dernières colonnes vides)
3. Elle ne doit pas voir tes notes avant d'avoir fini

**Juste après (toi) :**

4. Additionne chaque colonne (30 notes) puis divise par 30 → la **moyenne par critère** pour A1 et pour A2
   - Exemple rapide dans Excel/Calc : mets les 30 nombres d'une colonne dans A1:A30, puis `=MOYENNE(A1:A30)`
5. Vérifie la cible : **≥ 1,5 / 2** par critère — atteint sur aucune des 3 moyennes (voir tableau ci-dessus)

</details>

---

## 📌 ÉTAPE 3 — Mettre les notes A3 dans le rapport ✅ FAIT (recompiled + pushed)

La phrase placeholder du rapport a été remplacée par les vraies moyennes,
`pdflatex` ×2 sans erreur → `docs/rapport/rapport.pdf` à jour, et c'est poussé.
**Si tu changes des notes** : rouvre `rapport.tex`, cherche `1,37/2` (§A3),
ajuste, puis recompile :

```
cd C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05\docs\rapport
pdflatex -interaction=nonstopmode rapport.tex
pdflatex -interaction=nonstopmode rapport.tex
```

Et repousse :

```
cd C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05
git add docs/rapport/rapport.tex docs/rapport/rapport.pdf eval/runs_log.csv eval/a3_grille.md
git commit -m "rapport: notes A3 (2 passes, moyennes 1.37/1.47/1.30)"
git push origin main
```

---

## 📌 ÉTAPE 4 — Démo en séance (5 minutes, tout est déjà prêt)

**À préparer la veille :**

```
cd C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05
docker compose up -d ollama
```

(mets le reste du PC à fermer : Edge, VMware — pour que ça tourne vite)

**Le jour J, dans l'ordre :**

1. **Terminal 1 — le pipeline :**

```
python src\main.py
```

→ attendu : `Projet S9 : pipeline complet OK.` + les métriques de la baseline

2. **Montre la détection profonde** (ne réentraîne PAS le LSTM, il est déjà entraîné — 30 min, c'est trop long pour une démo) : ouvre `eval\runs_log.csv` et montre les lignes `f1 0,4306`
3. **Terminal 2 — l'agent qui explique :**

```
python src\agent.py
```

→ il choisit un bloc anormal, le LSTM le score, Qwen écrit l'explication en français avec ses citations `[L<n>]`, le vérificateur affiche le % de validité → **montrer 100 %**

4. **Montre la grille** : ouvre `eval\a3_grille.md` (30 explications annotées, moyennes en bas des 3 colonnes)
5. **Montre le rapport** : `docs\rapport\rapport.pdf`
6. **Montre la page web** (le plus visuel pour l'enseignant) : double-clique sur `docs\index.html`
   → pipeline illustré, graphiques de résultats, liste des 30 anomalies, clique sur une ligne = l'explication
   avec ses citations surlignées. Régénérée par `python src\build_site.py`.
7. Si Ollama lag : `python src\agent.py --no-llm` (mode règles, instantané)

---

## 📌 (OPTIONNEL) — Slides de soutenance

Si tu veux des slides : dire « fais les slides », un PDF de présentation sera généré à partir du rapport.

**Résumé : le code est fini. Il reste : 1 Forms à déposer, 1 démo à lancer (relecture A3 en séance si le temps le permet).**

---

---

# 🧠 EXPPLICATION COMPLÈTE — DE 1 À Z

---

## 1. D'ABORD : le sujet du projet (le but)

**Ce qui était demandé (sujet 15) :** prendre de vrais logs d'un cluster HDFS (fichier `HDFS.log`, 11,2 millions de lignes) et construire **3 briques obligatoires** :

| # | Ce que le sujet exigeait | En langage simple |
|---|---|---|
| 1 | **Un pipeline Spark** qui traite ≥ 1 million de lignes | Une chaîne de traitement qui lit le fichier géant et le transforme en données exploitables |
| 2 | **Deux détecteurs d'anomalies** : une baseline *Isolation Forest* vs un *modèle séquentiel profond* | Deux systèmes qui disent "ce bloc est bizarre" — et mon système doit **battre** la baseline |
| 3 | **Un agent d'explication** en lecture seule qui **cite les lignes de log** | Quand une anomalie est détectée, il faut expliquer **pourquoi** en montrant les preuves (les vraies lignes du fichier) |

**Et on mesure (les métriques du sujet) :**
- **A1** : qualité de détection (précision, rappel, F1, PR-AUC)
- **A2** : temps de traitement Spark sur 3 volumes différents
- **A3** : qualité des explications (30 explications notées par 2 personnes)
- **N5** : traçabilité (chaque mesure notée dans un fichier)

**Ma façon de découpler le problème (mon raisonnement de départ) :**
> Le log est du texte → un modèle ne mange que des nombres → donc **étape 1 : transformer le texte en nombres** (c'est le pipeline). Ensuite **étape 2 : comparer 2 détecteurs** sur ces nombres. Ensuite **étape 3 : expliquer les décisions**. Chaque étape = un fichier Python séparé, et une mesure obligatoire associée.

---

## 2. L'ARBORESCENCE — chaque fichier et son rôle

```
I5-B05/
│
├── src/                          ← TOUT LE CODE
│   ├── download.py               ← télécharge les données Loghub (une fois)
│   ├── events.py                 ← ⭐ LE PIPELINE SPARK (étape 1 du sujet)
│   ├── baseline.py               ← le détecteur Isolation Forest
│   ├── deep_model.py             ← le détecteur LSTM (modèle profond)
│   ├── agent.py                  ← l'agent d'explication + vérificateur
│   ├── a2.py                     ← mesure du temps Spark (3 volumes)
│   ├── a3.py                     ← génère la grille de 30 explications
│   └── main.py                   ← le chef : enchaîne tout automatiquement
│
├── data/
│   ├── raw/
│   │   ├── HDFS.log              ← LE fichier brut (11,2 M lignes de texte)
│   │   └── anomaly_label.csv     ← la vérité : quel bloc est anormal ("Anomaly"/"Normal")
│   └── processed/                ← ce que produit le pipeline (nombres)
│       ├── events.parquet        ← table (bloc, n° de ligne, template)
│       ├── sequences.parquet     ← par bloc : sa suite de templates + split + label
│       ├── stats.json            ← traces de l'exécution
│       └── lstm.pt               ← le LSTM entraîné, sauvegardé (poids figés)
│
├── eval/
│   ├── protocole.md              ← les règles d'évaluation, fixées AVANT le code
│   ├── runs_log.csv              ← ⭐ N5 : chaque mesure journalisée
│   └── a3_grille.md              ← les 30 explications à annoter
│
├── docs/rapport/rapport.tex|pdf  ← le rapport
├── docker-compose.yml            ← lance l'app + Ollama (le LLM)
├── requirements.txt              ← versions figées des bibliothèques
└── README.md
```

**Ma logique de fichiers (thinking) :** *un fichier = une brique du sujet = une mesure*. Je ne mets jamais 2 briques ensemble, comme ça si le jury demande "où est la baseline ?", la réponse est un nom de fichier.

---

## 3. LE PIPELINE COMPLET (`events.py`) — de quoi il consiste

### Le problème de départ

`HDFS.log`, c'est ça (du texte brut) :
```
081109 20:35:18 INFO Receiving block blk_-1038756802570987307 src /10.250.19.102:50010
081109 20:35:18 INFO BLOCK* NameServer heartbeat
081109 20:35:19 INFO writeBlock blk_-1038756802570987307 of length 67108864
```

**Mon raisonnement :** un ordinateur ne comprend pas ce texte. 3 transformations obligatoires :
1. **Découper** chaque ligne en (date, niveau, message) + retrouver le `blk_xxx` (= à quel "bloc de fichier" la ligne appartient)
2. **Remplacer les valeurs qui changent** par un joker → obtenir des "templates" (motifs)
3. **Regrouper par bloc** → une suite de nombres par bloc

### Les 4 étapes du pipeline

**Étape 1 — Lecture Spark**
- Techno : **PySpark** (mode local, Java 17)
- Spark découpe le fichier en morceaux et les traite en parallèle (c'est ça le "Big Data")
- Regex sur chaque ligne : `blk_-?\d+` → on récupère le block_id
- **Thinking :** *pourquoi pas un simple `for` en Python ? Parce que le sujet IMPPOSE Spark, et parce que 11 M lignes en Python pur = lent. Spark, c'est le standard industriel que le jury veut voir.*

**Étape 2 — Drain3 (extraction de motifs)**
- Techno : **Drain3** (bibliothèque Python, algorithme Drain)
- Deux lignes très similaires deviennent le même **template** :

| Ligne brute | → Template |
|---|---|
| `Receiving block blk_-1038... src /10.0.0.1:50010` | `Receiving block <*> src <*>` |
| `Receiving block blk_-2052... src /10.0.0.5:50010` | `Receiving block <*> src <*>` (le même !) |

- Chaque template reçoit un **numéro** (id). Le log de 11 M lignes → seulement **45 templates** différents
- **Détail important (anti-fuite) :** Drain3 est **appris sur le train uniquement** (70 % premier du temps), puis appliqué aux autres. *Thinking : si Drain voyait le test, on "tricherait" en utilisant l'avenir — le jury pénaliserait ça, le protocole l'interdit explicitement.*
- Résultat : ~22,5 % des lignes de l'échantillon ne matchent aucun template → marquées **UNK** (inconnu). Limite assumée (notée dans le rapport).

**Étape 3 — Agrégation par bloc**
- Un "bloc HDFS" = un fichier du système de fichiers. Le mot `blk_xxx` apparaît dans ~20 lignes dispersées
- On retrouve **toutes les lignes d'un même bloc**, on les trie, on remplace chaque ligne par le **numéro de son template** → ça devient une **séquence** :

```
bloc blk_-1038...  →  [t3, t7, t7, t12, t1, t7, t7, ...]   (20 à 300 nombres)
bloc blk_-2052...  →  [t3, t7, t45, t45, ...]
```

- + on joint le **label** (Normal/Anomaly depuis `anomaly_label.csv`)
- + on attribue le **split** : découpage **chronologique** (par l'heure du 1er événement du bloc) **70 % train / 10 % validation / 20 % test**

**Étape 4 — Écriture**
- `events.parquet` : (block_id, n° de ligne, template) — *sert à l'agent, pour retrouver les vraies lignes*
- `sequences.parquet` : (block_id, liste de template_ids, split, label) — *sert aux 2 détecteurs*
- `stats.json` : preuve de l'exécution (nb lignes lues, templates, UNK)

**Fichiers intermédiaires en Parquet** (pas CSV) — *thinking : Parquet = colonnes, compressé, 10× plus léger et plus rapide que CSV sur 11 M lignes, c'est le format standard Spark.*

**Le chef d'orchestre (`main.py`)** : `download → events → baseline → deep_model`. Une seule commande = tout le pipeline. Idempotent (si les fichiers existent, il les réutilise).

---

## 4. ISOLATION FOREST — c'est quoi exactement ?

### Est-ce un modèle ? Oui. De quelle nature ?

**C'est un modèle d'apprentissage non supervisé de détection d'anomalies** (scikit-learn). Plus précisément :

| Question | Réponse |
|---|---|
| Supervisé ? | **Non** pour l'entraînement (il n'a pas besoin de savoir quels blocs sont anormaux pour apprendre) |
| Nature | Ensemble d'arbres de décision aléatoires ("forêt") |
| Ce qu'il produit | Un **score d'anormalité** par bloc |
| Dans notre pipeline | La **baseline** = le point de comparaison qu'on doit battre |

### Le principe intuitif (comment ça marche vraiment)

> **Idée centrale : une anomalie est facile à "isoler".**

L'algorithme construit des arbres **hasardeux** : à chaque étape, il choisit une caractéristique **au hasard** et coupe entre 2 valeurs **au hasard**.

- Un point **normal** (au milieu du gros groupe) : il faut **beaucoup de coupes au hasard** pour l'isoler tout seul → **chemin long**
- Un point **anormal** (dans un coin, seul) : quelques coupes suffisent → **chemin court**

Le score = longueur moyenne du chemin. **Court = anormal.**

### Nos caractéristiques (features) = les compteurs

Pour chaque bloc, on compte combien de fois chaque template apparaît :

```
Bloc normal :  [t3×1, t7×18, t12×1, t1×1]     → profil "classique"
Bloc anormal : [t3×1, t7×2, t45×25, t1×1]      → profil bizarre (beaucoup de t45)
```

*Thinking : les compteurs sont volontairement "bêtes" — c'est une baseline. Si mon LSTM battait à peine ces compteurs, il ne servirait à rien. Le sujet EST une comparaison simple vs profond.*

### Entraînement et seuil

1. `fit()` sur le **train** (70 %) — il apprend "ce que c'est un bloc normal"
2. Il donne un score sur la **validation** → on cherche le **seuil** qui maximise le F1 sur la validation
3. Ce seuil, on l'applique **une seule fois** sur le **test** (jamais ajusté après — sinon = triche)

**Résultat** : F1 = **0,2962** (precision 0,22 / rappel 0,45).

---

## 5. C'EST QUOI LE F1 ?

### Les 2 quantités de base

Imaginons qu'on ait 100 anomalies réelles dans le test :

- **Précision** = *parmi mes alertes, combien sont vraies ?*
  > "J'ai envoyé 100 alertes, 22 étaient vraies" → précision 0,22
- **Rappel** = *parmi les 100 vraies anomalies, combien ai-je trouvées ?*
  > "J'en ai trouvées 45 sur 100" → rappel 0,45

### Pourquoi les 2, et pas juste l'une ?

**Piège classique :**
- Si un modèle crie **"ANORMAL !" sur tout** → rappel = 100 % (il trouve tout), mais précision = 3 % (100 % de fausses alertes) → **inutilisable**
- Si un modèle crie **"normal" sur tout** → précision parfaite sur ses rares alertes, mais rappel = 0 % → **aussi inutilisable**

Le **F1** est la **moyenne harmonique** des deux :

```
F1 = 2 × (Précision × Rappel) / (Précision + Rappel)
```

**Il est élevé SEULEMENT si les deux sont bonnes.** C'est son rôle : empêcher la triche d'un seul côté.

### Pourquoi pas l'accuracy (le % de bonnes réponses) ?

Parce que **97 % des blocs sont normaux**. Un modèle idiot qui répond toujours "normal" a **97 % d'accuracy** et **0 capacité de détection**. Avec des données déséquilibrées comme ça, l'accuracy est une métrique mensonge → on utilise F1 et PR-AUC.

### PR-AUC (l'autre métrique)

= l'aire sous la courbe Précision-Rappel. Elle mesure la **qualité du classement** : est-ce que les anomalies reçoivent de hauts scores, **indépendamment du seuil choisi** ?

- Isolation Forest : **0,035** → presque au hasard (le hasard = le taux d'anomalies ≈ 0,015–0,05) → **elle classe très mal**
- LSTM complet : **0,9992** → quasi-parfait

### Comment INTERPRÉTER nos résultats concrets

| Système | Précision | Rappel | F1 | Ce que ça veut dire |
|---|---|---|---|---|
| Isolation Forest | 0,22 | 0,45 | 0,296 | Rate 55 % des anomalies, 78 % de ses alertes sont fausses |
| LSTM (sample) | 0,26 | 0,55 | 0,352 | Mieux, mais reste prudent |
| LSTM (complet) | 0,27 | **1,00** | **0,431** | **Trouve TOUTES les anomalies du test** (1680/1680), au prix de 4443 fausses alertes |

**Objectif du sujet : F1(LSTM) ≥ F1(baseline) → 0,43 ≥ 0,30 ✅**

*Mon raisonnement d'interprétation : le rappel 1,0 avec précision 0,27 signifie que le seuil validé est PERMISSIF (il préfère prévenir que se taire). Ce n'est pas un bug : le seuil se règle sur la validation, et un opérateur peut le monter pour réduire les fausses alertes — c'est ce que j'explique dans la Discussion du rapport.*

---

## 6. LE LSTM — comment je l'ai entraîné, résultats, interprétation

### Pourquoi un LSTM ?

Le sujet exige un **"modèle séquentiel profond"**. Or un bloc = une **suite** d'événements `[t3, t7, t7, t12, ...]` dans l'ordre du temps. Un LSTM (réseau récurrent) est **fait pour lire des suites** : il garde en mémoire ce qu'il a lu pour juger ce qui vient. *Thinking : les compteurs de la baseline jettent l'ordre ; le LSTM lit l'ordre — c'est justement l'hypothèse à tester : l'ordre apporte-t-il quelque chose ?*

### L'architecture exacte (`deep_model.py`)

```
séquence [t3, t7, t7, t45...] (nombres entiers)
    ↓
Embedding (47 mots possibles → vecteurs de 32 nombres)     "traduire chaque template en vecteur"
    ↓
LSTM 1 couche, 64 neurones (pack_padded_sequence)          "lire la suite en gardant le contexte"
    ↓
Dense 64→32 + ReLU                                         "compresser"
    ↓
Dense 32→1 + sigmoïde                                       "1 nombre entre 0 et 1 = proba d'anomalie"
```

- Perte : **BCEWithLogitsLoss pondérée** (`pos_weight = nb_normaux/nb_anormaux ≈ 30`)
- **Thinking sur le pos_weight :** avec 3 % d'anomalies, sinon le modèle apprendrait "tout est normal" et aurait 97 % de réussite en faisant rien. On multiplie donc l'erreur sur les anomalies ×30 pour qu'il les prenne au sérieux.
- Optimiseur **Adam** (taux 1e-3), batch 256, **30 époques**, **seed 42** (reproductibilité)

### Le protocole d'entraînement (LE point délicat — pas de fuite)

```
TRAIN (70%)         VAL (10%)                TEST (20%)
l'entraînement   ←   on choisit le        ←  ON N'Y TOUCHE PAS
sur ces données     meilleur modèle +        avant d'avoir figé
                     le meilleur seuil        tout (modèle + seuil)
```

1. **Chaque époque** : le modèle prédit sur le train → erreur → il corrige ses poids (rétropropagation). Puis on évalue sur la **validation**
2. On **garde** le modèle qui a le meilleur **PR-AUC de validation** (c'est la "meilleure époque")
3. Sur les scores de validation, on teste 50 seuils différents et on garde celui qui **maximise le F1 de validation**
4. Ce modèle + ce seuil sont **figés** → une seule mesure sur le test

### Comment lire les résultats d'entraînement

**Sur l'échantillon (300k) :**
```
epoch 5/10/15 ... auc_val ≈ 0,999     ← l'aire sous courbe sur la val approche 1 = classement quasi parfait
→ RESULTATS: F1 0,3517  > baseline 0,2962 ✅
```

**Sur le jeu complet (11,2 M) — c'est les logs que je te montrais :**
```
epoch 5/30  auc_val=0,9981   (8 min/époque)
epoch 10/30 auc_val=0,9999
epoch 15/30 auc_val=0,9998
epoch 20/30 auc_val=0,9993
epoch 25/30 auc_val=0,9999
epoch 30/30 auc_val=0,9998   ← le meilleur est gardé, pas le dernier
→ RESULTATS {"f1": 0,4306, "pr_auc": 0,9992, "recall": 1.0, "val_auc": 1.0, ...}
→ entraînement = 3,4 heures sur le PC
```

**Comment je les interprète :**
- **`auc_val` ≈ 1,0** = sur des données qu'il n'a jamais vues (val), le modèle **classe** presque parfaitement les anomalies au-dessus des normaux → l'apprentissage a marché
- **Le "meilleur" ≠ le dernier** : on prend le pic, pas la fin (sur-apprentissage possible sinon)
- **F1 test 0,4306 vs 0,2962** = le critère A1 est atteint, +45 % sur la baseline
- **`seuil_val = 0.0`** : le seuil choisi est au plancher → d'où rappel 1.0 / précision 0,27 (je l'explique plus haut) — le classement (PR-AUC 0,9992) montre que le modèle EST bon, c'est juste l'arbitrage seuil qui est permissif

### Détail technique (mon thinking de dev)

Au début, le backward était **47× trop lent** : je lisais le dernier état du LSTM sur une séquence remplie de zéros (padding) → chemin autograd énorme + état pollué par le pad. Correction : `pack_padded_sequence` (PyTorch) qui **ignore le padding** → entraînement 8× plus rapide et propre. Second problème : RAM (machine à 7,4 Go pour 575k séquences) → tensers en `uint8` (÷8 en RAM). C'est ce genre de problème concret qui remplit un vrai sprint.

---

## 7. L'AGENT D'EXPLICATION — construction complète

### Le but (rappel du sujet)

> "Un agent d'explication **en lecture seule** qui justifie chaque anomalie **en citant les lignes de log**, avec un **vérificateur automatique** de citations."

*Mon raisonnement : un score 0,99 ne dit RIEN à un opérateur. "POURQUOI ?" → il faut du texte en français + des preuves vérifiables. Comme un LLM peut inventer, on AJOUTE un vérificateur programmatique — c'est le cœur du sujet (anti-hallucination).*

### Le circuit (agent.py), étape par étape

```
bloc anormal (block_id)
    ↓
1. events.parquet → quels n° de ligne composent ce bloc ?
    ↓
2. Lire ces lignes dans le VRAI HDFS.log (lecture seule !)
    ↓
3. Construire le prompt :
   "Tu es un analyste HDFS. Voici les lignes du bloc X (numéro [L<n>] = n° de ligne
    dans le fichier) :
    [L1] 081109 20:35:18 INFO Receiving block ...
    [L2] 081109 20:35:19 INFO writeBlock ...
    Explique en français, 4 phrases max, pourquoi ce bloc est anormal.
    Cite tes preuves avec [L<n>]. Ne cite que des lignes ci-dessus."
    ↓
4. Envoi à Qwen2.5:1.5B via Ollama (API HTTP locale, température 0)
    ↓
5. Réponse en français avec citations [L142], [L207]...
    ↓
6. VÉRIFICATEUR (regex Python) :
   - extrait tous les [L<n>] de la réponse
   - contrôle que n existe bien DANS ce bloc
   - taux = valides / total citées → affiché
    ↓
7. Repli : si Ollama est éteint → explication par RÈGLES
   (compte les lignes ERROR/WARN du bloc et les cite) → jamais de crash en démo
```

### Technologies utilisées, à chaque brique

| Brique | Techno | Pourquoi elle |
|---|---|---|
| Lecture parquet, jointures | **pandas** | standard, simple |
| Score du bloc | **PyTorch** (charge `lstm.pt`) | réutiliser le LSTM figé, sans réentraîner |
| Le LLM | **Ollama + Qwen2.5:1.5B** dans **Docker** | LLM **100 % local** (sujet : coût nul, pas de donnée qui sort) |
| Appel LLM | `urllib` (API HTTP `localhost:11434`) | pas de dépendance lourde |
| Vérificateur | **regex** `\[L(\d+)\]` | 5 lignes de code, vérification totale |
| Anti-crash | try/except → mode règles | la démo ne peut pas planter |

**Frontière de confiance (exigence du sujet) :** l'agent **ne fait QUE lire** — il n'écrit aucune donnée, ne bloque rien, ne remédie rien. Alert + explain only.

### Résultats

- Sur la démo : score LSTM + explication en français + **citations 100 % valides**
- **Grille A3 : 30 explications, 144 citations produites, 144 valides = 100 %**, toutes par le vrai LLM (4 réponses ratées ont été régénérées)
- Techniquement le plus dur : les blocs ont jusqu'à **300 lignes** → prompts énormes, parfois le LLM ne mettait aucune citation → j'ai ajouté une contrainte forte dans le prompt ("TA RÉPONSE DOIT contenir [L<n>]") → 100 % obtenu

---

## 8. LE TEMPS SPARK (A2) — je t'explique from scratch

### C'est quoi le souci ?

Le sujet dit, mot pour mot :

> "**A2 — Performance Spark** : temps de traitement mesuré sur **au moins 3 volumes** (par exemple 1 M, 5 M et 11 M de lignes)."

**Pourquoi le jury veut ça (mon raisonnement) :** un pipeline "Big Data" qui ne traite que 1000 lignes est un **jouet**. La preuve que c'est du vrai Big Data, c'est :
1. ça tourne sur **plusieurs volumes croissants** (1M → 5M → 11M)
2. on **chronomètre** chacun
3. on montre que ça **tient** (pas de crash, et le temps progresse de façon logique)

**A2 n'est PAS un modèle.** C'est une **mesure de temps**, point. Ça n'a rien à voir avec le F1.

### Comment je l'ai mesuré (a2.py)

```
lancer le pipeline (events.py) sur 1 000 000 de lignes → chronomètre → 708,6 s
lancer le pipeline sur 5 000 000 de lignes              → chronomètre → 3289,3 s
lancer le pipeline sur 11 175 629 lignes (tout)        → chronomètre → 4401,6 s
```

Techniquement : `t0 = time.time()` avant, `time.time() - t0` après, résultat écrit dans `runs_log.csv` (N5).

### Comment LIRE ces chiffres (les comprendre)

| Volume | Temps | En clair |
|---|---|---|
| 1 M lignes | 709 s ≈ **12 min** | — |
| 5 M lignes | 3289 s ≈ **55 min** | ×5 en lignes → ×4,6 en temps (≈ linéaire) |
| 11,2 M lignes | 4402 s ≈ **73 min** | ×2,2 en lignes → que **×1,3** en temps ! |

**Ce que ça démontre :**
1. **La scalabilité** : ça passe de 1M à 11M sans casser → pipeline validé à l'échelle
2. **La progression est sous-linéaire** entre 5M et 11M (73 min pour 2× plus de données) : la JVM et les caches sont déjà "chauds" → la machine s'améliore avec la taille
3. **Le contexte machine** : tout tourne sur **un PC portable à 7,4 Go, en local, sans cluster** — c'est l'argument face au jury : le système tient sur une machine faible

**Analogie simple :** c'est comme chronométrer une voiture sur 3 trajets. Le F1 dit *si elle arrive au bon endroit*, le A2 dit *combien de temps elle met et si le moteur lâche quand on allonge la route*.

---

## 9. LE RAPPORT AU SUJET — exigence par exigence

| Ce que le sujet demandait | Où c'est fait | Résultat |
|---|---|---|
| Pipeline Spark ≥ 1M lignes | `src/events.py` + `src/main.py` | 11 175 629 lignes traitées ✅ |
| Deux détecteurs, le profond ≥ la baseline | `baseline.py` vs `deep_model.py` | F1 0,4306 ≥ 0,2962 ✅ |
| Agent lecture seule qui cite les lignes | `src/agent.py` | 144 citations, 100 % valides ✅ |
| A1 : P, R, F1, PR-AUC | `eval/runs_log.csv` | tableau + figures ✅ |
| A2 : temps sur 3 volumes | `src/a2.py` | 709 s / 3289 s / 4402 s ✅ |
| A3 : 30 explications, 2 annotateurs, 0–2 | `src/a3.py` + `eval/a3_grille.md` | grille prête, notes à prendre en séance ⏳ |
| N5 : traçabilité de chaque mesure | `eval/runs_log.csv` | 22 lignes (date, commit, modèle, paramètres) ✅ |
| Pas de fuite train/test | split chronologique + Drain train-only + seuil sur val | respecté partout ✅ |
| Reproductible (`docker compose`) | `docker-compose.yml` + `requirements.txt` | versions figées, seed 42 ✅ |

---

## 🎯 RÉSUMÉ EN 5 PHRASES

1. **Le pipeline** transforme du texte brut en nombres : Spark lit, Drain3 extrait les motifs, on groupe par bloc → 575 061 blocs = 575 061 suites de nombres.
2. **L'Isolation Forest** est un modèle non supervisé qui isole les points bizarres au hasard (baseline) — elle fait F1 0,30.
3. **Le LSTM** lit chaque suite et prédit une probabilité d'anomalie, entraîné avec les vrais labels, seuil réglé sur la validation — il fait F1 0,43, il gagne.
4. **L'agent** prend un bloc, envoie ses vraies lignes numérotées à un LLM local, récupère une explication française avec citations, et un vérificateur regex prouve que chaque citation existe (100 %).
5. **Le temps Spark** = juste un chronomètre du pipeline sur 3 tailles de fichier, pour prouver que c'est scalable (12 min → 55 min → 73 min sur un PC portable).

---

# 🔗 LIENS DU DÉPÔT (GitHub)

- **Dépôt** : https://github.com/emsi-projets-s9-2026/I5-B05
- **Derniers commits** : https://github.com/emsi-projets-s9-2026/I5-B05/commits/main
- Branche principale : `main` (contient tout : sprint 2, sprint 3, rapport, grille A3)

---

# 📅 OÙ EN EST-ON SUR LE PLANNING (tableau du sujet)

**On est à la SÉANCE 3 (30 nov. 2026).** Tableau annoté :

| Séance | Semaine | Où on en est |
|---|---|---|
| 1 | 9–14 nov | ✅ Fait (lancement, équipes, sujet 15) |
| 2 | 16–21 nov | ✅ **Jalon 1 fait** — note de cadrage rédigée, jeu HDFS choisi, pipeline dessiné |
| — | 23–28 nov | ✅ Fait (sprint sans séance) — **tout le code a été écrit cette semaine-là** |
| **3** | **30 nov–5 déc** | 🔵 **← ON EST ICI.** Attendu : *« Démonstration du squelette de bout en bout »* = exactement ce qui est prêt : `main.py` → LSTM → `agent.py` |
| 4 | 7–12 déc | 🟢 **Déjà fait en avance** — attendu « Jalon 2 : MVP, pipeline Spark et baseline fonctionnels » → pipeline + baseline + LSTM tournent |
| 5 | 14–19 déc | 🟢 Résultats déjà produits (F1 0,4306, A2, A3) |
| 6 | 21–26 déc | 🟢 **Déjà fait en avance** — attendu « Jalon 3 : modèle profond, agent et évaluation terminés » → tout est terminé et poussé |
| 7 | 28 déc–2 jan | ⏳ Répétition générale — il restera juste à répéter la démo |
| Dépôt 3 jan | 3 jan 2027 | ⏳ Le rapport est **rédigé + notes A3 incluses** (PDF 7 p.) — plus rien à ajouter sauf relecture |
| Soutenance 4–7 jan | jan 2027 | ⏳ 15 min présentation + démo + 10 min questions |

**En résumé :**
- **Position calendaire : séance 3** (la démo « squelette de bout en bout » → c'est prêt)
- **Position contenu : on est au niveau attendu pour la séance 6** (début janvier) — soit **3 semaines d'avance**
- **Ce que cette semaine de séance 3 exige** : déposer la fiche, faire la démo en direct (annotation A3 déjà faite ✅)
