# Notes — commandes, chemins, décisions, état git

## Chemins

| Élément | Chemin |
|---|---|
| Dépôt | `C:\Users\LENOVO\Desktop\2027_school\PFA\I5-B05` |
| Vault | `...\I5-B05\vault` (ce dossier) |
| PDF d'avancement | `...\I5-B05\docs\Avancement_Projet_PFA.pdf` |
| Sujet (PDF) | `C:\Users\LENOVO\Downloads\I05_Anomalies_logs_Spark_agent_explication (1).pdf` |
| DOCX collègue (lecture seule) | `C:\Users\LENOVO\Downloads\Jalon1_Ma_partie_infrastructure_evaluation.docx` |
| Logo EMSI | `C:\Users\LENOVO\Desktop\rapport_pfa_overleaf\images\logo_emsi.png` |

## État git (constaté le 23 nov. 2026)

- Branche `main` : `d2a0751` (« first commit », modif README, 22 nov. 19:51) → `1eba8f0` (« docs: jalon 1… ») → `fb722f4` (Initial commit).
- **Remote `origin/main` = `d2a0751`** (`git ls-remote`) : tout est poussé, `git status` = *up to date*, working tree clean.
- ⚠️ Constat vs info de départ : l'info « 1eba8f0 non poussé / remote fb722f4 » est **obsolète** — `d2a0751` a été poussé (push fait par l'utilisateur).
- Règle : **ne jamais pusher, ne committer que sur demande explicite.**

## Commandes utiles (PowerShell 5.1 — pas de `&&`)

```powershell
# Voir l'état
git log --oneline -5; git status; git ls-remote origin

# Vérif PDF
Get-Item docs\Avancement_Projet_PFA.pdf | Select-Object Length

# Régénérer le PDF (voir scripts plus bas)
python docs\gen_avancement.py
# puis export Word COM : ExportAsFixedFormat($pdf,17), try/finally $word.Quit()
```

## Génération du PDF d'avancement (reproductible)

1. `python-docx 1.2.0` génère `docs/Avancement_Projet_PFA.docx` (script `docs/gen_avancement.py`, page de garde avec logo EMSI).
2. Export PDF via Word COM (PowerShell) :
   ```powershell
   $word = New-Object -ComObject Word.Application; $word.Visible = $false
   try {
     $doc = $word.Documents.Open($docx); $doc.ExportAsFixedFormat($pdf, 17); $doc.Close($false)
   } finally { $word.Quit() }
   ```
   (17 = wdExportFormatPDF)
- Alternatives dispo : `pandoc 3.10.1` (md → docx), Word `C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE`.

## Décisions

- **Jalon 1 = documentaire** : aucune mesure cette semaine (champ 8 : « non mesuré »).
- Jeu : HDFS v1, plan B BGL. Dev sur échantillon 100k–500k, mesures sur volume complet (Colab/Kaggle si besoin).
- Agent d'explication strictement lecture seule ; citations obligatoires + vérificateur (anti-hallucination).
- Modèle de langage de l'agent : à définir dans `.env` (`LLM_PROVIDER=ollama`, `LLM_MODEL=`).
- Vault placé dans `vault/` à la racine du dépôt (cohérent, visible par Obsidian) ; PDF dans `docs/`.

## Outils installés sur cette machine

- Python + `python-docx 1.2.0`, `pandoc 3.10.1`, Word 2016 (COM), Git.
- Pas de skill « rapport » installé ; pas de logo EMSI dans le dépôt (fichier externe cité plus haut).
