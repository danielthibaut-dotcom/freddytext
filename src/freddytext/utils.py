
from __future__ import annotations
from pathlib import Path
import hashlib
import re
import json
from datetime import datetime, timezone

SUPPORTED_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".json", ".jsonl",
    ".html", ".htm", ".docx", ".pdf", ".epub"
}


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_slug(name: str, max_len: int = 70) -> str:
    stem = Path(name).stem if Path(name).suffix else name
    stem = stem.strip().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("Ä", "Ae").replace("Ö", "Oe").replace("Ü", "Ue").replace("ß", "ss")
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem)
    stem = re.sub(r"_+", "_", stem).strip("._-")
    return (stem or "source")[:max_len]


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def iter_source_files(input_dir: Path, recursive: bool = True):
    pattern = "**/*" if recursive else "*"
    for p in sorted(input_dir.glob(pattern)):
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS:
            yield p


def csv_escape(value) -> str:
    if value is None:
        value = ""
    value = str(value)
    if any(ch in value for ch in [",", "\n", "\r", '"']):
        value = '"' + value.replace('"', '""') + '"'
    return value


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [",".join(fieldnames)]
    for row in rows:
        lines.append(",".join(csv_escape(row.get(k, "")) for k in fieldnames))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
