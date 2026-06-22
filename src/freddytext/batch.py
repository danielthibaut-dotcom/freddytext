
from __future__ import annotations
from pathlib import Path
import json
from .utils import iter_source_files, safe_slug, write_csv, write_json, now_utc_iso
from .processor import process_file


def process_batch(input_dir: Path, output_dir: Path, recursive: bool = True, chunk_size: int = 1800, overlap: int = 150) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    source_files = list(iter_source_files(input_dir, recursive=recursive))
    rows = []
    manifests = []
    for i, src in enumerate(source_files, 1):
        slug = safe_slug(src.name)
        folder = output_dir / f"{i:04d}_{slug}"
        source_id = f"TEXT_{i:05d}"
        status = "ok"
        error = ""
        try:
            manifest = process_file(src, folder, source_id=source_id, chunk_size=chunk_size, overlap=overlap)
            manifests.append(manifest)
            counts = manifest["counts"]
            rows.append({
                "index": i,
                "status": status,
                "source_file": str(src),
                "output_folder": str(folder),
                "sha256": manifest["source"]["sha256"],
                "raw_chars": manifest["ingest"]["raw_chars"],
                "clean_chars": manifest["ingest"]["clean_chars"],
                "chunks_total": counts["chunks_total"],
                "entities_total": counts["entities_total"],
                "claims_total": counts["claims_total"],
                "causal_candidates_total": counts["causal_candidates_total"],
                "warnings_count": len(manifest.get("warnings", [])),
                "error": ""
            })
        except Exception as e:
            status = "error"
            error = f"{type(e).__name__}: {e}"
            rows.append({
                "index": i,
                "status": status,
                "source_file": str(src),
                "output_folder": str(folder),
                "sha256": "",
                "raw_chars": "",
                "clean_chars": "",
                "chunks_total": "",
                "entities_total": "",
                "claims_total": "",
                "causal_candidates_total": "",
                "warnings_count": "",
                "error": error
            })
    fields = ["index","status","source_file","output_folder","sha256","raw_chars","clean_chars","chunks_total","entities_total","claims_total","causal_candidates_total","warnings_count","error"]
    write_csv(output_dir / "batch_report.csv", fields, rows)
    report = {
        "module": "FREDDYtext",
        "schema_version": "0.1",
        "exported_at_utc": now_utc_iso(),
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "recursive": recursive,
        "files_found": len(source_files),
        "files_ok": sum(1 for r in rows if r["status"] == "ok"),
        "files_error": sum(1 for r in rows if r["status"] == "error"),
        "rows": rows
    }
    write_json(output_dir / "batch_report.json", report)
    summary = f"""# FREDDYtext Batch Summary\n\n- Exportiert am UTC: `{report['exported_at_utc']}`\n- Eingabeordner: `{input_dir}`\n- Ausgabeordner: `{output_dir}`\n- Gefundene Dateien: `{report['files_found']}`\n- Erfolgreich: `{report['files_ok']}`\n- Fehler: `{report['files_error']}`\n\n## Dateien\n\n"""
    for r in rows:
        summary += f"- `{r['status']}` – `{Path(r['source_file']).name}` → `{Path(r['output_folder']).name}`\n"
    (output_dir / "batch_summary.md").write_text(summary, encoding="utf-8")
    return report
