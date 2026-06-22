@echo off
setlocal
cd /d "%~dp0"
echo FREDDYtext Beispieltest wird gestartet...
set "PYTHONPATH=%CD%\src"
py -m freddytext.cli "%CD%\examples\sample_freddy_text.md" -o "%CD%\OUTPUT_TEXT_HIER\sample_freddy_text_test"
if errorlevel 1 python -m freddytext.cli "%CD%\examples\sample_freddy_text.md" -o "%CD%\OUTPUT_TEXT_HIER\sample_freddy_text_test"
echo.
echo Ergebnis: OUTPUT_TEXT_HIER\sample_freddy_text_test
pause
endlocal
