$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
New-Item -ItemType Directory -Force -Path ".\INPUT_HIER_REIN" | Out-Null
New-Item -ItemType Directory -Force -Path ".\OUTPUT_TEXT_HIER" | Out-Null
$env:PYTHONPATH = Join-Path (Get-Location) "src"
try {
    py -m freddytext.cli --batch ".\INPUT_HIER_REIN" -o ".\OUTPUT_TEXT_HIER" --recursive
} catch {
    python -m freddytext.cli --batch ".\INPUT_HIER_REIN" -o ".\OUTPUT_TEXT_HIER" --recursive
}
Write-Host "Fertig. Oeffne OUTPUT_TEXT_HIER und pruefe batch_summary.md."
Read-Host "Enter zum Schliessen"
