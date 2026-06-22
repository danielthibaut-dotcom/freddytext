
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import zipfile
from .processor import process_file
from .batch import process_batch
from .utils import safe_slug


def zip_folder(folder: Path, zip_path: Path):
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in folder.rglob("*"):
            if p.is_file() and p != zip_path:
                z.write(p, p.relative_to(folder))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="FREDDYtext v0.1 - Text Ingest Bridge for FREDDY")
    parser.add_argument("source", nargs="?", help="Single source file. If omitted, defaults to batch mode INPUT_HIER_REIN → OUTPUT_TEXT_HIER.")
    parser.add_argument("-o", "--output", default=None, help="Output folder.")
    parser.add_argument("--batch", default=None, help="Process all supported files in this folder.")
    parser.add_argument("--recursive", action="store_true", help="Recursive batch search.")
    parser.add_argument("--no-recursive", action="store_true", help="Disable recursive batch search.")
    parser.add_argument("--chunk-size", type=int, default=1800, help="Target chunk size in characters.")
    parser.add_argument("--overlap", type=int, default=150, help="Character overlap between chunks.")
    parser.add_argument("--zip", action="store_true", help="Also create a ZIP archive of the output folder.")
    args = parser.parse_args(argv)

    cwd = Path.cwd()
    recursive = True if args.recursive or not args.no_recursive else False

    if args.batch:
        input_dir = Path(args.batch)
        output_dir = Path(args.output) if args.output else cwd / "OUTPUT_TEXT_HIER"
        if not input_dir.exists():
            print(f"FEHLER: Batch-Eingabeordner nicht gefunden: {input_dir}", file=sys.stderr)
            return 2
        report = process_batch(input_dir, output_dir, recursive=recursive, chunk_size=args.chunk_size, overlap=args.overlap)
        if args.zip:
            zip_folder(output_dir, output_dir.with_suffix(".zip"))
        print(f"FREDDYtext Batch fertig: {report['files_ok']} ok, {report['files_error']} Fehler → {output_dir}")
        return 0 if report["files_error"] == 0 else 1

    if args.source:
        source = Path(args.source)
        if not source.exists():
            print(f"FEHLER: Quelldatei nicht gefunden: {source}", file=sys.stderr)
            return 2
        output_dir = Path(args.output) if args.output else cwd / "OUTPUT_TEXT_HIER" / safe_slug(source.name)
        manifest = process_file(source, output_dir, chunk_size=args.chunk_size, overlap=args.overlap)
        if args.zip:
            zip_folder(output_dir, output_dir.with_suffix(".zip"))
        print(f"FREDDYtext Einzeldatei fertig: {source.name} → {output_dir}")
        print(f"Chunks: {manifest['counts']['chunks_total']} | Claims: {manifest['counts']['claims_total']} | Causal: {manifest['counts']['causal_candidates_total']}")
        return 0

    # Default: double-click friendly mode from package root.
    input_dir = cwd / "INPUT_HIER_REIN"
    output_dir = cwd / "OUTPUT_TEXT_HIER"
    input_dir.mkdir(exist_ok=True)
    output_dir.mkdir(exist_ok=True)
    report = process_batch(input_dir, output_dir, recursive=True, chunk_size=args.chunk_size, overlap=args.overlap)
    print(f"FREDDYtext Default-Batch fertig: {report['files_ok']} ok, {report['files_error']} Fehler → {output_dir}")
    if report['files_found'] == 0:
        print("Hinweis: Lege .txt/.md/.pdf/.docx/.html/.epub/.json/.csv Dateien in INPUT_HIER_REIN und starte erneut.")
    return 0 if report["files_error"] == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
