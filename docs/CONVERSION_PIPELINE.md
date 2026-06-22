# FREDDYtext Conversion Pipeline

```text
INPUT_HIER_REIN
→ Source Ingest Layer
→ raw_text.txt
→ Text Cleaning Layer
→ clean_text.txt
→ Chunking Engine
→ chunks.jsonl
→ Extraction Layer
→ simple_entities.csv
→ simple_claims.csv
→ causal_candidates.csv
→ evidence_cards.jsonl
→ FREDDY Graph Export
→ freddy_import_nodes.csv / freddy_import_edges.csv
→ OLLAMA Prep
→ ollama_chunks.jsonl / ollama_context_cards.jsonl
```

## Unterstützte Formate

- `.txt`
- `.md` / `.markdown`
- `.csv`
- `.json`
- `.jsonl`
- `.html` / `.htm`
- `.docx`
- `.pdf` mit optionalem `pypdf` oder `PyPDF2`
- `.epub`

## PDF-Hinweis

PDF-Text wird nur dann zuverlässig extrahiert, wenn der PDF-Text wirklich eingebettet ist. Gescannte PDFs brauchen später ein OCR-Modul. OCR ist bewusst nicht Teil von v0.1.
