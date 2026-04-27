# FVM Implementation Plan for FlowSimulator

## Project Overview

Add Finite Volume Method (FVM) as a baseline solver to compare with the existing Finite Difference Method (FDM) in FlowSimulator. The FVM implementation must support unstructured meshes to demonstrate its flexibility advantage over FDM's structured Cartesian grids.

## Current Status

### ✅ Completed Components

1. **Unstructured Mesh Data Structure** (`fvm/unstructured_mesh.py`)
   - `Vertex` class: stores vertex coordinates
   - `Face` class: stores face geometry (center, area, normal), connectivity (owner, neighbor), boundary type
   - `Cell` class: stores cell geometry (center, volume), flow variables (u, v, p), gradients
   - `UnstructuredMesh` class: manages vertices, faces, cells, boundary marking, visualization

2. **Mesh Generators** (`fvm/mesh_generators.py`)
   - `generate_structured_quad(nx, ny, domain_bounds)`: structured quadrilateral mesh
   - `generate_triangular(points, triangles)`: triangular mesh from triangulation
   - `generate_channel_with_obstacle(...)`: channel flow with rectangular obstacle

3. **Gradient Calculation** (`fvm/gradient.py`)
   - `compute_gradients_least_squares(mesh)`: weighted least squares method
   - `compute_gradients_green_gauss(mesh)`: Green-Gauss theorem method

### 🔄 In Progress

4. **Face Value Reconstruction** (`fvm/reconstruction.py`)
   - Linear interpolation from cell centers to face centers
   - Gradient limiting for stability (Barth-Jespersen or Venkatakrishnan limiter)

### ⏳ Pending Components

5. **Flux Calculation** (`fvm/flux.py`)
   - Convective flux: upwind or central difference schemes
   - Diffusive flux: gradient-based diffusion terms
   - Face velocity interpolation

