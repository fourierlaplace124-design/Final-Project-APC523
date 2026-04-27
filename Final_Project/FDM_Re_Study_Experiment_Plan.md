# FDM Experiment Plan for Flow Around a Fixed Irregular Obstacle

## 1. Project Scope

This experiment is designed as a simplified final project. The goal is to study how the flow field around a fixed regular hexagonal obstacle changes with Reynolds number when using the existing Finite Difference Method (FDM) solver.

To keep the problem focused and controllable, the study will:

- use one fixed obstacle geometry
- keep the obstacle position fixed
- keep the computational domain fixed
- keep the boundary conditions fixed
- keep the numerical method fixed
- vary only Reynolds number and grid resolution

This design reduces the number of variables and makes the numerical results easier to interpret.

## 2. Main Research Question

The core question of the experiment is:

How does the two-dimensional incompressible flow field around a fixed regular hexagonal object change as Reynolds number increases, and how sensitive are these results to grid resolution under the current FDM framework?

More specifically, the experiment is intended to answer the following:

1. How do velocity, pressure, streamlines, and wake structure change as Reynolds number increases?
2. For a fixed Reynolds number, how much do the predicted flow features depend on grid resolution?
3. Does the current FDM implementation show reasonable convergence trends on refined grids?
4. Near the upper end of the selected Reynolds-number range, does the solver become more sensitive to stability and mesh resolution?

## 3. Physical Model

The problem is a two-dimensional incompressible flow in a channel with a fixed regular hexagonal obstacle.

The study is not intended to cover:

- multiple obstacle shapes
- moving objects
- turbulence modeling
- very high-Reynolds-number unsteady flow as the primary objective
- comparison between FDM and FVM

Instead, the focus is deliberately narrow:

- one geometry
- one solver family
- a moderate Reynolds-number range
- four grid levels for each Reynolds number

## 4. Fixed Geometry

The obstacle will be represented by a fixed regular hexagon. The same geometry will be used in every simulation.

### 4.1 Recommended Obstacle Shape

A larger regular hexagon centered at `(4.0, 2.0)` is recommended:

```text
[(4.7500, 2.0000),
 (4.3750, 2.6495),
 (3.6250, 2.6495),
 (3.2500, 2.0000),
 (3.6250, 1.3505),
 (4.3750, 1.3505)]
```

### 4.2 Reason for This Choice

This shape is recommended because:

- it is visually cleaner and easier to interpret than the previous irregular polygon
- it is still simple and stable numerically
- it can be represented naturally using the current polygon-based obstacle workflow
- it avoids very sharp spikes or concave regions, which could introduce extra geometric discretization difficulty

### 4.3 Obstacle Characteristic Length

The characteristic length used in the Reynolds number definition is:

```text
L = 1.0
```

This is a practical choice for the present study because it keeps the Reynolds number definition simple and consistent across all cases.

### 4.4 Obstacle Position

The obstacle center is approximately located at:

```text
(4.0, 2.0)
```

This places the object:

- far enough from the inlet for the incoming flow to be clearly defined
- far enough from the outlet for a wake region to develop
- close to the middle of the channel height to maintain a symmetric placement with respect to the top and bottom walls

### 4.5 Geometry Verification

Before running simulations, the following checks should be performed:

1. visualize the obstacle on each grid to verify the staircase approximation quality
2. calculate the discretized obstacle area and compare it across grids
3. verify that the obstacle does not touch the domain boundaries
4. verify that the obstacle remains well separated from the top and bottom walls

## 5. Computational Domain

The computational domain will remain fixed for all cases:

```text
x in [0, 10]
y in [0, 4]
```

### 5.1 Reason for Domain Size

This domain is chosen because:

- the inflow region is long enough to provide a clean incoming flow
- the downstream region is long enough to capture wake development
- the vertical spacing above and below the obstacle is sufficient to show wall influence without making the domain unnecessarily large

