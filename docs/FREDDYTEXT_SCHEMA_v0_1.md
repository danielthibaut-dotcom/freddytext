# FREDDYtext Schema v0.1

## Manifest

`freddy_text_manifest.json` beschreibt Quelle, Hash, Extraktionsmethode, Counts, Warnungen und erzeugte Dateien.

## chunks.jsonl

Eine Zeile pro Chunk:

```json
{
  "source_id": "TEXT_00001",
  "chunk_id": "TEXT_00001_CHUNK_00001",
  "chunk_index": 1,
  "text": "...",
  "language": "de",
  "char_start": 0,
  "char_end": 1800,
  "approx_tokens": 450,
  "heading_context": "Kapitel"
}
```

## simple_claims.csv

Spalten:

```text
claim_id,source_chunk_id,claim_text,claim_type,domain,confidence,language
```

## causal_candidates.csv

Spalten:

```text
causal_id,claim_id,source_chunk_id,cause,process,musical_effect,mediating_variables,domain,confidence_score,review_status
```

## evidence_cards.jsonl

Eine Zeile pro Evidenzkarte:

```json
{
  "evidence_id": "EVID_00001",
  "source_chunk_id": "TEXT_00001_CHUNK_00001",
  "supports_claim_id": "CLAIM_00001",
  "evidence_type": "source_text_chunk",
  "quote_short": "...",
  "reliability": "unknown_requires_source_review",
  "analysis_risk": "rule_based_extraction_context_loss_possible"
}
```
