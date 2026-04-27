@echo off
REM Compile the final report LaTeX document (Windows)

echo ==========================================
echo Compiling Final Report
echo ==========================================

REM Check if pdflatex is available
where pdflatex >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: pdflatex not found. Please install LaTeX distribution.
    echo   - Windows: MiKTeX or TeX Live
    echo   - Download from: https://miktex.org/ or https://www.tug.org/texlive/
    pause
    exit /b 1
)

REM Check if bibtex is available
where bibtex >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: bibtex not found. Please install LaTeX distribution.
    pause
    exit /b 1
)

REM Navigate to script directory
cd /d "%~dp0"

echo.
echo Step 1/4: First pdflatex pass...
pdflatex -interaction=nonstopmode final_report.tex >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] First pass completed
) else (
    echo [FAIL] First pass failed. Check final_report.log for errors.
    pause
    exit /b 1
)

echo.
echo Step 2/4: Running bibtex...
bibtex final_report >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] BibTeX completed
) else (
    echo [FAIL] BibTeX failed. Check final_report.blg for errors.
    pause
    exit /b 1
)

echo.
echo Step 3/4: Second pdflatex pass...
pdflatex -interaction=nonstopmode final_report.tex >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Second pass completed
) else (
    echo [FAIL] Second pass failed. Check final_report.log for errors.
    pause
    exit /b 1
)

echo.
echo Step 4/4: Third pdflatex pass...
pdflatex -interaction=nonstopmode final_report.tex >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Third pass completed
) else (
    echo [FAIL] Third pass failed. Check final_report.log for errors.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo [OK] Compilation successful!
echo ==========================================
echo.
echo Output file: final_report.pdf
echo.

REM Clean up auxiliary files (optional)
set /p cleanup="Clean up auxiliary files? (y/n): "
if /i "%cleanup%"=="y" (
    echo Cleaning up...
    del /q final_report.aux final_report.bbl final_report.blg final_report.log final_report.out final_report.synctex.gz 2>nul
    echo [OK] Cleanup completed
)

echo.
echo Done!
pause
