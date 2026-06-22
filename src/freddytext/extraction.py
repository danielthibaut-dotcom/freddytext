
from __future__ import annotations
import re
from collections import Counter, defaultdict

DOMAIN_KEYWORDS = {
    "SOCIO_CULTURAL": ["gesellschaft", "kultur", "klasse", "ritual", "religion", "migration", "urban", "community", "sozial"],
    "PHYSIOLOGICAL_BIOLOGICAL": ["körper", "atem", "stimme", "gehör", "nerv", "physiolog", "bewegung", "motorik"],
    "TECHNICAL_ECOLOGICAL": ["technik", "industrie", "metall", "instrument", "aufnahme", "mikrofon", "studio", "maschinen", "material"],
    "EMOTIONAL_PSYCHOACOUSTIC": ["emotion", "wahrnehm", "psychoakust", "spannung", "lautstärke", "klangfarbe", "affekt"],
    "NOTATION_STORAGE": ["notation", "schrift", "partitur", "speicher", "archiv", "druck", "midi"],
    "MEDIA_TECHNOLOGY": ["radio", "streaming", "medium", "medien", "film", "platte", "grammophon", "internet"],
    "PERFORMANCE_PRACTICE": ["aufführung", "performance", "interpretation", "probe", "ensemble", "dirigent", "spielweise"],
    "ECONOMY_MARKET": ["markt", "verkauf", "industrie", "copyright", "label", "verlag", "geld", "ökonomie"],
    "POLITICS_POWER": ["politik", "macht", "staat", "zensur", "krieg", "nation", "propaganda"],
    "ROOM_ACOUSTICS": ["raum", "akustik", "saal", "kirche", "hall", "echo", "resonanz"],
}

CAUSAL_CUES = [
    "weil", "dadurch", "daher", "deshalb", "führt", "führten", "führt zu", "ermöglicht", "ermöglichte",
    "verändert", "veränderte", "beeinflusst", "beeinflusste", "aufgrund", "infolge", "ursache", "wirkung",
    "because", "therefore", "thus", "leads to", "led to", "enables", "enabled", "influences", "due to", "as a result"
]

ENTITY_STOPWORDS = {"Der", "Die", "Das", "Und", "Eine", "Einer", "Ein", "Mit", "Für", "Von", "Im", "In", "Am", "Auf", "This", "The", "And"}


def split_sentences(text: str) -> list[str]:
    # Conservative splitter, keeps abbreviations imperfect but useful for v0.1.
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9])", text.replace("\n", " "))
    return [p.strip() for p in parts if len(p.strip()) > 30]


