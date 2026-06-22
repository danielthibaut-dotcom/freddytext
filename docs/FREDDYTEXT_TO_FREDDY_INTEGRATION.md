# Integration in FREDDY

FREDDYtext liefert Daten für folgende FREDDY-Schichten:

- Source Registry
- Evidence Layer
- Claim Layer
- Cause → Process → Musical Effect Layer
- FREDDY Semantic Music Ontology
- Knowledge Graph Import
- Local OLLAMA Retrieval

## Zielknoten

- Source
- Chunk
- Entity
- Claim
- CausalCandidate
- EvidenceCard

## Zielkanten

- `HAS_CHUNK`
- `SUPPORTS_CLAIM`
- `HAS_CAUSAL_CANDIDATE`

## Governance

Alle automatischen Ergebnisse tragen `review_status = needs_human_review`, solange keine manuelle Qualitätssicherung erfolgt ist.
