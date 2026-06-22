# QA-Checkliste – FREDDYtext

## Pflichtprüfung pro Quelle

- Existiert `raw_text.txt`?
- Existiert `clean_text.txt`?
- Ist `clean_text.txt` nicht leer?
- Sind `chunks.jsonl` valide JSONL-Zeilen?
- Enthält `freddy_text_manifest.json` den SHA-256 der Quelle?
- Sind Warnungen verständlich?
- Enthält `analysis_summary.md` sinnvolle Counts?

## Wissenschaftliche Prüfung

- Claims sind nur Kandidaten.
- Causal Candidates sind nur Hypothesen.
- Evidence Cards müssen vor finalem Datenbankimport geprüft werden.
- Kein LLM darf ungeprüft zur Wahrheitsschicht werden.

## Batch-Prüfung

- `batch_report.csv` ansehen.
- `files_error` muss 0 sein.
- Dateien mit Warnungen gesondert prüfen.
