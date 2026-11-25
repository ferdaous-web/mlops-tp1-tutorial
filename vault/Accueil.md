# Accueil — PFA I5-B05

**Projet :** Anomalies dans les logs Loghub avec Spark — Isolation Forest contre modèle séquentiel profond, et agent d'explication citant les lignes de log (sujet 15).
**École :** EMSI · Filière IA & Data · S9 2026/2027
**Encadrement :** Pr. Lalla Amina Charaf

## Navigation

- [[Avancement]] — ce qui est fait / en cours / bloqué
- [[Jalon1]] — résumé de la note de cadrage et de la fiche d'avancement
- [[Equipe]] — rôles
- [[Notes]] — commandes, chemins, décisions, état git

## Statut du projet

| Jalon | Date | Statut |
|---|---|---|
| Jalon 1 — cadrage documentaire | séance 2, 16–21 nov. 2026 | ✅ fait (note de cadrage + fiche) |
| Sprint 2 (auto) | 23–28 nov. 2026 | ⏳ environnement + données |
| Jalon 2 — MVP (pipeline Spark + baseline) | séance 4, 7–12 déc. 2026 | ⬜ à faire |

## Points clés

- Jeu : Loghub **HDFS v1** (~11,2 M lignes, ~575 k blocs, ~2,9 % anormaux) ; plan B **BGL** (4,7 M lignes).
- Baseline **Isolation Forest** vs **LSTM/transformeur** ; split chronologique 70/10/20 par bloc.
- Agent d'explication **lecture seule** + vérificateur de citations (anti-hallucination).
- Rien n'est mesuré au Jalon 1 (livrable documentaire) — première mesure au Jalon 2.

## Fichiers du dépôt

- `docs/jalon1/note_de_cadrage.md` — note de cadrage (~1057 mots)
- `docs/jalon1/fiche_avancement.md` — champs 5-11 du formulaire
- `docs/Avancement_Projet_PFA.pdf` — PDF d'avancement (généré)
- `eval/protocole.md`, `data/README.md`, `README.md`, `SPRINT.md`, `REGLES_DU_DEPOT.md`
