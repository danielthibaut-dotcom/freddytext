@echo off
setlocal
cd /d "%~dp0"
echo.
echo ===============================================
echo FREDDYtext v0.1 - Batch Konvertierung
echo ===============================================
echo Lege Dateien in INPUT_HIER_REIN. Ergebnisse landen in OUTPUT_TEXT_HIER.
echo.
if not exist "INPUT_HIER_REIN" mkdir "INPUT_HIER_REIN"
if not exist "OUTPUT_TEXT_HIER" mkdir "OUTPUT_TEXT_HIER"
set "PYTHONPATH=%CD%\src"
py -m freddytext.cli --batch "%CD%\INPUT_HIER_REIN" -o "%CD%\OUTPUT_TEXT_HIER" --recursive
if errorlevel 1 (
  echo.
  echo py hat nicht funktioniert. Versuche python...
  python -m freddytext.cli --batch "%CD%\INPUT_HIER_REIN" -o "%CD%\OUTPUT_TEXT_HIER" --recursive
)
echo.
echo Fertig. Oeffne OUTPUT_TEXT_HIER und pruefe batch_summary.md.
pause
endlocal
