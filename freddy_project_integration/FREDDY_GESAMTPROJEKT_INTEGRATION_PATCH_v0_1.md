# FREDDY Gesamtprojekt Integration Patch v0.1

FREDDYtext wird als Text-Ingest-Bridge in FREDDY übernommen.

## Neue Pipeline

```text
Textquellen
→ FREDDYtext
→ Evidence Layer
→ Claim Layer
→ Cause Process Musical Effect Candidates
→ FREDDY Knowledge Graph
→ OLLAMA Local Orchestration
```

## Ergänzung zur Gesamtarchitektur

Neben FREDDY MIDI ASCII Bridge erhält FREDDY nun eine zweite Ingest-Brücke:

```text
FREDDY.MUSIC.INGEST.MIDI_ASCII_BRIDGE
FREDDY.TEXT.INGEST.TEXT_BRIDGE
```

Beide Module liefern normalisierte, versionierte, quellengebundene ASCII-/CSV-/JSONL-Daten.
