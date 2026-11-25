# -*- coding: utf-8 -*-
"""Genere docs/Avancement_Projet_PFA.docx (puis export PDF via Word COM)."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCX = os.path.join(HERE, "Avancement_Projet_PFA.docx")
LOGO = r"C:\Users\LENOVO\Desktop\rapport_pfa_overleaf\images\logo_emsi.png"
DATE = "23 novembre 2026"

doc = Document()

# --- marges + style de base ---
for s in doc.sections:
    s.top_margin, s.bottom_margin = Cm(2), Cm(2)
    s.left_margin, s.right_margin = Cm(2.5), Cm(2.5)
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)


def h(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x73)
    return p


def p(text, bold=False, size=None, align=None):
    par = doc.add_paragraph()
    r = par.add_run(text)
    r.bold = bold
    if size:
        r.font.size = Pt(size)
    if align:
        par.alignment = align
    return par


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hd in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = hd
        for par in cell.paragraphs:
            for r in par.runs:
                r.bold = True
                r.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val
            for par in cells[i].paragraphs:
                for r in par.runs:
                    r.font.size = Pt(10)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    return t


# ============================ PAGE DE GARDE ============================
if os.path.exists(LOGO):
    doc.add_picture(LOGO, width=Cm(5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

p("ÉCOLE MOHAMMADIA D'INGÉNIEURS — EMSI", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
p("Filière Intelligence Artificielle & Data · S9 2026/2027", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p("AVANCEMENT DU PROJET PFA", bold=True, size=26, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p("Sujet 15 — Anomalies dans les logs Loghub avec Spark :", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
p("Isolation Forest contre modèle séquentiel profond,\net agent d'explication citant les lignes de log",
  bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p("Équipe I5-B05", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
p("Hajar Benlemlih — chef de projet, responsable rapport", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
p("El moussati Ferdaous — responsable évaluation, responsable infrastructure",
  size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p("Encadrement : Pr. Lalla Amina Charaf", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p("État d'avancement — Jalon 1 (séance 2)", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
p(DATE, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ============================ 1. SUJET ============================
h("1. Rappel du sujet et périmètre", 1)
p("Objectif du projet. Combiner trois briques : (1) un pipeline Big Data Spark traitant au moins "
  "1 million de lignes de logs ; (2) deux détecteurs d'anomalies — une baseline Isolation Forest "
  "sur compteurs d'événements et un modèle séquentiel profond (LSTM ou transformeur) sur séquences "
  "d'événements ; (3) un agent d'explication en lecture seule qui justifie chaque anomalie en citant "
  "les lignes de log concernées. Le système alerte et explique : il ne bloque ni ne remédie.")
p("Données. Jeu public étiqueté Loghub, HDFS v1 : ~11,2 millions de lignes, ~575 000 blocs (block_id), "
  "~2,9 % étiquetés anormaux — plus de 10 fois le minimum exigé. Plan B : BGL (4,7 millions de lignes). "
  "Licence recherche/académique, aucune donnée personnelle, coût nul.")
p("Architecture retenue.")
p("HDFS.log → Spark (lecture, parsing, Drain3) → table events → séquences par block_id → "
  "{Isolation Forest, LSTM/transformeur} → agent d'explication (lecture seule) → "
  "vérificateur de citations → évaluation", bold=True)
p("Frontière de confiance. L'agent lit uniquement via Spark SQL ; toute explication doit citer des "
  "lignes réellement existantes, contrôlées automatiquement par un vérificateur anti-hallucination.")
p("Pile technique. PySpark (mode local), Drain3, scikit-learn, PyTorch (Colab/Kaggle si GPU), "
  "docker compose, Git ; versions figées dans requirements.txt et graines aléatoires fixées.")

# ============================ 2. PLAN DE TRAVAIL ============================
h("2. Plan de travail", 1)
table(
    ["Étape", "Période", "Contenu", "Statut"],
    [
        ["Jalon 1 — cadrage", "Séance 2 (16–21 nov.)", "Cadrage validé, jeu choisi, pipeline dessiné", "Réalisé"],
        ["Sprint 2 (sans séance)", "23–28 nov.", "Environnement docker compose, téléchargement HDFS, parsing Spark + Drain", "En cours"],
        ["Séance 3", "30 nov.–5 déc.", "Démonstration du squelette de bout en bout", "À faire"],
        ["Jalon 2 — MVP", "Séance 4 (7–12 déc.)", "Pipeline Spark et baseline Isolation Forest fonctionnels, démo en direct", "À faire"],
    ],
    widths=[3.5, 3.5, 7.5, 2.5],
)
p("Protocole d'évaluation. Découpage chronologique par bloc selon l'heure du premier événement "
  "(70 % entraînement / 10 % validation / 20 % test), sans fuite : Drain et le vocabulaire sont "
  "appris sur l'entraînement uniquement, les seuils réglés sur la validation. Métriques : "
  "A1 détection (précision, rappel, F1, PR-AUC sur plusieurs graines) ; A2 performance Spark sur "
  "au moins 3 volumes (1 M, 5 M, 11 M lignes) ; A3 qualité des explications (≥ 30 anomalies, "
  "2 annotateurs, grille 0–2, taux de citations valides) ; A4 démonstration ; N5 traçabilité de "
  "chaque exécution dans eval/runs_log.csv. Seuil de décision : F1 maximal sur la validation, "
  "appliqué une seule fois au test.")

# ============================ 3. ETAT JALON 1 ============================
h("3. État d'avancement du Jalon 1 — livrables produits", 1)
p("Le Jalon 1 est un livrable documentaire. Il est intégralement produit :")
bullets([
    "docs/jalon1/note_de_cadrage.md — note de cadrage (~1 057 mots) : objectif, périmètre inclus/exclus, "
    "architecture, protocole d'évaluation A1–A4 et N5, rôles, planning jusqu'au jalon 2, risques et parades.",
    "docs/jalon1/fiche_avancement.md — réponses aux champs 5 à 11 du formulaire hebdomadaire, prêtes à coller.",
    "Dépôt Git documenté : README.md, REGLES_DU_DEPOT.md, SPRINT.md, eval/protocole.md, data/README.md, "
    "Dockerfile, docker-compose.yml, requirements.txt, .env.example.",
    "Ce document (docs/Avancement_Projet_PFA.pdf) et le vault de travail du projet.",
])
p("Éléments figés au Jalon 1 : jeu choisi (HDFS v1, plan B BGL), pipeline dessiné de bout en bout, "
  "protocole sans fuite 70/10/20, baseline Isolation Forest définie, rôles de l'équipe, pile technique "
  "et contraintes de reproductibilité (versions figées, graines fixées, coût nul).")
p("Aucune mesure n'est produite à ce stade : src/main.py reste un squelette, rien n'est exécutable. "
  "La première mesure (baseline Isolation Forest sur échantillon HDFS) est prévue au Jalon 2.",
  bold=True)

# ============================ 4. CHAMPS 5-11 ============================
h("4. Formulaire hebdomadaire — champs 5 à 11", 1)
table(
    ["Champ", "Réponse"],
    [
        ["5. Fait cette semaine",
         "Cadrage du sujet validé (objectif, périmètre, architecture, rôles). Jeu choisi : Loghub HDFS v1 "
         "(~11,2 M lignes, ~575 000 blocs, ~2,9 % anormaux), plan B BGL. Pipeline dessiné (lecture Spark → Drain → "
         "table events → séquences par block_id → Isolation Forest + LSTM → agent lecture seule → vérificateur de "
         "citations → évaluation). Protocole d'évaluation fixé : split chronologique 70/10/20 sans fuite, métriques "
         "A1, performance A2 sur 3 volumes, grille A3 (30 explications, 2 annotateurs, 0–2), démonstration A4, "
         "traçabilité N5. Pile technique et reproductibilité arrêtées. Dépôt documenté ; note de cadrage et fiche "
         "rédigées dans docs/jalon1/."],
        ["6. Non fait, et pourquoi",
         "Pipeline Spark non implémenté : le Jalon 1 est un livrable de cadrage, le code est prévu aux séances 3 "
         "et 4 (Jalon 2). Téléchargement et traitement du jeu HDFS non lancés (dépendent du pipeline). Aucune "
         "mesure de détection ni de performance : rien d'exécutable, src/main.py est un squelette. Agent "
         "d'explication non démarré : prévu après la baseline."],
        ["7. Point de blocage",
         "Aucun blocage technique à ce jour. Point de vigilance : volume HDFS (11,2 M lignes) face à la machine "
         "locale — développement sur un échantillon de 100k à 500k lignes, mesures sur le volume complet via "
         "Colab/Kaggle. Nom de la coéquipière à propager dans la note de cadrage (non bloquant)."],
        ["8. Dernière mesure obtenue",
         "Non mesuré cette semaine. Raison : le Jalon 1 est documentaire et le pipeline n'est pas encore codé ; "
         "le dépôt ne contient aucun jeu de test exécutable. Première mesure prévue au Jalon 2 : baseline "
         "Isolation Forest sur l'échantillon HDFS."],
        ["9. Lien vers le code (commit)",
         "Commit de référence du modèle commun : fb722f4 (Initial commit). Les livrables du Jalon 1 "
         "(docs/jalon1/) sont inclus dans les commits suivants de la branche main."],
        ["10. Tâches pour la semaine suivante",
         "Mettre en place l'environnement (docker compose, requirements.txt figé, .env). Télécharger HDFS v1 et "
         "préparer un échantillon de 100k à 500k lignes. Implémenter le parsing Spark + Drain3, la table events "
         "et les séquences par block_id. Produire un squelette de bout en bout pour la séance 3. Préparer la "
         "baseline Isolation Forest sur les compteurs par bloc. Ajouter une ligne dans eval/runs_log.csv dès la "
         "première mesure."],
        ["11. Remarques / validation",
         "Jalon 1 conforme au cahier des charges 15 : jeu choisi et pipeline dessiné. Données publiques (Loghub, "
         "licence recherche/académique), aucune donnée personnelle, coût nul. Prochaine étape : Jalon 2 (séance 4), "
         "MVP avec pipeline Spark et baseline fonctionnels."],
    ],
    widths=[3.5, 13.5],
)

# ============================ 5. PROCHAINES ETAPES ============================
h("5. Prochaines étapes", 1)
bullets([
    "Sprint 2 (23–28 novembre) : environnement docker compose + .env, téléchargement de HDFS v1 et échantillon "
    "100k–500k lignes, parsing Spark + Drain3, table events et séquences par block_id.",
    "Séance 3 : squelette de bout en bout démontré (lecture → séquences), baseline Isolation Forest en préparation.",
    "Jalon 2 (séance 4, 7–12 décembre) : MVP démontré en direct — pipeline Spark et baseline fonctionnels ; "
    "première ligne dans eval/runs_log.csv.",
    "Ensuite : modèle séquentiel profond, agent d'explication lecture seule + vérificateur de citations, "
    "campagne de mesures A1–A4, rapport final.",
])
p("Aucun blocage technique actuel. Les risques identifiés (volume de données, hallucination de l'agent, "
  "fuite entraînement/test) disposent de parades dans la note de cadrage : échantillonnage, citations "
  "vérifiées automatiquement et découpage chronologique strict.")

doc.save(DOCX)
print("DOCX:", DOCX, os.path.getsize(DOCX), "octets")
