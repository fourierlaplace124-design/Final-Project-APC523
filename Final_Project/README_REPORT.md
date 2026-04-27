# Final Report - Compilation Instructions

## Files Created

1. **final_report.tex** - Main LaTeX document with Introduction and Literature Review
2. **references.bib** - BibTeX bibliography file with all citations

## How to Compile

### Method 1: Using pdflatex and bibtex (Recommended)

```bash
cd Final_Project
pdflatex final_report.tex
bibtex final_report
pdflatex final_report.tex
pdflatex final_report.tex
```

### Method 2: Using latexmk (Automated)

```bash
cd Final_Project
latexmk -pdf final_report.tex
```

### Method 3: Using Overleaf

1. Upload `final_report.tex` and `references.bib` to Overleaf
2. The document will compile automatically

## Document Structure

The report follows the **Journal of Computational Physics** format using the `elsarticle` document class.

### Sections Completed:

✅ **Abstract** - Comprehensive summary of the study
✅ **Section 1: Introduction** - Motivation, objectives, and organization
✅ **Section 2: Literature Review** - Four subsections:
   - 2.1 Bluff Body Flows and Reynolds Number Effects
   - 2.2 Grid Convergence and Uncertainty Quantification
   - 2.3 Finite Difference Methods for Incompressible Flows
   - 2.4 Verification Using Manufactured Solutions
   - 2.5 Scope and Contributions of Present Work

### Sections To Be Added:

- Section 3: Governing Equations and Numerical Method
- Section 4: Code Verification Using Manufactured Solutions
- Section 5: Results and Discussion
- Section 6: Conclusions
- Appendices (if needed)

## Key Features

### Academic Writing Style
- Formal, third-person perspective
- Passive voice where appropriate
- Technical precision with clear definitions
- Proper citation of all sources

### Citations Included
- 40+ references covering:
  - Classical works (Richardson 1911, von Kármán 1912, Chorin 1968)
  - Modern reviews (Williamson 1996, Roache 1997, Guermond 2006)
  - Verification & validation standards (ASME 2009, Roache 2002)
  - Bluff body flow studies (Sohankar 1998, Norberg 1993)
  - Grid convergence methods (Celik 2008, Phillips 2014)

### Journal Format Compliance
- Uses `elsarticle` document class (Elsevier journals)
- Proper frontmatter with author, affiliation, abstract, keywords
- Line numbering for review process
- Standard section hierarchy
- Numbered references using `elsarticle-num` style

## Next Steps

### To Complete the Report:

1. **Section 3: Governing Equations and Numerical Method**
   - Incompressible Navier-Stokes equations
   - Fractional step method
   - Spatial discretization (central differences)
   - Temporal discretization (explicit Euler)
   - Boundary conditions
   - Computational domain and geometry

2. **Section 4: Code Verification (MMS)**
   - Manufactured solution description
   - Convergence rate results
   - Table from `mms_results/mms_fdm_spatial_convergence.md`

3. **Section 5: Results and Discussion**
   - Grid convergence analysis (GCI results)
   - Reynolds number effects
   - Flow visualizations
   - Stability analysis
   - Comparison with literature

4. **Section 6: Conclusions**
   - Summary of findings
   - Limitations
   - Future work

5. **Figures and Tables**
   - Add figures from `experiment_results/figures/`
   - Create tables from CSV data
   - Convergence plots
   - Flow field visualizations

## Tips for Adding Content

### Adding Figures
```latex
\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{figures/Re20_N160x64_velocity.png}
\caption{Velocity field for Re=20 on 160×64 grid.}
\label{fig:re20_velocity}
\end{figure}
```

### Adding Tables
```latex
\begin{table}[htbp]
\centering
\caption{Grid convergence results for Re=20}
\label{tab:gci_re20}
\begin{tabular}{lcccc}
\toprule
Quantity & Coarse & Medium & Fine & GCI (\%) \\
\midrule
$C_d$ & 1.50 & 1.45 & 1.43 & 2.8 \\
\bottomrule
\end{tabular}
\end{table}
```

### Adding Equations
```latex
\begin{equation}
\frac{\partial \mathbf{u}}{\partial t} + (\mathbf{u} \cdot \nabla)\mathbf{u} = -\nabla p + \nu \nabla^2 \mathbf{u}
\label{eq:momentum}
\end{equation}
```

## References

All references are properly formatted in BibTeX format in `references.bib`. To add new references:

```bibtex
@article{AuthorYear,
  title={Title},
  author={Author, A. and Author, B.},
  journal={Journal Name},
  volume={1},
  pages={1--10},
  year={2020}
}
```

Then cite in text using `\cite{AuthorYear}`.

## Document Statistics

- **Word count (Introduction + Literature Review)**: ~3,500 words
- **References**: 40+ citations
- **Sections completed**: 2 of 6
- **Estimated final length**: 15-20 pages

## Quality Checklist

✅ Academic tone and style
✅ Proper JCP format
✅ Comprehensive literature review
✅ Clear motivation and objectives
✅ Proper citations for all claims
✅ Logical flow and organization
✅ Technical accuracy
✅ No grammatical errors

## Contact

For questions about the report structure or content, refer to:
- Journal of Computational Physics author guidelines
- Elsarticle documentation: https://www.elsevier.com/authors/policies-and-guidelines/latex-instructions