## 6. Boundary Conditions

The same boundary conditions will be used in every simulation.

### 6.1 Inlet Boundary

- left boundary
- prescribed horizontal inflow velocity

Recommended inlet condition:

```text
u_in = 1.0
v_in = 0.0
```

### 6.2 Outlet Boundary

- right boundary
- outflow condition as implemented in the current solver

### 6.3 Top and Bottom Boundaries

- no-slip walls

### 6.4 Obstacle Boundary

- no-slip condition

### 6.5 Initial Conditions

All simulations should start from the same initial state:

```text
u(x, y, 0) = 1.0
v(x, y, 0) = 0.0
p(x, y, 0) = 0.0
```

This provides a consistent starting point for all cases.

## 7. Reynolds Number Definition

The experiment uses a constant inlet velocity and varies Reynolds number through the viscosity.

With:

- characteristic velocity: `U = 1.0`
- characteristic length: `L = 1.0`

the Reynolds number is:

```text
Re = U * L / nu = 1 / nu
```

So the viscosity for each Reynolds number is:

| Reynolds number | Viscosity nu |
|---|---|
| 20 | 0.05 |
| 40 | 0.025 |
| 80 | 0.0125 |
| 120 | 0.00833 |
| 160 | 0.00625 |
| 200 | 0.005 |

## 8. Reynolds Number Cases

The proposed Reynolds number set is:

- `Re = 20`
- `Re = 40`
- `Re = 80`
- `Re = 120`
- `Re = 160`
- `Re = 200`

### 8.1 Reason for These Values

These six cases are selected to better capture gradual changes in flow structure while keeping the study manageable:

- `Re = 20`: clear low-Re baseline
- `Re = 40`: early departure from strongly viscous behavior
- `Re = 80`: stronger wake development
- `Re = 120`: useful intermediate case near likely flow-pattern transition
- `Re = 160`: stronger inertial influence and greater numerical sensitivity
- `Re = 200`: upper-end case for this simplified study

This range is preferred over including much higher values such as `Re = 400`, because it still captures meaningful transitions in the flow while reducing computational cost and instability risk.

## 9. Grid Resolution Study

For each Reynolds number, four grid resolutions will be used.

### 9.1 Proposed Grid Set

- coarse grid: `80 x 32`
- medium-coarse grid: `120 x 48`
- medium-fine grid: `160 x 64`
- fine grid: `200 x 80`

### 9.2 Grid Design Principles

These grids are chosen to satisfy the following:

- all grids preserve approximately the same aspect ratio
- each refinement level is meaningfully finer than the previous one
- the total number of cases remains reasonable
- the finest grid is still realistic for a course project

### 9.3 Total Number of Simulations

The total experiment count is:

```text
6 Reynolds numbers x 4 grid levels = 24 simulations
```

Although the total number of runs is still `24`, the Reynolds-number range is more focused than before, so the overall study remains more coherent and practical.

## 10. Numerical Method

All simulations will use the same numerical framework.

### 10.1 Solver Type

- finite difference method

### 10.2 Governing Problem

- two-dimensional incompressible Navier-Stokes equations

### 10.3 Pressure-Velocity Coupling

- projection method / fractional step method as implemented in the current codebase

### 10.4 Spatial Discretization

Preferred default:

- central difference

### 10.5 Time Integration

- explicit Euler

### 10.6 Important Control Principle

To preserve a clean controlled experiment, the discretization scheme should remain the same across all cases.

That means:

- do not use one scheme for low Reynolds number and another scheme for high Reynolds number unless absolutely necessary
- if numerical instability forces a change of scheme, the same change should be applied to all cases

This is important because otherwise the study would mix the effect of Reynolds number with the effect of the numerical scheme.

## 11. Time-Step Strategy and Convergence

The time step must satisfy both CFL and diffusion stability constraints for explicit time integration, but the policy should remain simple enough to implement reliably.

### 11.1 Stability Conditions

