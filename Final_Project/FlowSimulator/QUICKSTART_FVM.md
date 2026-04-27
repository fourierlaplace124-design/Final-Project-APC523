# Quick Start Guide: FVM Implementation

## Installation

No additional installation required. The FVM module uses the same dependencies as the existing FlowSimulator:

- numpy
- scipy
- matplotlib
- PyQt5 (for GUI, optional for FVM)

## Running Your First FVM Simulation

### Option 1: Run Example Script (Recommended)

```bash
cd FlowSimulator
python example_fvm.py
```

When prompted, select:
- `1` for simple channel flow
- `2` for channel with obstacle
- `3` for lid-driven cavity
- `4` for convergence study
- `0` to run all examples

### Option 2: Interactive Python

```python
# Start Python in FlowSimulator directory
cd FlowSimulator
python

# Run a simple simulation
from fvm import MeshGenerator, FVMSolver, FVMVisualizer

# Create mesh
mesh = MeshGenerator.generate_structured_quad(40, 20, [0, 4, 0, 2])

# Create solver
solver = FVMSolver(mesh, viscosity=0.01)
solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)
solver.set_boundary_conditions(inlet_velocity=(1.0, 0.0), outlet_pressure=0.0)

# Run simulation
solver.run(n_steps=100, output_interval=20, cfl_max=0.5)

# Visualize
from fvm.gradient import compute_gradients_least_squares
compute_gradients_least_squares(mesh)

vis = FVMVisualizer(mesh)
vis.plot_all('my_results.png')
```

### Option 3: Compare FDM vs FVM

```bash
cd FlowSimulator
python compare_fdm_fvm.py
```

This will:
1. Run FDM simulation
2. Run FVM simulation
3. Compare accuracy
4. Compare performance
5. Generate comparison plots
6. Save report

## Understanding the Output

### Console Output

During simulation, you'll see:
```
Starting FVM simulation
  Mesh: 800 cells
  Viscosity: 0.01
  CFL max: 0.5
============================================================
Step   10 | t=0.0050 | dt=0.000500 | u_max=0.8234 | v_max=0.1234 | p_max=0.4567 | time=0.45s
Step   20 | t=0.0100 | dt=0.000500 | u_max=0.9123 | v_max=0.1456 | p_max=0.5234 | time=0.89s
...
```

### Generated Files

After running examples, you'll find:
- `example1_channel_flow.png` - Channel flow visualization
- `example2_velocity.png` - Velocity field with obstacle
- `example2_streamlines.png` - Streamlines around obstacle
- `example2_vorticity.png` - Vorticity field
- `example3_cavity.png` - Lid-driven cavity results
- `example4_convergence.png` - Convergence study plots
- `fdm_fvm_comparison.png` - Side-by-side comparison
- `fdm_fvm_report.txt` - Detailed comparison report

## Common Parameters

### Mesh Resolution
```python
# Coarse (fast, less accurate)
mesh = MeshGenerator.generate_structured_quad(20, 20, [0, 1, 0, 1])

# Medium (balanced)
mesh = MeshGenerator.generate_structured_quad(50, 50, [0, 1, 0, 1])

# Fine (slow, more accurate)
mesh = MeshGenerator.generate_structured_quad(100, 100, [0, 1, 0, 1])
```

### Viscosity (Reynolds Number)
```python
# High viscosity (low Re, stable)
solver = FVMSolver(mesh, viscosity=0.1)  # Re ~ 10

# Medium viscosity
solver = FVMSolver(mesh, viscosity=0.01)  # Re ~ 100

# Low viscosity (high Re, may be unstable)
solver = FVMSolver(mesh, viscosity=0.001)  # Re ~ 1000
```

### Time Steps
```python
# Short simulation (quick test)
solver.run(n_steps=50, cfl_max=0.5)

# Medium simulation (typical)
solver.run(n_steps=200, cfl_max=0.5)

# Long simulation (steady state)
solver.run(n_steps=1000, cfl_max=0.5)
```

