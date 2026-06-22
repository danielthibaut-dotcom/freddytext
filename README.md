# FREDDYtext v0.1 – Text Ingest Bridge

FREDDYtext macht Textquellen für FREDDY greifbar.

Es wandelt `.txt`, `.md`, `.csv`, `.json`, `.jsonl`, `.html`, `.docx`, `.pdf` und `.epub`
in FREDDY-kompatible ASCII-/CSV-/JSONL-Strukturen um.

## Installation

```powershell
pip install -e .
```

Danach steht `freddytext` als Kommando zur Verfügung:

```powershell
freddytext --batch INPUT_HIER_REIN -o OUTPUT_TEXT_HIER --recursive
```

Für bessere PDF-Extraktion (optional):

```powershell
pip install pypdf
```

## Einfachster Windows-Start (ohne Installation)

1. Dateien in `INPUT_HIER_REIN` legen.
2. `START_FREDDYTEXT_BATCH.bat` doppelklicken.
3. Ergebnisse in `OUTPUT_TEXT_HIER` öffnen.

## PowerShell-Start (ohne Installation)

```powershell
$env:PYTHONPATH=".\src"; py -m freddytext.cli --batch ".\INPUT_HIER_REIN" -o ".\OUTPUT_TEXT_HIER" --recursive
```

Falls `py` nicht funktioniert:

```powershell
$env:PYTHONPATH=".\src"; python -m freddytext.cli --batch ".\INPUT_HIER_REIN" -o ".\OUTPUT_TEXT_HIER" --recursive
```

## Einzeldatei

```powershell
$env:PYTHONPATH=".\src"; py -m freddytext.cli ".\examples\sample_freddy_text.md" -o ".\OUTPUT_TEXT_HIER\sample_test"
```

## Tests ausführen

```powershell
pip install pytest
pytest
```

## Ausgabe pro Quelle

```text
raw_text.txt
clean_text.txt
chunks.jsonl
simple_entities.csv
simple_claims.csv
causal_candidates.csv
evidence_cards.jsonl
freddy_import_nodes.csv
freddy_import_edges.csv
ollama_chunks.jsonl
ollama_context_cards.jsonl
ollama_retrieval_index.json
freddy_text_manifest.json
analysis_summary.md
```

## Grundprinzip

```text
PDF / TXT / MD / DOCX / HTML / EPUB / JSON / CSV
→ FREDDYtext
→ Rohtext
→ bereinigter Text
→ Chunks
→ Entities
→ Claims
→ Cause → Process → Musical Effect Candidates
→ Evidence Cards
→ FREDDY Graph Import
→ OLLAMA-Ready Local Retrieval
```

> **Wichtig:** FREDDYtext ist v0.1 bewusst regelbasiert. Claims und Kausalkandidaten
> sind Kandidaten, keine wissenschaftlich endgültigen Aussagen.