For explicit Euler time integration with central difference spatial discretization:

**CFL condition**
```text
dt <= CFL * min(dx, dy) / U_max
```

Recommended:
```text
CFL = 0.5
```

**Diffusion stability condition**
```text
dt <= 0.25 * min(dx^2, dy^2) / nu
```

The actual time step should satisfy both limits.

### 11.2 Recommended Time-Step Policy

Instead of assigning a fully separate detailed time-step table for every Reynolds number, the study should use a simpler policy:

1. choose one initial `dt` for each grid level
2. check both stability limits
3. reduce `dt` only when the stability limits or residual behavior require it

Suggested starting values:

| Grid | Suggested initial dt |
|---|---|
| 80 x 32 | 0.0020 |
| 120 x 48 | 0.0015 |
| 160 x 64 | 0.0010 |
| 200 x 80 | 0.0008 |

These values are intentionally conservative and should be adjusted only when necessary.

### 11.3 Convergence Criteria

To keep the study manageable, the convergence analysis should be simple but still meaningful.

Primary convergence criterion:

```text
max(|u^(n+1) - u^n|, |v^(n+1) - v^n|) < 1e-6
```

Optional relative criterion:

```text
||u^(n+1) - u^n||_2 / ||u^n||_2 < 1e-5
```

If a case does not approach a clear steady state, then it should be run to a common physical time window such as:

```text
T = 8.0 to 12.0
```

and interpreted as a developing-flow case rather than a fully converged steady solution.

### 11.4 Monitoring Quantities

For all simulations, track the following during the run:

1. maximum velocity magnitude in the domain
2. maximum pressure in the domain
3. residual norm: `||u^(n+1) - u^n||_2`

These quantities are sufficient for basic convergence assessment and for detecting numerical instability early.

## 12. Controlled Variables

The following quantities are fixed in every simulation:

- obstacle geometry
- obstacle position
- computational domain
- inlet velocity
- boundary condition types
- numerical method
- visualization method
- output variables

The only intended variables are:

- Reynolds number
- grid resolution

This should be emphasized in the experimental design because it is the basis for interpreting the results.

## 13. Outputs for Every Simulation

Each simulation should generate the same types of outputs so that comparison is straightforward.

### 13.1 Required Flow Visualizations

For every case, generate:

1. velocity field plot
2. pressure field plot
3. streamline plot
4. vorticity plot

### 13.2 Required Quantitative Outputs

For every case, extract the following quantities:

1. maximum horizontal velocity magnitude
2. maximum vertical velocity magnitude
3. maximum and minimum pressure
4. centerline velocity profile downstream of the obstacle
5. approximate wake or recirculation length
6. final residual norm
7. number of time steps completed
8. total simulation time

### 13.3 Reason for These Outputs

These outputs are chosen because:

- velocity plots show acceleration and low-speed wake regions
- pressure plots show front-back pressure differences
- streamlines show separation and recirculation trends most clearly
- vorticity plots highlight shear layers and wake structure
- centerline profiles provide a simple quantitative comparison across cases
- wake length gives a compact measure of separation behavior
- residual history helps assess whether the solution is settling or still evolving

### 13.4 Data Storage Strategy

For each simulation, save:

1. final field data at the end of the run
2. time history data for maxima and residuals at regular intervals
3. final plots for every case
4. convergence data for all cases

Do not save full fields at every time step to conserve storage space.

## 14. Comparison Strategy

The results should be analyzed in two directions, with a light but necessary convergence analysis.

### 14.1 Comparison Across Grids at Fixed Reynolds Number

For one Reynolds number, compare the four grid levels and observe:

- whether the wake shape changes significantly
- whether streamlines become smoother
- whether pressure extremes shift noticeably
- whether the centerline velocity profile tends to stabilize
- whether the coarse-grid result is qualitatively different from the finer-grid result

### 14.2 Simplified Convergence Analysis