### CFL Number
```python
# Conservative (stable, slower)
solver.run(n_steps=100, cfl_max=0.2)

# Balanced
solver.run(n_steps=100, cfl_max=0.5)

# Aggressive (faster, may be unstable)
solver.run(n_steps=100, cfl_max=0.8)
```

## Troubleshooting

### Problem: Solver Diverges (NaN values)

**Solution 1**: Reduce CFL number
```python
solver.run(n_steps=100, cfl_max=0.2)  # Instead of 0.5
```

**Solution 2**: Use upwind scheme
```python
# In fvm_solver.py, line 289, change:
solver.solve_step(scheme='upwind', limiter='barth_jespersen')
```

**Solution 3**: Increase viscosity
```python
solver = FVMSolver(mesh, viscosity=0.05)  # Instead of 0.01
```

### Problem: Simulation Too Slow

**Solution 1**: Reduce mesh resolution
```python
mesh = MeshGenerator.generate_structured_quad(30, 30, [0, 1, 0, 1])
```

**Solution 2**: Reduce time steps
```python
solver.run(n_steps=50, cfl_max=0.5)  # Instead of 200
```

**Solution 3**: Increase CFL number
```python
solver.run(n_steps=100, cfl_max=0.8)  # Instead of 0.5
```

### Problem: Pressure Oscillations

**Solution**: Enable gradient limiter
```python
# In fvm_solver.py, line 289, ensure limiter is enabled:
solver.solve_step(scheme='upwind', limiter='barth_jespersen')
```

### Problem: Import Errors

**Solution**: Make sure you're in the FlowSimulator directory
```bash
cd FlowSimulator
python -c "from fvm import FVMSolver; print('Success!')"
```

## Next Steps

1. **Explore Examples**: Run all 4 examples to see different capabilities
2. **Modify Parameters**: Change mesh size, viscosity, time steps
3. **Custom Geometry**: Create your own mesh with obstacles
4. **Compare Methods**: Run FDM vs FVM comparison
5. **Read Documentation**: Check README_FVM.md for detailed info

## Quick Reference

### Create Mesh
```python
from fvm import MeshGenerator

# Simple rectangular
mesh = MeshGenerator.generate_structured_quad(nx, ny, [xmin, xmax, ymin, ymax])

# With obstacle
mesh = MeshGenerator.generate_channel_with_obstacle(
    channel_length=10, channel_height=4,
    obstacle_center=[5, 2], obstacle_size=[1, 1],
    nx=80, ny=32
)
```

### Setup Solver
```python
from fvm import FVMSolver

solver = FVMSolver(mesh, viscosity=0.01, density=1.0)
solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)
solver.set_boundary_conditions(
    inlet_velocity=(1.0, 0.0),
    outlet_pressure=0.0
)
```

### Run Simulation
```python
solver.run(n_steps=100, output_interval=10, cfl_max=0.5)
```

### Visualize Results
```python
from fvm import FVMVisualizer
from fvm.gradient import compute_gradients_least_squares

compute_gradients_least_squares(mesh)
vis = FVMVisualizer(mesh)

# Individual plots
vis.plot_velocity_field()
vis.plot_pressure_field()
vis.plot_streamlines()
vis.plot_vorticity()

# All plots
vis.plot_all('results.png')
```

## Getting Help

- Check `README_FVM.md` for detailed documentation
- Check `FVM_IMPLEMENTATION_PLAN.md` for technical details
- Check `FVM_SUMMARY.md` for implementation overview
- Run examples with `python example_fvm.py`
- Each module has test code: `python -m fvm.module_name`

## Performance Tips

1. Start with coarse mesh (20×20) for testing
2. Use medium mesh (50×50) for typical simulations
3. Use fine mesh (100×100) only when needed
4. Monitor console output for convergence
5. Save results frequently for long simulations
6. Use upwind scheme for stability
7. Enable gradient limiter for robustness

---

**Ready to start?** Run `python example_fvm.py` and select option 1!