6. **FVM Navier-Stokes Solver** (`fvm/fvm_solver.py`)
   - Fractional step method (Chorin's projection method)
   - Momentum equation discretization
   - Pressure Poisson equation solver
   - Velocity correction step
   - Time stepping with CFL condition

7. **FVM Visualizer** (`fvm/fvm_visualizer.py`)
   - Velocity field visualization on unstructured mesh
   - Pressure contours
   - Streamlines
   - Vorticity calculation and visualization

8. **Comparison Framework** (`compare_fdm_fvm.py`)
   - Run identical test cases with FDM and FVM
   - Compare accuracy (against analytical solutions if available)
   - Compare computational cost (runtime, memory usage)
   - Generate comparison plots and tables

9. **Documentation and Examples**
   - Example scripts demonstrating FDM vs FVM
   - User guide for running comparisons
   - Technical documentation of FVM implementation

## Technical Specifications

### Face Value Reconstruction

**Purpose**: Interpolate cell-centered values to face centers for flux calculation

**Implementation**:
```python
def reconstruct_face_values(mesh, limiter='barth_jespersen'):
    """
    Reconstruct face values using linear interpolation with gradient limiting
    
    For each face:
        phi_face = phi_owner + grad_phi_owner · (x_face - x_owner)
    
    Apply limiter to prevent overshoots/undershoots near discontinuities
    """
```

**Limiters**:
- Barth-Jespersen: ensures face values stay within neighbor min/max
- Venkatakrishnan: smoother limiter with adjustable parameter
- None: unlimited linear reconstruction (may cause oscillations)

### Flux Calculation

**Convective Flux**:
```python
F_conv = rho * u_face * phi_face * A_face
```

**Schemes**:
- Upwind: `phi_face = phi_upwind` (first-order, stable)
- Central: `phi_face = 0.5 * (phi_owner + phi_neighbor)` (second-order, may oscillate)
- Hybrid: switch based on local Peclet number

**Diffusive Flux**:
```python
F_diff = mu * grad_phi · n * A_face
```

**Implementation**:
- Use face-centered gradients
- Orthogonal correction for non-orthogonal meshes

### FVM Solver Structure

**Fractional Step Method**:

1. **Predictor Step** (momentum without pressure):
   ```
   u* = u^n + dt * [-(u·∇)u + ν∇²u]
   ```

2. **Pressure Poisson Equation**:
   ```
   ∇²p^(n+1) = (1/dt) * ∇·u*
   ```

3. **Corrector Step**:
   ```
   u^(n+1) = u* - dt * ∇p^(n+1)
   ```

**Matrix Assembly**:
- Build sparse coefficient matrix for each cell
- Use scipy.sparse for efficient storage
- Iterative solvers: CG for pressure, BiCGSTAB for momentum

**Boundary Conditions**:
- Inlet: Dirichlet for velocity, Neumann for pressure
- Outlet: Neumann for velocity, Dirichlet for pressure
- Wall: no-slip (u=v=0), Neumann for pressure
- Obstacle: same as wall

### Comparison Metrics

**Accuracy**:
- L2 error norm against analytical solution (if available)
- Conservation error (mass, momentum)
- Convergence rate with mesh refinement

**Performance**:
- Wall-clock time per time step
- Memory usage (mesh + solution storage)
- Scalability with mesh size

**Robustness**:
- Maximum stable time step (CFL limit)
- Convergence behavior for different Reynolds numbers
- Handling of complex geometries

## Test Cases

### Test 1: Lid-Driven Cavity
- **Geometry**: Square domain [0,1]×[0,1]
- **BC**: Top wall moving (u=1), other walls stationary
- **Re**: 100, 400, 1000
- **Purpose**: Validate against benchmark solutions (Ghia et al. 1982)

### Test 2: Channel Flow with Obstacle
- **Geometry**: Use Exp2.json configuration
- **BC**: Inlet velocity U=1.0, outlet pressure p=0
- **Re**: 100
- **Purpose**: Compare FDM vs FVM on same geometry

### Test 3: Poiseuille Flow
- **Geometry**: Long channel
- **BC**: Parabolic inlet profile, periodic or outlet
- **Re**: 10
- **Purpose**: Analytical solution available for accuracy verification

## Implementation Order

### Phase 1: Core FVM Components (Priority)
1. Face value reconstruction (`fvm/reconstruction.py`)
2. Flux calculation (`fvm/flux.py`)
3. FVM solver (`fvm/fvm_solver.py`)

### Phase 2: Visualization and Testing
4. FVM visualizer (`fvm/fvm_visualizer.py`)
5. Test scripts for individual components
6. Validation against analytical solutions

### Phase 3: Comparison Framework
7. Comparison script (`compare_fdm_fvm.py`)
8. Run test cases with both methods
9. Generate comparison plots and tables

### Phase 4: Documentation
10. Code documentation (docstrings)
11. User guide (README_FVM.md)
12. Example scripts with explanations

## Dependencies

**Python Packages**:
- numpy: array operations
- scipy: sparse matrices, linear solvers
- matplotlib: visualization
- PyQt5: GUI (already in project)

**Internal Dependencies**:
- `fvm/unstructured_mesh.py` → all other FVM modules
- `fvm/gradient.py` → `fvm/reconstruction.py`
- `fvm/reconstruction.py` → `fvm/flux.py`
- `fvm/flux.py` → `fvm/fvm_solver.py`

## File Structure

```
FlowSimulator/
├── fvm/
│   ├── __init__.py                 ✅ Created
│   ├── unstructured_mesh.py        ✅ Created
│   ├── mesh_generators.py          ✅ Created
│   ├── gradient.py                 ✅ Created
│   ├── reconstruction.py           ⏳ To create
│   ├── flux.py                     ⏳ To create
│   ├── fvm_solver.py               ⏳ To create
│   └── fvm_visualizer.py           ⏳ To create
├── compare_fdm_fvm.py              ⏳ To create
├── test_fvm_cavity.py              ⏳ To create
├── test_fvm_channel.py             ⏳ To create
└── README_FVM.md                   ⏳ To create
```

## Key Design Decisions

### Why Unstructured Meshes?
- **Flexibility**: Handle complex geometries naturally
- **Adaptivity**: Easy to refine locally
- **Generality**: Same code works for triangles, quads, polygons

### Why Cell-Centered FVM?
- **Simplicity**: Variables stored at cell centers
- **Conservation**: Natural conservation properties
- **Compatibility**: Easy to compare with FDM (also cell-centered)

### Why Least Squares Gradients?
- **Robustness**: Works on arbitrary mesh connectivity
- **Accuracy**: Second-order accurate on smooth meshes
- **Stability**: Weighted formulation improves conditioning

### Why Fractional Step Method?
- **Efficiency**: Decouples pressure and velocity
- **Simplicity**: Same method as FDM for fair comparison
- **Proven**: Well-established for incompressible flow

## Expected Outcomes

### FVM Advantages
- Handles complex geometries better than FDM
- Exact conservation of mass and momentum
- More flexible mesh adaptation

### FDM Advantages
- Simpler implementation
- Faster for structured grids
- Lower memory overhead

### Comparison Results
- Similar accuracy for simple geometries
- FVM superior for complex obstacles
- FDM faster for rectangular domains
- Both methods converge to same solution

## Next Steps for Implementation

1. **Immediate**: Implement `fvm/reconstruction.py`
   - Start with unlimited linear reconstruction
   - Add Barth-Jespersen limiter
   - Test on gradient test cases

2. **Next**: Implement `fvm/flux.py`
   - Convective flux with upwind scheme
   - Diffusive flux with face gradients
   - Test on 1D advection-diffusion

3. **Then**: Implement `fvm/fvm_solver.py`
   - Matrix assembly for momentum equations
   - Pressure Poisson solver
   - Time stepping loop
   - Test on lid-driven cavity

4. **Finally**: Create comparison framework
   - Run both FDM and FVM on Exp2.json
   - Generate side-by-side visualizations
   - Compute accuracy and performance metrics

## Timeline Estimate

- **Phase 1** (Core FVM): 3-4 hours
- **Phase 2** (Visualization/Testing): 2-3 hours
- **Phase 3** (Comparison): 1-2 hours
- **Phase 4** (Documentation): 1-2 hours

**Total**: 7-11 hours of development time

## References

- Ferziger & Peric: "Computational Methods for Fluid Dynamics"
- Moukalled et al.: "The Finite Volume Method in Computational Fluid Dynamics"
- Ghia et al. (1982): "High-Re solutions for incompressible flow using Navier-Stokes equations"
- Barth & Jespersen (1989): "The design and application of upwind schemes on unstructured meshes"

---

**Document Created**: 2026-04-18  
**Status**: Ready for execution  
**Next Action**: Implement `fvm/reconstruction.py`