For key quantities such as wake length, maximum velocity, and pressure extrema:

1. compare values across the four grids
2. check whether the medium-fine and fine grids are close
3. compute relative differences between the two finest grids

This provides a practical convergence check without turning the project into a full verification study.

### 14.3 Comparison Across Reynolds Numbers at Fixed Grid Level

For one chosen grid level, preferably `160 x 64`, compare different Reynolds numbers and observe:

- whether wake length increases
- whether separation becomes more pronounced
- whether vorticity becomes stronger
- whether the pressure difference around the obstacle increases
- whether the solution becomes more difficult to settle numerically

Plot the following as functions of Reynolds number:

1. wake length
2. maximum velocity
3. pressure extrema

## 15. Recommended Result Organization

When writing the final report or presentation, the results should be organized to clearly demonstrate both grid sensitivity and Reynolds-number effects.

Recommended structure:

1. **Pilot Study**
   - show `Re = 20`, grid `160 x 64` as baseline case
   - verify solver stability and boundary condition implementation
   - establish visualization standards

2. **Grid Sensitivity Study**
   - present all four grids for one representative case such as `Re = 120`
   - discuss mesh sensitivity
   - identify a practical reference grid for the Reynolds-number comparison

3. **Reynolds Number Progression at Fixed Grid**
   - compare `Re = 20, 40, 80, 120, 160, 200` side by side on `160 x 64`
   - show the progression from viscous-dominated to stronger wake-dominated flow
   - plot wake length and extrema versus Reynolds number

4. **Upper-End Reynolds Number Check**
   - show all four grids for `Re = 200`
   - discuss numerical sensitivity and possible convergence difficulty

5. **Summary Comparison**
   - create a compact table of key results for all 24 cases
   - identify where mesh convergence appears acceptable
   - discuss remaining limitations and practical conclusions

## 16. File Naming Convention

To avoid confusion later, a consistent naming convention is recommended.

### 16.1 Image Naming

Examples:

```text
Re20_N80x32_velocity.png
Re20_N80x32_pressure.png
Re20_N80x32_streamlines.png
Re20_N80x32_vorticity.png
```

### 16.2 Summary Tables

Examples:

```text
summary_Re20.csv
summary_all_cases.csv
```

### 16.3 Visualization Standards

To enable direct comparison across cases:

1. use consistent colorbar ranges for each field type across cases where possible
2. use the same streamline density and plotting parameters
3. save all figures at the same resolution
4. include the obstacle outline in all field plots

## 17. Expected Physical Trends

The experiment is expected to show the following trends as Reynolds number increases:

- stronger asymmetry between front and rear pressure regions
- longer and more pronounced wake region
- stronger shear layers and vorticity concentration
- more visible streamline deflection around the obstacle
- increased sensitivity to grid resolution

For a fixed Reynolds number, as the grid is refined, the expected trends are:

- clearer wake boundaries
- smoother streamline patterns
- more stable pressure and velocity extrema
- reduced geometry stair-step error

These are expectations only and should not be treated as confirmed conclusions until simulations are completed.

## 18. Risks and Mitigation

The experiment design should acknowledge the following limitations and mitigation strategies in advance.

### 18.1 Geometry Representation Error

The obstacle is represented on a Cartesian grid through obstacle marking. Therefore, the numerical boundary is a staircase approximation of the polygon rather than a perfectly smooth interface.

**Impact**

- geometric approximation error may remain visible on coarse grids

**Mitigation**

- compare obstacle shape on all four grids
- report discretized obstacle area
- rely more heavily on the two finest grids for interpretation

### 18.2 Stability at Higher Reynolds Number

For larger Reynolds numbers, the combination of explicit time stepping and fixed-grid FDM becomes more sensitive to time-step choice and mesh resolution.

**Impact**

- upper-end cases may converge slowly or show oscillatory behavior

**Mitigation**

