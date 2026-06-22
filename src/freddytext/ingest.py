
from __future__ import annotations
from pathlib import Path
import html
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from dataclasses import dataclass, field


@dataclass
class IngestResult:
    raw_text: str
    extraction_method: str
    warnings: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class _HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in {"script", "style", "noscript"}:
            self.skip_depth += 1
        if tag in {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in {"script", "style", "noscript"} and self.skip_depth:
            self.skip_depth -= 1
        if tag in {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.skip_depth == 0:
            t = data.strip()
            if t:
                self.parts.append(t + " ")

    def text(self):
        return "".join(self.parts)


def _read_text_file(path: Path) -> tuple[str, list[str]]:
    warnings = []
    for enc in ["utf-8-sig", "utf-8", "cp1252", "latin-1"]:
        try:
            return path.read_text(encoding=enc), warnings
        except UnicodeDecodeError:
            continue
    warnings.append("encoding_fallback_replace")
    return path.read_text(encoding="utf-8", errors="replace"), warnings


def _extract_html(raw: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(raw)
    return html.unescape(parser.text())


def _extract_docx(path: Path) -> tuple[str, list[str]]:
    warnings = []
    try:
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.startswith("word/") and n.endswith(".xml")]
            if "word/document.xml" in names:
                names.remove("word/document.xml")
                names.insert(0, "word/document.xml")
            parts = []
            ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            for n in names[:12]:
                if not ("document.xml" in n or "footnotes.xml" in n or "endnotes.xml" in n):
                    continue
                root = ET.fromstring(z.read(n))
                for p in root.findall(".//w:p", ns):
                    texts = [t.text or "" for t in p.findall(".//w:t", ns)]
                    if texts:
                        parts.append("".join(texts))
            return "\n\n".join(parts), warnings
    except Exception as e:
        warnings.append(f"docx_extract_failed:{type(e).__name__}:{e}")
        return "", warnings


def _extract_pdf(path: Path) -> tuple[str, list[str]]:
    warnings = []
    # Prefer pypdf, fall back to PyPDF2, otherwise leave clear warning.
    try:
        try:
            from pypdf import PdfReader  # type: ignore
        except Exception:
            from PyPDF2 import PdfReader  # type: ignore
        reader = PdfReader(str(path))
        pages = []
        for i, page in enumerate(reader.pages):
            try:
                pages.append(page.extract_text() or "")
            except Exception as e:
                warnings.append(f"pdf_page_extract_failed:{i+1}:{type(e).__name__}")
                pages.append("")
        return "\n\n".join(pages), warnings
    except Exception as e:
        warnings.append("pdf_text_extraction_requires_optional_dependency_pypdf_or_PyPDF2")
        warnings.append(f"pdf_extract_failed:{type(e).__name__}:{e}")
        return "", warnings


def _extract_epub(path: Path) -> tuple[str, list[str]]:
    warnings = []
    try:
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.lower().endswith((".xhtml", ".html", ".htm"))]
            parts = []
            for n in sorted(names):
                try:
                    data = z.read(n)
                    text = data.decode("utf-8", errors="replace")
                    parts.append(_extract_html(text))
                except Exception as e:
                    warnings.append(f"epub_item_extract_failed:{n}:{type(e).__name__}")
            return "\n\n".join(parts), warnings
    except Exception as e:
        warnings.append(f"epub_extract_failed:{type(e).__name__}:{e}")
        return "", warnings


def extract_text(path: Path) -> IngestResult:
    suffix = path.suffix.lower()
    metadata = {"extension": suffix, "filename": path.name}
    warnings: list[str] = []

    if suffix in {".txt", ".md", ".markdown", ".csv", ".json", ".jsonl"}:
        text, w = _read_text_file(path)
        warnings.extend(w)
        method = "plain_text_decode"
        # Pretty print json if possible, but preserve raw file text.
        return IngestResult(text, method, warnings, metadata)

    if suffix in {".html", ".htm"}:
        raw, w = _read_text_file(path)
        warnings.extend(w)
        return IngestResult(_extract_html(raw), "html_parser_stdlib", warnings, metadata)

    if suffix == ".docx":
        text, w = _extract_docx(path)
        warnings.extend(w)
        return IngestResult(text, "docx_zip_xml_extractor", warnings, metadata)

    if suffix == ".pdf":
        text, w = _extract_pdf(path)
        warnings.extend(w)
        return IngestResult(text, "pdf_text_extractor_optional", warnings, metadata)

    if suffix == ".epub":
        text, w = _extract_epub(path)
        warnings.extend(w)
        return IngestResult(text, "epub_zip_html_extractor", warnings, metadata)

    warnings.append(f"unsupported_extension:{suffix}")
    return IngestResult("", "unsupported", warnings, metadata)
