
from pathlib import Path
import json
import tempfile
from freddytext.processor import process_file
from freddytext.batch import process_batch


def test_single_markdown_export(tmp_path: Path):
    src = tmp_path / "sample.md"
    src.write_text("# Test\n\nIndustrialisierung veränderte den Instrumentenbau, weil neue Materialien und Maschinen präzisere Fertigung ermöglichten. Dadurch änderte sich der Orchesterklang.", encoding="utf-8")
    out = tmp_path / "out"
    manifest = process_file(src, out, source_id="TEXT_TEST")
    assert (out / "raw_text.txt").exists()
    assert (out / "clean_text.txt").exists()
    assert (out / "chunks.jsonl").exists()
    assert (out / "simple_claims.csv").exists()
    assert manifest["counts"]["chunks_total"] >= 1
    assert manifest["counts"]["claims_total"] >= 1


def test_batch_export(tmp_path: Path):
    inp = tmp_path / "INPUT_HIER_REIN"
    inp.mkdir()
    (inp / "a.txt").write_text("Musik verändert Wahrnehmung, weil Rhythmus körperliche Erwartung strukturiert.", encoding="utf-8")
    (inp / "b.md").write_text("Notation ermöglicht Speicherung musikalischer Ideen und beeinflusst Aufführungspraxis.", encoding="utf-8")
    out = tmp_path / "OUTPUT_TEXT_HIER"
    report = process_batch(inp, out)
    assert report["files_found"] == 2
    assert report["files_ok"] == 2
    assert (out / "batch_report.csv").exists()
    assert (out / "batch_summary.md").exists()