- use conservative initial time steps
- monitor residuals and maximum velocity during runs
- reduce `dt` if instability appears
- if necessary, shorten the formal Reynolds-number range during execution, but document the reason clearly

### 18.3 Scope Limitation

This experiment is intended to study trends and comparative behavior within a course project setting. It is not designed as a benchmark-grade CFD validation study.

**Implications**

- no experimental validation dataset is required
- no full verification framework is required
- conclusions should be framed as numerical trends within the current solver setup

### 18.4 Interpretation Limitation

If differences between coarse and fine grids remain large, the conclusion should emphasize mesh sensitivity rather than making overly strong physical claims.

**Guideline**

- use the finest two grids as the main reference for interpretation

## 19. Proposed Report Language

The following paragraph can serve as a draft for the methodology section of the final report:

> This study considers two-dimensional incompressible flow past a fixed regular hexagonal obstacle in a channel. The obstacle geometry and location are kept constant in all simulations. The incompressible Navier-Stokes equations are solved using a finite difference method with a projection-based fractional step approach. Central differences are used for spatial discretization and explicit Euler for time integration. The Reynolds number is varied by changing the kinematic viscosity while keeping the inlet velocity fixed at `U = 1.0`. Six Reynolds numbers, `20`, `40`, `80`, `120`, `160`, and `200`, are considered in order to capture gradual changes in flow structure while keeping the study computationally manageable. For each Reynolds number, four grid resolutions, `80 x 32`, `120 x 48`, `160 x 64`, and `200 x 80`, are tested to examine mesh sensitivity and convergence trends. All other modeling choices, including the computational domain, obstacle geometry, and boundary conditions, are held fixed so that the observed differences can be attributed primarily to Reynolds number and grid resolution.

## 20. Items for Later Review

Before implementation begins, the following items should be reviewed and approved:

1. whether the proposed regular hexagon should be used without modification
2. whether the computational domain should remain `10 x 4`
3. whether the Reynolds number set should remain `20, 40, 80, 120, 160, 200`
4. whether the four grid levels should remain `80 x 32`, `120 x 48`, `160 x 64`, and `200 x 80`
5. whether the discretization scheme should be fixed as central difference for all cases
6. whether the required outputs should include velocity, pressure, streamlines, vorticity, wake length, and centerline velocity profiles
7. whether the time-step strategy based on CFL and diffusion stability is acceptable
8. whether the convergence criteria and fallback finite-time stopping rule are appropriate

## 20.5 Pre-Implementation Checklist

Before running the full experiment, complete the following:

1. **Pilot run**
   - execute `Re = 20`, grid `80 x 32`
   - verify solver runs without errors
   - verify boundary conditions are correctly implemented
   - verify output files are generated properly

2. **Geometry verification**
   - plot obstacle on all four grids
   - measure discretized obstacle area on each grid
   - verify clearance from walls

3. **Stability test**
   - run `Re = 200`, grid `200 x 80` for a short time window
   - verify that the recommended time step maintains stability
   - check CFL number during simulation

4. **Post-processing setup**
   - prepare scripts for extracting wake length
   - prepare visualization templates with consistent formatting

## 21. Final Summary

This experiment plan defines a tightly controlled and manageable study:

- one fixed regular hexagonal obstacle
- one fixed channel geometry
- one FDM solver with consistent discretization
- six Reynolds numbers (`20, 40, 80, 120, 160, 200`)
- four grid resolutions per Reynolds number
- twenty-four simulations in total

The design is intentionally simple so that the final conclusions can be clear, focused, and supported by systematic comparisons.

**Key features of the simplified design**

1. the Reynolds-number range is chosen to better resolve gradual flow-state changes
2. convergence analysis is retained in a simplified and practical form
3. risk mitigation remains part of the plan
4. outputs are focused on quantities that are easier to extract reliably
5. pilot verification is included before the full run set

**Expected outcomes**

