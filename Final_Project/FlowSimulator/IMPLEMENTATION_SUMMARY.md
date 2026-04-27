# Reynolds Number Study - Implementation Summary

## Overview

This implementation extends the FDM flow simulator to support the systematic Reynolds number study described in `FDM_Re_Study_Experiment_Plan.md`.

## New Files Added

### 1. `convergence_analysis.py`
Grid convergence analysis tools implementing:
- Richardson extrapolation
- Apparent order of accuracy calculation
- Grid Convergence Index (GCI)
- Automated analysis for multiple quantities
- CSV export functionality

**Key class**: `GridConvergenceAnalyzer`

### 2. `batch_experiment.py`
Automated batch experiment manager for running all 24 cases:
- Automatic mesh generation with fixed obstacle
- Reynolds number to viscosity conversion
- Stability-based time step selection
- Organized output directory structure
- Summary report generation
- Integrated convergence analysis

**Key class**: `BatchExperimentManager`

### 3. `EXPERIMENT_GUIDE.md`
Comprehensive user guide covering:
- Quick start instructions
- Output structure explanation
- Troubleshooting guide
- Customization options
- Expected results

### 4. `test_features.py`
Test suite to verify all new features:
- Convergence monitoring tests
- History export tests
- Grid convergence analysis tests
- Batch manager tests
- Stability monitoring tests

## Enhanced Files

### `solver.py` (Modified)
Added to `NavierStokesSolver` class:

**New attributes**:
- `residual_history`: List of residual values over time
- `cfl_history`: List of CFL numbers over time
- `drag_coefficient_history`: List of C_d values
- `lift_coefficient_history`: List of C_l values
- `time_history`: List of time points
- `convergence_tolerance`: Convergence criterion
- `max_iterations`: Maximum time steps
- `check_convergence_interval`: How often to check convergence

**New methods**:
- `compute_residual(u_new, v_new)`: Calculate L2 norm of velocity change
- `compute_cfl_number()`: Calculate current CFL number
- `compute_drag_lift_coefficients()`: Calculate C_d and C_l on obstacle
- `check_divergence()`: Detect numerical instability
- `export_history(filename)`: Export time history to CSV

**Modified methods**:
- `step_forward()`: Now returns (residual, cfl) and updates histories
- `run_simulation()`: Enhanced with convergence checking, auto-stop, and detailed output

## Experiment Configuration

### Reynolds Numbers
```python
[20, 40, 80, 120, 160, 200]
```

### Grid Resolutions
```python
[(80, 32), (120, 48), (160, 64), (200, 80)]
```

### Fixed Parameters
- Domain: [0, 10] × [0, 4]
- Inlet velocity: U = 1.0
- Characteristic length: L = 1.0
- Obstacle: larger regular hexagon centered at (4.0, 2.0), circumradius 0.75
- Spatial scheme: Central difference
- Temporal scheme: Explicit Euler

### Adaptive Parameters
- Viscosity: ν = 1 / Re
- Time step: min(CFL condition, diffusion stability)
- Convergence tolerance: 1e-6
- Maximum time: 20.0 (or until converged)

## Usage

### Quick Start
```bash
# Test all features (2-3 minutes)
python test_features.py

# Run all 24 cases (4-6 hours)
python batch_experiment.py
```

### Single Case
```python
from batch_experiment import BatchExperimentManager

manager = BatchExperimentManager(output_dir='my_results')
result = manager.run_single_case(reynolds_number=100, nx=160, ny=64)
```

### Custom Analysis
```python
from convergence_analysis import GridConvergenceAnalyzer

analyzer = GridConvergenceAnalyzer()
analyzer.add_result("80x32", 0.125, {'C_d': 1.50})
analyzer.add_result("120x48", 0.0833, {'C_d': 1.45})
analyzer.add_result("160x64", 0.0625, {'C_d': 1.43})
analyzer.print_summary('C_d')
```

## Output Structure

```
experiment_results/
├── figures/                    # 96 PNG files (4 per case)
│   ├── Re20_N80x32_velocity.png
│   ├── Re20_N80x32_pressure.png
│   ├── Re20_N80x32_streamlines.png
│   └── Re20_N80x32_vorticity.png
├── data/                       # Convergence analysis
│   ├── convergence_Re20.csv
│   └── ...
├── history/                    # Time series data
│   ├── Re20_N80x32_history.csv
│   └── ...
└── summary_all_cases.csv       # Master summary
```

## Key Features

### 1. Automatic Convergence Detection
- Monitors residual at every time step
- Stops when residual < tolerance
- Saves computational time for low Re cases

### 2. Stability Monitoring
- Tracks CFL number in real-time
- Detects divergence (NaN, Inf, excessive velocities)
- Warns when CFL > 1.0

### 3. Quantitative Outputs
- Drag coefficient (C_d)
- Lift coefficient (C_l)
- Maximum velocities
- Pressure extrema
- Time history of all quantities

### 4. Grid Convergence Analysis
- Richardson extrapolation for grid-independent solution
- Apparent order of accuracy
- GCI for uncertainty quantification
- Automated analysis across all grids

### 5. Batch Processing
- Runs all 24 cases automatically
- Handles errors gracefully
- Generates organized output
- Creates summary reports

## Performance

Approximate execution times (on typical laptop):

| Case | Grid | Re | Time |
|------|------|----|----|
| Fastest | 80×32 | 20 | ~5 min |
| Typical | 160×64 | 100 | ~30 min |
| Slowest | 200×80 | 200 | ~2 hours |

**Total for 24 cases**: 4-6 hours

## Next Steps

1. Run test suite: `python test_features.py`
2. Run pilot case: See EXPERIMENT_GUIDE.md Phase 1
3. Run coarse grid survey: See EXPERIMENT_GUIDE.md Phase 2
4. Run full experiment: `python batch_experiment.py`
5. Analyze results: Review CSV files and plots
6. Write report: Use convergence analysis and visualizations