def classify_domain(text: str) -> str:
    low = text.lower()
    scores = {domain: sum(low.count(k) for k in kws) for domain, kws in DOMAIN_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "UNMAPPED"


def extract_entities(chunks: list[dict]) -> list[dict]:
    counter = Counter()
    examples = {}
    patterns = [
        r"\b[A-ZÄÖÜ][A-Za-zÄÖÜäöüß]+(?:\s+[A-ZÄÖÜ][A-Za-zÄÖÜäöüß]+){0,4}\b",
        r"\b(?:MIDI|FREDDY|ASCII|Jazz|Rock|Blues|Hip-Hop|Barock|Romantik|Klassik|Industrialisierung|Notation|Psychoakustik)\b"
    ]
    for ch in chunks:
        text = ch["text"]
        for pat in patterns:
            for m in re.finditer(pat, text):
                ent = m.group(0).strip()
                if ent in ENTITY_STOPWORDS or len(ent) < 3:
                    continue
                counter[ent] += 1
                examples.setdefault(ent, ch["chunk_id"])
    rows = []
    for i, (ent, freq) in enumerate(counter.most_common(300), 1):
        etype = "domain_term" if ent.isupper() or ent.lower() in {"jazz", "rock", "blues", "midi", "ascii"} else "named_or_key_phrase"
        rows.append({"entity_id": f"ENTITY_{i:05d}", "entity_text": ent, "entity_type": etype, "frequency": freq, "first_chunk_id": examples.get(ent, "")})
    return rows


def extract_claims(chunks: list[dict]) -> list[dict]:
    rows = []
    idx = 1
    for ch in chunks:
        for sent in split_sentences(ch["text"]):
            low = sent.lower()
            has_causal = any(cue in low for cue in CAUSAL_CUES)
            has_music = any(term in low for term in ["musik", "musical", "klang", "rhythm", "harmon", "instrument", "ton", "sound", "melod"])
            if has_causal or (has_music and len(sent) > 80):
                rows.append({
                    "claim_id": f"CLAIM_{idx:05d}",
                    "source_chunk_id": ch["chunk_id"],
                    "claim_text": sent[:1200],
                    "claim_type": "causal_candidate" if has_causal else "music_descriptive_candidate",
                    "domain": classify_domain(sent),
                    "confidence": "medium" if has_causal else "low",
                    "language": ch.get("language", "unknown")
                })
                idx += 1
    return rows


def extract_causal_candidates(claims: list[dict]) -> list[dict]:
    rows = []
    idx = 1
    for cl in claims:
        text = cl["claim_text"]
        low = text.lower()
        if cl["claim_type"] != "causal_candidate":
            continue
        cause = ""
        process = ""
        effect = ""
        # Rule patterns: X führte zu Y; Aufgrund X, Y; X ermöglicht Y.
        m = re.search(r"(.{10,220}?)\s+(?:führt(?:e|en)? zu|led to|leads to|ermöglicht(?:e)?|enabled|enables|verändert(?:e)?|beeinflusst(?:e)?)\s+(.{10,260})", text, flags=re.I)
        if m:
            cause = m.group(1).strip(" ,.;:-")[-220:]
            effect = m.group(2).strip(" ,.;:-")[:260]
            process = "linguistic_causal_relation"
        else:
            m = re.search(r"(?:aufgrund|infolge|due to|because of)\s+(.{10,200}?),?\s+(.{10,260})", text, flags=re.I)
            if m:
                cause = m.group(1).strip(" ,.;:-")[:220]
                effect = m.group(2).strip(" ,.;:-")[:260]
                process = "prepositional_causal_relation"
        if not cause and any(cue in low for cue in CAUSAL_CUES):
            cause = "UNRESOLVED_CAUSE_FROM_CLAIM"
            process = "requires_human_review"
            effect = text[:260]
        rows.append({
            "causal_id": f"CAUSAL_{idx:05d}",
            "claim_id": cl["claim_id"],
            "source_chunk_id": cl["source_chunk_id"],
            "cause": cause,
            "process": process,
            "musical_effect": effect,
            "mediating_variables": "[]",
            "domain": cl["domain"],
            "confidence_score": "0.55" if process != "requires_human_review" else "0.30",
            "review_status": "needs_human_review"
        })
        idx += 1
    return rows


def build_evidence_cards(claims: list[dict], chunks: list[dict]) -> list[dict]:
    chunk_map = {c["chunk_id"]: c for c in chunks}
    rows = []
    for i, cl in enumerate(claims, 1):
        chunk = chunk_map.get(cl["source_chunk_id"], {})
        rows.append({
            "evidence_id": f"EVID_{i:05d}",
            "source_chunk_id": cl["source_chunk_id"],
            "supports_claim_id": cl["claim_id"],
            "evidence_type": "source_text_chunk",
            "quote_short": cl["claim_text"][:300],
            "reliability": "unknown_requires_source_review",
            "analysis_risk": "rule_based_extraction_context_loss_possible",
            "char_start": chunk.get("char_start", ""),
            "char_end": chunk.get("char_end", "")
        })
    return rows


def build_graph_exports(source_id: str, chunks: list[dict], entities: list[dict], claims: list[dict], causal: list[dict]) -> tuple[list[dict], list[dict]]:
    nodes = [{"node_id": source_id, "node_type": "source", "label": source_id, "properties_json": "{}"}]
    edges = []
    for ch in chunks:
        nodes.append({"node_id": ch["chunk_id"], "node_type": "chunk", "label": ch["chunk_id"], "properties_json": "{}"})
        edges.append({"edge_id": f"EDGE_{len(edges)+1:05d}", "source": source_id, "target": ch["chunk_id"], "edge_type": "HAS_CHUNK", "properties_json": "{}"})
    for ent in entities:
        nodes.append({"node_id": ent["entity_id"], "node_type": "entity", "label": ent["entity_text"], "properties_json": "{}"})
    for cl in claims:
        nodes.append({"node_id": cl["claim_id"], "node_type": "claim", "label": cl["claim_text"][:120], "properties_json": "{}"})
        edges.append({"edge_id": f"EDGE_{len(edges)+1:05d}", "source": cl["source_chunk_id"], "target": cl["claim_id"], "edge_type": "SUPPORTS_CLAIM", "properties_json": "{}"})
    for ca in causal:
        nodes.append({"node_id": ca["causal_id"], "node_type": "causal_candidate", "label": ca["cause"][:60] + " -> " + ca["musical_effect"][:60], "properties_json": "{}"})
        edges.append({"edge_id": f"EDGE_{len(edges)+1:05d}", "source": ca["claim_id"], "target": ca["causal_id"], "edge_type": "HAS_CAUSAL_CANDIDATE", "properties_json": "{}"})
    return nodes, edges