- quantitative understanding of how wake growth and separation depend on Reynolds number
- assessment of grid sensitivity for this geometry and solver
- identification of the Reynolds-number range where the current FDM approach remains practically reliable
- documentation of numerical challenges near the upper end of the selected Reynolds-number band

**Success criteria**

- all 24 simulations complete without catastrophic instability
- the two finest grids show reasonably close results for the mid-range cases
- clear physical trends are observable in wake length and field extrema versus Reynolds number
- the upper-end cases remain interpretable even if they are slower to converge

## 22. Program Architecture for Implementation

This section describes how the experiment plan should be translated into a practical software structure using the existing `FlowSimulator` codebase.

The main idea is:

- keep the current FDM core modules as the numerical foundation
- add a lightweight experiment layer around them
- separate configuration, case construction, running, metrics extraction, and output management

This approach minimizes unnecessary rewrites and makes the final experiment easier to execute, debug, and extend.

## 23. Overall Design Principle

The implementation should follow a layered structure:

1. configuration layer
2. geometry and mesh layer
3. solver execution layer
4. metrics and convergence layer
5. output and batch orchestration layer

This separation is important because the project now has two different goals:

- solving one flow case numerically
- running a systematic experiment over many cases

The current files `mesh_generator.py`, `solver.py`, and `visualizer.py` are suitable for the first goal, but not yet sufficient for the second one. Therefore, the recommended strategy is to keep those files as the computational core and build an experiment framework around them.

## 24. Recommended Directory Structure

The following structure is recommended inside `FlowSimulator`:

```text
FlowSimulator/
├── main.py
├── mesh_generator.py
├── solver.py
├── visualizer.py
├── experiments/
│   ├── __init__.py
│   ├── experiment_config.py
│   ├── geometry_library.py
│   ├── case_builder.py
│   ├── case_runner.py
│   ├── metrics.py
│   ├── convergence.py
│   ├── report_writer.py
│   └── batch_run.py
├── configs/
│   ├── base_experiment.json
│   └── irregular_obstacle_case.json
└── outputs/
```

This structure keeps the experiment-related logic separate from the original GUI and single-case scripts.

## 25. Role of Existing Core Files

The current core files should be reused rather than replaced.

### 25.1 `mesh_generator.py`

This file should remain the base implementation for:

- creating the structured Cartesian mesh
- storing field variables
- marking obstacle, inlet, and outlet regions

It should continue to act as the underlying mesh data structure.

### 25.2 `solver.py`

This file should remain the base implementation for:

- convection term calculation
- diffusion term calculation
- pressure Poisson solve
- velocity correction
- one-step time advancement

It should continue to act as the numerical solver core for a single case.

### 25.3 `visualizer.py`

This file should remain the base implementation for:

- velocity field plotting
- pressure field plotting
- streamline plotting
- vorticity plotting

It should continue to act as the low-level visualization module.

### 25.4 Why a New Experiment Layer Is Needed

The current codebase is mainly organized for:

- GUI interaction
- single configuration runs
- example scripts

The experiment in this project requires additional capabilities:

- generating many standardized cases
- assigning Reynolds number and grid settings automatically
- running batches of simulations
- collecting residual histories
- extracting metrics
- organizing results into a structured output directory

These responsibilities should not be pushed directly into the existing core files. They should be implemented in a new experiment layer.

## 26. Configuration Layer

The configuration layer should define all fixed settings and sweep parameters in one place.

Recommended file:

- `experiments/experiment_config.py`

### 26.1 Responsibilities

This module should define:

- domain size
- obstacle polygon coordinates
- inlet velocity
- Reynolds number list
- grid resolution list
- solver scheme
- default time-step values
- convergence tolerance
- fallback final-time limit
- output frequency

### 26.2 Suggested Objects

This layer should expose small structured objects such as:

- `GeometryConfig`
- `SolverConfig`
- `SweepConfig`
- `ExperimentConfig`

