# Reynolds Number Study Experiment Guide

This guide explains how to use the enhanced FDM solver to conduct the Reynolds number study experiment as described in `FDM_Re_Study_Experiment_Plan.md`.

## New Features Added

### 1. Convergence Monitoring
- **Residual calculation**: Automatic L2 norm computation of velocity changes
- **Auto-stop**: Simulation stops when residual < tolerance (default 1e-6)
- **Convergence history**: Tracks residuals over time

### 2. Quantitative Outputs
- **Drag coefficient (C_d)**: Computed from pressure and viscous forces
- **Lift coefficient (C_l)**: Computed from pressure and viscous forces
- **Time history**: Tracks C_d, C_l, residuals, CFL over time
- **Export to CSV**: All history data saved for analysis

### 3. Stability Monitoring
- **CFL number tracking**: Computed at every time step
- **Divergence detection**: Checks for NaN, Inf, or excessive velocities
- **Warnings**: Alerts when CFL > 1.0

### 4. Grid Convergence Analysis
- **Richardson extrapolation**: Estimates grid-independent solution
- **Apparent order of accuracy**: Computes observed convergence rate
- **GCI (Grid Convergence Index)**: Quantifies discretization uncertainty
- **Automated analysis**: Analyzes all quantities across grids

### 5. Batch Experiment Manager
- **Automated execution**: Runs all 24 cases automatically
- **Organized output**: Structured directory with figures, data, history
- **Summary reports**: CSV files with all results
- **Error handling**: Continues even if individual cases fail

## Quick Start

### Option 1: Run All 24 Cases (Recommended)

```bash
cd FlowSimulator
python batch_experiment.py
```

This will:
- Run all 6 Reynolds numbers × 4 grid resolutions = 24 cases
- Save results to `experiment_results/` directory
- Generate all visualizations
- Perform grid convergence analysis
- Create summary CSV files

**Expected runtime**: 2-6 hours depending on your machine

### Option 2: Run a Single Case

```python
from batch_experiment import BatchExperimentManager

manager = BatchExperimentManager(output_dir='test_results')

# Run one case: Re=100, grid 160x64
result = manager.run_single_case(reynolds_number=100, nx=160, ny=64)

print(f"Drag coefficient: {result['C_d']:.4f}")
print(f"Converged: {result['converged']}")
```

### Option 3: Custom Experiment

```python
import numpy as np
from mesh_generator import FiniteDifferenceMesh
from solver import NavierStokesSolver
from visualizer import FlowVisualizer

# Create mesh
mesh = FiniteDifferenceMesh(160, 64, [0, 10, 0, 4])

# Add obstacle (regular hexagon from experiment plan)
obstacle = np.array([
    [4.7500, 2.0000], [4.3750, 2.6495], [3.6250, 2.6495],
    [3.2500, 2.0000], [3.6250, 1.3505], [4.3750, 1.3505]
])
mesh.mark_obstacle(obstacle)
mesh.set_boundary_conditions(inlet_velocity=1.0)

# Setup solver
flow_params = {
    'reynolds': 100,
    'viscosity': 0.01,
    'dt': 0.001,
    'inlet_velocity': 1.0
}

solver_params = {
    'spatial_scheme': '中心差分',
    'temporal_scheme': '显式欧拉',
    'convergence_tolerance': 1e-6,
    'max_iterations': 100000,
    'check_convergence_interval': 10
}

solver = NavierStokesSolver(mesh, flow_params, solver_params)

# Run simulation
result = solver.run_simulation(total_time=20.0, output_interval=100)

# Export history
solver.export_history('my_simulation_history.csv')

# Visualize
vis = FlowVisualizer(mesh)
vis.plot_all(save_path='my_results.png')
```

## Output Structure

After running batch experiments, you'll find:

```
experiment_results/
├── figures/                    # All visualization plots
│   ├── Re20_N80x32_velocity.png
│   ├── Re20_N80x32_pressure.png
│   ├── Re20_N80x32_streamlines.png
│   ├── Re20_N80x32_vorticity.png
│   └── ... (96 figures total)
├── data/                       # Convergence analysis results
│   ├── convergence_Re20.csv
│   ├── convergence_Re40.csv
│   └── ...
├── history/                    # Time history data
│   ├── Re20_N80x32_history.csv
│   └── ... (24 files)
└── summary_all_cases.csv       # Summary of all 24 cases
```

## Understanding the Outputs

### 1. Summary CSV (`summary_all_cases.csv`)

Contains one row per case with columns:
- `case_name`: e.g., "Re100_N160x64"
- `reynolds`: Reynolds number
- `nx`, `ny`: Grid resolution
- `dx`, `dy`: Grid spacing
- `dt`: Time step used
- `converged`: True if reached steady state
- `diverged`: True if simulation failed
- `final_time`: Simulation time reached
- `final_steps`: Number of time steps
- `final_residual`: Final residual value
- `C_d`: Drag coefficient
- `C_l`: Lift coefficient
- `max_u`, `max_v`: Maximum velocities
- `max_p`, `min_p`: Pressure extrema

### 2. History CSV (`Re*_N*_history.csv`)

Time series data with columns:
- `Time`: Physical time
- `Residual`: Velocity residual norm
- `CFL`: CFL number
- `C_d`: Drag coefficient
- `C_l`: Lift coefficient

Use this to:
- Check convergence behavior
- Detect periodic vortex shedding (oscillating C_d, C_l)
- Verify stability (CFL should stay < 1)

### 3. Convergence Analysis CSV (`convergence_Re*.csv`)

