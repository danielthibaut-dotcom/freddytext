
from __future__ import annotations
import re
import unicodedata


def clean_text(raw: str) -> tuple[str, list[str]]:
    warnings: list[str] = []
    if not raw:
        warnings.append("empty_raw_text")
        return "", warnings
    text = unicodedata.normalize("NFC", raw)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\ufeff", "")
    # De-hyphenate line breaks in German/English words.
    text = re.sub(r"([A-Za-zÄÖÜäöüß])-\n([A-Za-zÄÖÜäöüß])", r"\1\2", text)
    # Remove likely page-number-only lines.
    lines = []
    removed_page_lines = 0
    for line in text.split("\n"):
        stripped = line.strip()
        if re.fullmatch(r"(?:Seite\s*)?\d{1,4}", stripped, flags=re.I):
            removed_page_lines += 1
            continue
        lines.append(line)
    text = "\n".join(lines)
    if removed_page_lines:
        warnings.append(f"removed_page_number_lines:{removed_page_lines}")
    # Collapse excessive horizontal whitespace, keep paragraph breaks.
    text = re.sub(r"[\t \u00a0]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()
    if len(text) < max(20, len(raw) * 0.05):
        warnings.append("clean_text_much_shorter_than_raw_check_extraction")
    return text, warnings