These objects can be implemented either as dictionaries or as data classes. Data classes are preferred if the codebase is being expanded in a more structured way.

## 27. Geometry and Mesh Layer

The geometry and mesh layer should convert one experimental specification into a concrete computational mesh.

Recommended files:

- `experiments/geometry_library.py`
- `experiments/case_builder.py`

### 27.1 `geometry_library.py`

This file should store reusable geometry definitions, especially:

- the fixed regular hexagonal obstacle
- any helper functions for translating or scaling polygon coordinates if needed later

### 27.2 `case_builder.py`

This file should create a mesh for one experiment case.

Its responsibilities should include:

- reading one case specification
- creating a `FiniteDifferenceMesh`
- marking the obstacle region
- marking inlet and outlet regions
- applying standard boundary-condition initialization
- validating geometry placement

### 27.3 Geometry Validation Tasks

Before a case is run, the builder should check:

1. whether the obstacle lies fully inside the domain
2. whether the obstacle touches any boundary
3. whether the discretized obstacle is non-empty
4. whether the obstacle remains reasonably separated from top and bottom walls

This is the first line of risk mitigation in the software architecture.

## 28. Solver Execution Layer

The solver execution layer should manage the actual numerical run for a single case.

Recommended file:

- `experiments/case_runner.py`

### 28.1 Why This Layer Should Exist

The current `solver.py` is mainly a numerical kernel. It advances the solution and stores fields, but it does not yet manage the experimental logic needed for:

- convergence monitoring
- adaptive stopping
- residual recording
- time-step fallback
- unstable-run detection

These responsibilities should be handled by a wrapper layer rather than being mixed into the low-level solver routines.

### 28.2 Responsibilities of `case_runner.py`

This module should:

1. receive a complete case specification
2. compute the corresponding viscosity from Reynolds number
3. assign the initial time step based on the grid
4. create the solver object
5. advance the solution step by step
6. monitor convergence quantities
7. stop when convergence is reached or when the fallback physical time limit is reached
8. detect numerical failure such as NaN or blow-up
9. optionally retry with a smaller `dt`

### 28.3 Suggested Control Logic

For each case, the logic should follow this pattern:

1. initialize mesh and fields
2. build solver with case parameters
3. advance one step
4. compute residual and field extrema
5. save monitoring data
6. check stopping criteria
7. if unstable, reduce `dt` and restart or mark the case as failed

This structure keeps the implementation robust and easy to debug.

## 29. Metrics and Convergence Layer

This layer is responsible for converting raw simulation fields into quantities that can be compared across cases.

Recommended files:

- `experiments/metrics.py`
- `experiments/convergence.py`

### 29.1 `metrics.py`

This module should extract the main quantities required by the experiment:

- maximum horizontal velocity magnitude
- maximum vertical velocity magnitude
- maximum pressure
- minimum pressure
- centerline velocity profile
- wake length or recirculation length
- residual history summary

Recommended core functions:

- `compute_field_extrema(mesh)`
- `compute_centerline_profile(mesh, y0=2.0)`
- `estimate_wake_length(mesh, y0=2.0)`
- `compute_vorticity_field(mesh)`

### 29.2 `convergence.py`

This module should implement the simplified convergence analysis required by the experiment.

Its responsibilities should include:

- grouping cases by Reynolds number
- comparing quantities across four grid levels
- computing relative differences between the finest two grids
- generating a convergence summary table

This should remain lightweight. A full verification framework is not required for the present project.

## 30. Output and Reporting Layer

The output layer should organize case results so that later comparison and report writing become easy.

Recommended file:

- `experiments/report_writer.py`

### 30.1 Responsibilities

This module should:

- save plots for each case
- save metric tables for each case
- save residual histories
- write a compact JSON or CSV summary
- create a batch-level summary file for all 24 cases

### 30.2 Recommended Output Structure

Each case should have its own output folder:

