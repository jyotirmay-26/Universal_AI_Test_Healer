@echo off
cd "C:\Users\Sethy\Downloads\tricentis_smoke_tests\framework_extracted"
call "C:\Users\Sethy\Downloads\tricentis_smoke_tests\venvheal\Scripts\activate.bat"
set PYTHONPATH=C:\Users\Sethy\Downloads\tricentis_smoke_tests\framework_extracted
python -m pytest -v > test_output.txt 2>&1
echo.
echo Test execution complete. View results in test_output.txt
pause