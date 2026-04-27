#!/bin/bash
# Compile the final report LaTeX document

echo "=========================================="
echo "Compiling Final Report"
echo "=========================================="

# Check if pdflatex is available
if ! command -v pdflatex &> /dev/null
then
    echo "Error: pdflatex not found. Please install LaTeX distribution."
    echo "  - Windows: MiKTeX or TeX Live"
    echo "  - Mac: MacTeX"
    echo "  - Linux: texlive-full"
    exit 1
fi

# Check if bibtex is available
if ! command -v bibtex &> /dev/null
then
    echo "Error: bibtex not found. Please install LaTeX distribution."
    exit 1
fi

# Navigate to Final_Project directory
cd "$(dirname "$0")"

echo ""
echo "Step 1/4: First pdflatex pass..."
pdflatex -interaction=nonstopmode final_report.tex > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ First pass completed"
else
    echo "✗ First pass failed. Check final_report.log for errors."
    exit 1
fi

echo ""
echo "Step 2/4: Running bibtex..."
bibtex final_report > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ BibTeX completed"
else
    echo "✗ BibTeX failed. Check final_report.blg for errors."
    exit 1
fi

echo ""
echo "Step 3/4: Second pdflatex pass..."
pdflatex -interaction=nonstopmode final_report.tex > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Second pass completed"
else
    echo "✗ Second pass failed. Check final_report.log for errors."
    exit 1
fi

echo ""
echo "Step 4/4: Third pdflatex pass..."
pdflatex -interaction=nonstopmode final_report.tex > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Third pass completed"
else
    echo "✗ Third pass failed. Check final_report.log for errors."
    exit 1
fi

echo ""
echo "=========================================="
echo "✓ Compilation successful!"
echo "=========================================="
echo ""
echo "Output file: final_report.pdf"
echo ""

# Clean up auxiliary files (optional)
read -p "Clean up auxiliary files? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo "Cleaning up..."
    rm -f final_report.aux final_report.bbl final_report.blg final_report.log final_report.out final_report.synctex.gz
    echo "✓ Cleanup completed"
fi

echo ""
echo "Done!"