```text
outputs/
└── Re120_N160x64/
    ├── velocity.png
    ├── pressure.png
    ├── streamlines.png
    ├── vorticity.png
    ├── residual_history.csv
    ├── centerline_profile.csv
    ├── case_metrics.json
    └── case_config.json
```

This makes the results easy to inspect manually and easy to use later in the final report.

## 31. Batch Orchestration Layer

The batch orchestration layer should control the entire sweep over Reynolds number and grid resolution.

Recommended file:

- `experiments/batch_run.py`

### 31.1 Responsibilities

This module should:

1. load the experiment configuration
2. enumerate all case combinations
3. build the mesh for each case
4. run the solver for each case
5. extract metrics
6. save figures and tables
7. continue to the next case even if one case fails
8. generate final summary tables

### 31.2 Suggested Case Object Design

The implementation should define small objects such as:

- `CaseSpec`
- `CaseResult`
- `BatchResult`

Suggested meanings:

- `CaseSpec`: one experiment case, for example `Re = 120`, `nx = 160`, `ny = 64`
- `CaseResult`: run status, convergence status, metrics, and output paths for one case
- `BatchResult`: collection of all case results and batch-level summaries

## 32. Recommended Data Flow

The full experiment should follow the workflow below:

1. `batch_run.py` loads the experiment configuration
2. all Reynolds number and grid combinations are expanded into case specifications
3. `case_builder.py` constructs the mesh and marks geometry for one case
4. `case_runner.py` advances the numerical solution and records monitoring data
5. `metrics.py` extracts the comparison quantities
6. `visualizer.py` and `report_writer.py` save figures and structured outputs
7. `convergence.py` compares the four grids for each Reynolds number
8. a final batch summary is written to disk

This pipeline directly mirrors the logic of the experimental design.

## 33. Stop Conditions in the Program

Because convergence is one of the key parts of the experiment, stopping logic should be built explicitly into the program structure.

Each run should support two stopping modes:

### 33.1 Steady-State Mode

Stop when the residual criterion is satisfied:

```text
max(|u^(n+1) - u^n|, |v^(n+1) - v^n|) < tolerance
```

### 33.2 Fallback Final-Time Mode

If a case does not settle clearly, stop when:

```text
t >= T_end
```

and mark the case as:

- `reached_final_time`
- not fully converged

This is important for keeping the batch run manageable.

## 34. Risk Mitigation in the Program Design

The software architecture should reflect the risk-mitigation strategy described earlier in the experiment plan.

### 34.1 Geometry Risk

Handled in:

- `case_builder.py`

By:

- checking obstacle placement
- checking discretized obstacle quality

### 34.2 Numerical Stability Risk

Handled in:

- `case_runner.py`

By:

- monitoring residual growth
- detecting NaN values
- reducing `dt` when needed
- marking failed runs without stopping the entire batch

### 34.3 Interpretation Risk

Handled in:

- `convergence.py`
- `report_writer.py`

By:

- highlighting differences between the finest grids
- clearly reporting whether a case converged, reached final time, or failed

## 35. Minimal First Implementation

To avoid overengineering, the first practical implementation can be limited to the following new files:

```text
experiments/
├── experiment_config.py
├── geometry_library.py
├── case_builder.py
├── case_runner.py
├── metrics.py
└── batch_run.py
```

This minimal version is already sufficient to:

- generate all 24 cases
- run the solver
- save the required figures
- compute the main metrics
- perform a basic convergence comparison

Additional files such as `convergence.py` and `report_writer.py` can be added afterward if needed.

## 36. Final Architectural Summary

The recommended implementation strategy is:

- keep `mesh_generator.py`, `solver.py`, and `visualizer.py` as the numerical core
- add a new `experiments/` layer around them
- separate single-case solving from multi-case experiment management
- organize outputs so that the final report can be produced efficiently

In one sentence, the software architecture should treat the current codebase as a CFD engine and build a lightweight experimental framework on top of it.
