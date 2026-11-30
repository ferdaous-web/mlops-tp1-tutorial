# Explications pour Hajar — ce qui reste à faire sur le projet I5-B05

**[LE PROJET EST-IL FINI ?]**

Oui pour tout ce qui est code, mesures et rapport (90 % du travail). Il ne reste que **4 tâches humaines** : déposer la fiche, annoter la grille à 2, faire la démo en séance, mettre la note A3 dans le rapport.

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
2. Annoter la grille A3 (toi + 1 personne)
3. Inscrire la moyenne A3 dans le rapport, recompiler, pousser
4. Faire la démo en séance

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

## 📌 ÉTAPE 2 — Annoter la grille A3 (2 personnes, ~45 min, indépendamment)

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
5. Vérifie la cible : **≥ 1,5 / 2** par critère — si c'est bon, l'objectif A3 est atteint

---

## 📌 ÉTAPE 3 — Mettre les notes A3 dans le rapport (10 minutes)

1. Ouvre `C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05\docs\rapport\rapport.tex` (Bloc-notes ou VS Code)
2. Cherche cette phrase (Ctrl+F : `moyenne des notes`) :

   > la moyenne des notes fera l'objet d'une mise à jour en séance

3. **Remplace-la** par, avec tes vrais chiffres :

   > Note moyenne sur 2 : exactitude X,XX/2, citation des preuves X,XX/2, utilité X,XX/2 (2 annotateurs, 30 explications).

4. Ouvre un terminal dans `docs\rapport` et compile **2 fois** :

```
cd C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05\docs\rapport
pdflatex -interaction=nonstopmode rapport.tex
pdflatex -interaction=nonstopmode rapport.tex
```

5. Vérifie que `rapport.pdf` vient d'être mis à jour (l'horodatage)
6. Pousse :

```
cd C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05
git add docs/rapport/rapport.tex docs/rapport/rapport.pdf
git commit -m "rapport: notes A3 (2 annotateurs)"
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

4. **Montre la grille** : ouvre `eval\a3_grille.md` (30 explications prêtes à annoter)
5. **Montre le rapport** : `docs\rapport\rapport.pdf`
6. Si Ollama lag : `python src\agent.py --no-llm` (mode règles, instantané)

---

## 📌 (OPTIONNEL) — Slides de soutenance

Si tu veux des slides : dire « fais les slides », un PDF de présentation sera généré à partir du rapport.

**Résumé : le code est fini. Il reste : 1 Forms à déposer, 30 notes à donner à 2, 1 phrase à changer dans le rapport, 1 démo à lancer.**