Grid convergence metrics for each Reynolds number:
- `Quantity`: Name (C_d, C_l, max_u, max_v)
- `Coarse`, `Medium`, `Fine`: Values on each grid
- `Extrapolated`: Richardson extrapolated value
- `Apparent_Order`: Observed convergence rate p
- `GCI_fine(%)`: Grid uncertainty on fine grid
- `GCI_medium(%)`: Grid uncertainty on medium grid
- `Asymptotic_Ratio`: Should be ≈ 1.0 for good convergence
- `In_Asymptotic_Range`: True if converging properly

**Interpretation**:
- `GCI_fine < 5%`: Excellent convergence
- `GCI_fine < 10%`: Good convergence
- `GCI_fine > 20%`: Poor convergence, need finer grid

### 4. Visualization Plots

Four plots per case:
- **Velocity field**: Shows flow acceleration and wake
- **Pressure field**: Shows high pressure at front, low at rear
- **Streamlines**: Best for seeing separation and recirculation
- **Vorticity**: Highlights shear layers and vortex structures

## Grid Convergence Analysis

To manually analyze grid convergence:

```python
from convergence_analysis import GridConvergenceAnalyzer

analyzer = GridConvergenceAnalyzer()

# Add results from three grids
analyzer.add_result("80x32", 0.125, {'C_d': 1.50})
analyzer.add_result("120x48", 0.0833, {'C_d': 1.45})
analyzer.add_result("160x64", 0.0625, {'C_d': 1.43})

# Analyze
analyzer.print_summary('C_d')

# Export
analyzer.export_to_csv('my_convergence.csv')
```

## Troubleshooting

### Simulation Diverges

**Symptoms**: 
- "Simulation DIVERGED" message
- CFL number > 1.0
- NaN or Inf values

**Solutions**:
1. Reduce time step: `dt = dt / 2`
2. Use upwind scheme: `'spatial_scheme': '迎风格式'`
3. Reduce Reynolds number
4. Use finer grid

### Simulation Doesn't Converge

**Symptoms**:
- Residual stays above tolerance
- Reaches max iterations
- C_d and C_l oscillate

**Solutions**:
1. For low Re (< 100): Increase max_time or max_iterations
2. For high Re (> 100): This is expected (unsteady flow)
   - Check if C_d oscillates periodically (vortex shedding)
   - Run longer to capture multiple periods
3. Relax tolerance: `'convergence_tolerance': 1e-5`

### Memory Issues

**Symptoms**:
- Python crashes
- "MemoryError"

**Solutions**:
1. Run cases sequentially instead of in parallel
2. Reduce grid resolution
3. Reduce output frequency
4. Don't save full field history

### Slow Execution

**Expected times** (approximate):
- 80×32 grid, Re=20: ~5 minutes
- 160×64 grid, Re=100: ~30 minutes
- 200×80 grid, Re=200: ~2 hours

**To speed up**:
1. Increase time step (if stable)
2. Reduce output_interval
3. Use coarser grid for testing
4. Disable convergence checking for fixed-time runs

## Experiment Workflow

Recommended workflow for the full study:

### Phase 1: Pilot Run (30 minutes)
```python
manager = BatchExperimentManager(output_dir='pilot_results')
manager.run_single_case(20, 80, 32)  # Easiest case
```
- Verify everything works
- Check output format
- Estimate timing

### Phase 2: Coarse Grid Survey (2 hours)
```python
# Run all Re at coarse grid only
for Re in [20, 40, 80, 120, 160, 200]:
    manager.run_single_case(Re, 80, 32)
```
- Identify problematic Re values
- Check for divergence
- Adjust parameters if needed

### Phase 3: Full Experiment (4-6 hours)
```python
manager.run_all_cases()
```
- Run all 24 cases
- Let it run overnight if needed

### Phase 4: Analysis (1 hour)
- Review `summary_all_cases.csv`
- Check convergence analysis
- Identify trends in C_d vs Re
- Prepare plots for report

## Customization

### Change Reynolds Number Range

Edit `batch_experiment.py`:
```python
reynolds_numbers = [10, 20, 50, 100, 200, 400]  # Your values
```

### Change Grid Resolutions

Edit `batch_experiment.py`:
```python
grid_resolutions = [(100, 40), (150, 60), (200, 80)]  # Your grids
```

### Change Convergence Tolerance

In solver_params:
```python
'convergence_tolerance': 1e-5,  # Looser tolerance
```

### Change Time Step Strategy

Modify `get_time_step()` in `batch_experiment.py`:
```python
def get_time_step(self, nx, ny, reynolds_number):
    # Your custom logic
    return 0.001  # Fixed time step
```

## Expected Results

Based on the experiment plan, you should observe:

### Low Re (20-40):
- Smooth, symmetric flow
- Small wake region
- Good grid convergence (GCI < 5%)
- Steady state reached quickly

### Medium Re (80-120):
- Longer wake
- Visible separation
- Moderate grid convergence (GCI < 10%)
- Steady state or weak oscillations

### High Re (160-200):
- Strong wake
- Possible vortex shedding
- Poorer grid convergence (GCI > 10%)
- Unsteady flow, periodic C_d and C_l

### Trends:
- C_d decreases with Re (less viscous drag)
- Wake length increases with Re
- Finer grids needed at higher Re

## References

- Experiment plan: `FDM_Re_Study_Experiment_Plan.md`
- Solver documentation: `README.md`
- Theory: Ferziger & Perić, "Computational Methods for Fluid Dynamics"

## Support

If you encounter issues:
1. Check this guide's Troubleshooting section
2. Review the experiment plan document
3. Examine the example cases in the code
4. Check console output for error messages
