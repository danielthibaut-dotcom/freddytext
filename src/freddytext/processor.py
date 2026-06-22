
from __future__ import annotations
from pathlib import Path
import json
from .utils import sha256_file, now_utc_iso, write_json, write_csv, write_jsonl
from .ingest import extract_text
from .cleaning import clean_text
from .chunking import make_chunks
from .extraction import extract_entities, extract_claims, extract_causal_candidates, build_evidence_cards, build_graph_exports


def process_file(source_path: Path, out_dir: Path, source_id: str | None = None, chunk_size: int = 1800, overlap: int = 150) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    source_id = source_id or f"TEXT_{source_path.stem}"
    warnings: list[str] = []

    ingest = extract_text(source_path)
    warnings.extend(ingest.warnings)
    raw = ingest.raw_text
    cleaned, clean_warnings = clean_text(raw)
    warnings.extend(clean_warnings)
    chunks = make_chunks(cleaned, source_id=source_id, chunk_size=chunk_size, overlap=overlap) if cleaned else []
    entities = extract_entities(chunks)
    claims = extract_claims(chunks)
    causal = extract_causal_candidates(claims)
    evidence = build_evidence_cards(claims, chunks)
    nodes, edges = build_graph_exports(source_id, chunks, entities, claims, causal)

    # Core outputs
    (out_dir / "raw_text.txt").write_text(raw, encoding="utf-8")
    (out_dir / "clean_text.txt").write_text(cleaned, encoding="utf-8")
    write_jsonl(out_dir / "chunks.jsonl", chunks)
    write_csv(out_dir / "simple_entities.csv", ["entity_id","entity_text","entity_type","frequency","first_chunk_id"], entities)
    write_csv(out_dir / "simple_claims.csv", ["claim_id","source_chunk_id","claim_text","claim_type","domain","confidence","language"], claims)
    write_csv(out_dir / "causal_candidates.csv", ["causal_id","claim_id","source_chunk_id","cause","process","musical_effect","mediating_variables","domain","confidence_score","review_status"], causal)
    write_jsonl(out_dir / "evidence_cards.jsonl", evidence)
    write_csv(out_dir / "freddy_import_nodes.csv", ["node_id","node_type","label","properties_json"], nodes)
    write_csv(out_dir / "freddy_import_edges.csv", ["edge_id","source","target","edge_type","properties_json"], edges)

    # OLLAMA-ready exports; FREDDY DB remains source of truth.
    ollama_chunks = [{
        "id": c["chunk_id"],
        "source_id": source_id,
        "text": c["text"],
        "metadata": {"language": c["language"], "char_start": c["char_start"], "char_end": c["char_end"], "heading_context": c.get("heading_context", "")}
    } for c in chunks]
    write_jsonl(out_dir / "ollama_chunks.jsonl", ollama_chunks)
    ollama_cards = [{
        "id": e["evidence_id"],
        "kind": "evidence_card",
        "claim_id": e["supports_claim_id"],
        "text": e["quote_short"],
        "metadata": {"source_chunk_id": e["source_chunk_id"], "risk": e["analysis_risk"]}
    } for e in evidence]
    write_jsonl(out_dir / "ollama_context_cards.jsonl", ollama_cards)
    write_json(out_dir / "ollama_retrieval_index.json", {
        "source_id": source_id,
        "chunks_file": "ollama_chunks.jsonl",
        "context_cards_file": "ollama_context_cards.jsonl",
        "chunk_count": len(chunks),
        "claim_count": len(claims),
        "note": "OLLAMA uses these files for local retrieval. FREDDY database remains the truth layer."
    })

    manifest = {
        "module": "FREDDYtext",
        "module_id": "FREDDY.TEXT.INGEST.TEXT_BRIDGE.v0_1",
        "schema_version": "0.1",
        "exported_at_utc": now_utc_iso(),
        "source": {
            "path": str(source_path),
            "filename": source_path.name,
            "sha256": sha256_file(source_path),
            "size_bytes": source_path.stat().st_size,
            "extension": source_path.suffix.lower()
        },
        "ingest": {
            "extraction_method": ingest.extraction_method,
            "raw_chars": len(raw),
            "clean_chars": len(cleaned)
        },
        "counts": {
            "chunks_total": len(chunks),
            "entities_total": len(entities),
            "claims_total": len(claims),
            "causal_candidates_total": len(causal),
            "evidence_cards_total": len(evidence),
            "graph_nodes_total": len(nodes),
            "graph_edges_total": len(edges)
        },
        "warnings": warnings,
        "outputs": [
            "raw_text.txt", "clean_text.txt", "chunks.jsonl", "simple_entities.csv", "simple_claims.csv", "causal_candidates.csv", "evidence_cards.jsonl", "freddy_import_nodes.csv", "freddy_import_edges.csv", "ollama_chunks.jsonl", "ollama_context_cards.jsonl", "ollama_retrieval_index.json", "analysis_summary.md"
        ]
    }
    write_json(out_dir / "freddy_text_manifest.json", manifest)

    summary = f"""# FREDDYtext – Analysezusammenfassung\n\n## Quelle\n\n- Datei: `{source_path.name}`\n- SHA-256: `{manifest['source']['sha256']}`\n- Extraktion: `{ingest.extraction_method}`\n\n## Textumfang\n\n- Rohtext-Zeichen: `{len(raw)}`\n- Bereinigter Text-Zeichen: `{len(cleaned)}`\n- Chunks: `{len(chunks)}`\n\n## Extraktion\n\n- Entities: `{len(entities)}`\n- Claims: `{len(claims)}`\n- Causal Candidates: `{len(causal)}`\n- Evidence Cards: `{len(evidence)}`\n- Graph Nodes: `{len(nodes)}`\n- Graph Edges: `{len(edges)}`\n\n## Warnungen\n\n{chr(10).join('- ' + w for w in warnings) if warnings else '- Keine Warnungen.'}\n\n## FREDDY-Hinweis\n\nDiese Quelle ist bereit für den nächsten FREDDY-Schritt:\n\n```text\nchunks.jsonl / simple_claims.csv / causal_candidates.csv\n→ Music Knowledge Evidence Layer\n→ FREDDY Semantic Ontology\n→ OLLAMA local retrieval preparation\n```\n"""
    (out_dir / "analysis_summary.md").write_text(summary, encoding="utf-8")
    return manifest
