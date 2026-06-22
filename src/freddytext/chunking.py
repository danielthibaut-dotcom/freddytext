
from __future__ import annotations
import re
from dataclasses import dataclass


@dataclass
class Chunk:
    source_id: str
    chunk_id: str
    chunk_index: int
    text: str
    language: str
    char_start: int
    char_end: int
    approx_tokens: int
    heading_context: str = ""


def detect_language(text: str) -> str:
    sample = text[:4000].lower()
    de_hits = sum(sample.count(w) for w in [" der ", " die ", " das ", " und ", " nicht ", " durch ", " weil ", " musikal"])
    en_hits = sum(sample.count(w) for w in [" the ", " and ", " not ", " through ", " because ", " musical", " music"])
    if "ä" in sample or "ö" in sample or "ü" in sample or "ß" in sample:
        de_hits += 3
    if de_hits > en_hits:
        return "de"
    if en_hits > de_hits:
        return "en"
    return "unknown"


def _split_paragraphs(text: str) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if len(paras) <= 1:
        paras = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    return paras


def make_chunks(text: str, source_id: str, chunk_size: int = 1800, overlap: int = 150) -> list[dict]:
    lang = detect_language(text)
    paras = _split_paragraphs(text)
    chunks: list[Chunk] = []
    current: list[str] = []
    cursor = 0
    chunk_start = 0
    heading = ""

    for para in paras:
        if len(para) <= 120 and re.match(r"^(#{1,6}\s+)?[A-ZÄÖÜ0-9].*", para) and not para.endswith("."):
            heading = para.strip("# ")[:160]
        candidate = ("\n\n".join(current + [para])).strip()
        if current and len(candidate) > chunk_size:
            chunk_text = "\n\n".join(current).strip()
            found = text.find(chunk_text, cursor)
            if found < 0:
                found = cursor
            idx = len(chunks) + 1
            chunks.append(Chunk(source_id, f"{source_id}_CHUNK_{idx:05d}", idx, chunk_text, lang, found, found + len(chunk_text), max(1, len(chunk_text)//4), heading))
            cursor = max(found + len(chunk_text) - overlap, 0)
            tail = chunk_text[-overlap:] if overlap and len(chunk_text) > overlap else ""
            current = ([tail] if tail else []) + [para]
        else:
            if not current:
                loc = text.find(para, cursor)
                chunk_start = loc if loc >= 0 else cursor
            current.append(para)

    if current:
        chunk_text = "\n\n".join(current).strip()
        found = text.find(chunk_text, cursor)
        if found < 0:
            found = cursor
        idx = len(chunks) + 1
        chunks.append(Chunk(source_id, f"{source_id}_CHUNK_{idx:05d}", idx, chunk_text, lang, found, found + len(chunk_text), max(1, len(chunk_text)//4), heading))

    return [c.__dict__ for c in chunks]
