# FREDDY Module Register Entry

```yaml
module_id: FREDDY.TEXT.INGEST.TEXT_BRIDGE.v0_1
module_name: FREDDYtext
status: ACTIVE
category: text_ingest_bridge
purpose: Convert text sources into FREDDY-compatible raw text, clean text, chunks, claims, causal candidates, evidence cards, graph exports and OLLAMA-ready retrieval files.
inputs:
  - txt
  - md
  - csv
  - json
  - jsonl
  - html
  - docx
  - pdf
  - epub
outputs:
  - raw_text.txt
  - clean_text.txt
  - chunks.jsonl
  - simple_entities.csv
  - simple_claims.csv
  - causal_candidates.csv
  - evidence_cards.jsonl
  - freddy_import_nodes.csv
  - freddy_import_edges.csv
  - ollama_chunks.jsonl
  - ollama_context_cards.jsonl
  - freddy_text_manifest.json
governance:
  truth_layer: FREDDY database
  llm_role: retrieval_and_explanation
  review_required: true
```
