# Re=20 Solution Verification

Numerical reference: finest available FDM grid `320x128`.

## Residual History Summary

| Grid | h | Final time | Steps | Final residual | Status |
|---:|---:|---:|---:|---:|---|
| 80x32 | 1.290e-01 | 24.719 | 791 | 3.399e-06 | converged |
| 120x48 | 8.511e-02 | 21.545 | 1241 | 2.736e-06 | converged |
| 160x64 | 6.349e-02 | 19.150 | 1961 | 1.809e-06 | converged |
| 200x80 | 5.063e-02 | 17.319 | 2771 | 1.205e-06 | converged |
| 240x96 | 4.211e-02 | 15.629 | 3601 | 9.855e-07 | converged |
| 280x112 | 3.604e-02 | 14.448 | 4531 | 9.932e-07 | converged |
| 320x128 | 3.150e-02 | 13.772 | 5641 | 9.915e-07 | converged |

## Relative Difference From Finest Grid

| Grid | Cd error | max_u error | max_v error | max_p error |
|---:|---:|---:|---:|---:|
| 80x32 | 53.91% | 11.31% | 17.28% | 69.66% |
| 120x48 | 41.66% | 8.62% | 19.90% | 57.85% |
| 160x64 | 30.11% | 6.18% | 13.58% | 45.60% |
| 200x80 | 20.51% | 4.21% | 8.57% | 33.82% |
| 240x96 | 12.49% | 2.57% | 4.97% | 22.35% |
| 280x112 | 5.75% | 1.18% | 2.29% | 11.10% |

## Interpretation

The Re=20 cases are steady, laminar backward-facing-step simulations. Because no analytical solution is available, the finest available FDM grid is used as a numerical reference rather than an exact solution. The reported differences therefore estimate solution sensitivity to grid refinement, not true error. If the residuals remain above the requested tolerance, the listed errors include both discretization error and incomplete iterative convergence error.
