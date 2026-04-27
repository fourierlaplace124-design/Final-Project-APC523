"""
Batch Experiment Manager
Automates running 24 simulation cases for Reynolds number study
"""

import os
import json
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import csv
from collections import defaultdict

from mesh_generator import FiniteDifferenceMesh
from solver import NavierStokesSolver
from visualizer import FlowVisualizer
from convergence_analysis import GridConvergenceAnalyzer
from scipy.interpolate import griddata
from fvm.mesh_generators import MeshGenerator
from fvm.fvm_solver import FVMSolver
from fvm.fvm_visualizer import FVMVisualizer
from fvm.gradient import compute_gradients_least_squares


class BatchExperimentManager:
    """
    Manage batch experiments for Reynolds number study
    """

    def __init__(self, output_dir='results', enable_fvm_baseline=True,
                 fvm_baseline_resolution=(120, 48), fvm_baseline_steps=80,
                 fvm_cfl_max=0.02):
        """
        Initialize batch experiment manager

        Parameters:
            output_dir: Directory to store all results
            enable_fvm_baseline: Run one FVM baseline before each Reynolds number
            fvm_baseline_resolution: Fine FVM grid used as cross-method baseline
            fvm_baseline_steps: Number of FVM time steps per Reynolds number
            fvm_cfl_max: CFL number used by the FVM solver
        """
        self.output_dir = output_dir
        self.results_summary = []
        self.fvm_baselines = {}
        self.inlet_velocity = 1.0
        self.reference_length = 2.0  # backward-facing-step height
        self.convergence_tolerance = 1e-6
        self.cd_convergence_tolerance = 0.01
        self.cd_convergence_window_time = 5.0
        self.enable_fvm_baseline = enable_fvm_baseline
        self.fvm_baseline_resolution = fvm_baseline_resolution
        self.fvm_baseline_steps = fvm_baseline_steps
        self.fvm_cfl_max = fvm_cfl_max

        # Create output directory structure
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'figures'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'data'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'history'), exist_ok=True)

    def create_obstacle_geometry(self):
        """
        Create the solid region for a backward-facing step.

        The channel is [0, 10] x [0, 4].  The upstream lower region
        [0, 4] x [0, 2] is solid, producing a backward-facing step at x = 4.

        Returns: numpy array of step vertices
        """
        step_vertices = np.array([
            [0.0, 0.0],
            [4.0, 0.0],
            [4.0, 2.0],
            [0.0, 2.0],
        ])

        return step_vertices

    def create_mesh(self, nx, ny):
        """
        Create mesh with fixed backward-facing-step geometry

        Parameters:
            nx, ny: Grid resolution

        Returns:
            FiniteDifferenceMesh object
        """
        # Fixed domain from experiment plan
        domain = [0, 10, 0, 4]  # [x_min, x_max, y_min, y_max]

        mesh = FiniteDifferenceMesh(nx, ny, domain)

        # Mark channel boundaries.  The left boundary is made an inlet only
        # after the solid step is marked below.
        mesh.cell_type[:, -1] = 3
        mesh.cell_type[0, :] = 4
        mesh.cell_type[-1, :] = 4

        # Add backward-facing step as a solid region.
        step = self.create_obstacle_geometry()
        mesh.mark_obstacle(step)

        # Inlet is the open upper part of the left boundary.
        inlet_mask = (mesh.Y[:, 0] >= 2.0) & (mesh.cell_type[:, 0] != 4)
        mesh.cell_type[inlet_mask, 0] = 2

        # Set boundary conditions
        inlet_velocity = self.inlet_velocity

        # Initialize the fluid with a uniform horizontal flow.
        fluid_mask = (mesh.cell_type == 0)
        mesh.u[fluid_mask] = inlet_velocity
        mesh.v[fluid_mask] = 0.0

        # Walls should remain no-slip from the start.
        wall_mask = (mesh.cell_type == 4)
        mesh.u[wall_mask] = 0.0
        mesh.v[wall_mask] = 0.0

        mesh.set_boundary_conditions(inlet_velocity=inlet_velocity)

        return mesh

    def get_viscosity(self, reynolds_number):
        """
        Compute kinematic viscosity from Reynolds number.

        For the backward-facing-step case, Re is based on the inlet speed and
        the step height, matching the COMSOL setup:

            Re = U * h / nu

        with U = 1.0 and h = 2.0.
        """
        return self.inlet_velocity * self.reference_length / reynolds_number

    def get_time_step(self, nx, ny, reynolds_number):
        """
        Get recommended time step based on grid and Reynolds number

        Uses stability conditions from experiment plan
        """
        domain = [0, 10, 0, 4]
        dx = (domain[1] - domain[0]) / nx
        dy = (domain[3] - domain[2]) / ny

        # CFL condition: dt <= CFL * min(dx, dy) / U_max
        # Assume U_max ~ 2 * U_inlet for safety
        cfl_dt = 0.5 * min(dx, dy) / (2.0 * self.inlet_velocity)

        # Diffusion stability: dt <= 0.25 * min(dx^2, dy^2) / nu
        nu = self.get_viscosity(reynolds_number)
        diff_dt = 0.25 * min(dx**2, dy**2) / nu

        # Use the more restrictive condition
        dt = min(cfl_dt, diff_dt)

        return dt

    def run_fvm_baseline(self, reynolds_number):
        """
        Run one fine-grid FVM baseline for the given Reynolds number.

        The baseline is an independent numerical reference, not an exact
        solution. It uses the same channel, inlet velocity, viscosity, and
        backward-facing-step geometry as the FDM cases.
        """
        nx, ny = self.fvm_baseline_resolution
        case_name = f"FVM_baseline_Re{reynolds_number}_N{nx}x{ny}"

        print("\n" + "=" * 70)
        print(f"Running FVM baseline: {case_name}")
        print("=" * 70)

        domain = [0, 10, 0, 4]
        obstacle = self.create_obstacle_geometry()
        nu = self.get_viscosity(reynolds_number)

        mesh = MeshGenerator.generate_channel_with_polygon_obstacle(
            channel_length=domain[1] - domain[0],
            channel_height=domain[3] - domain[2],
            obstacle_vertices=obstacle,
            nx=nx,
            ny=ny
        )

        solver = FVMSolver(mesh, viscosity=nu, density=1.0)
        solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)
        solver.set_boundary_conditions(inlet_velocity=(self.inlet_velocity, 0.0), outlet_pressure=0.0)
        solver.run(
            n_steps=self.fvm_baseline_steps,
            output_interval=max(1, self.fvm_baseline_steps // 10),
            cfl_max=self.fvm_cfl_max
        )

        compute_gradients_least_squares(mesh)

        fluid_cells = [cell for cell in mesh.cells if cell.cell_type == 'fluid']
        centers = np.array([cell.center for cell in fluid_cells])
        u_vals = np.array([cell.u for cell in fluid_cells])
        v_vals = np.array([cell.v for cell in fluid_cells])
        p_vals = np.array([cell.p for cell in fluid_cells])
        speed_vals = np.sqrt(u_vals**2 + v_vals**2)

        baseline = {
            'case_name': case_name,
            'reynolds': reynolds_number,
            'nx': nx,
            'ny': ny,
            'nu': nu,
            'reference_length': self.reference_length,
            'inlet_velocity': self.inlet_velocity,
            'n_steps': self.fvm_baseline_steps,
            'final_time': solver.time,
            'n_cells': mesh.n_cells,
            'n_fluid_cells': len(fluid_cells),
            'n_obstacle_faces': len(mesh.boundary_faces.get('obstacle', [])),
            'max_u': float(np.max(np.abs(u_vals))),
            'max_v': float(np.max(np.abs(v_vals))),
            'max_speed': float(np.max(speed_vals)),
            'max_p': float(np.max(p_vals)),
            'min_p': float(np.min(p_vals)),
            'centers': centers,
            'u': u_vals,
            'v': v_vals,
            'p': p_vals,
            'speed': speed_vals,
            'mesh': mesh
        }

        self.fvm_baselines[reynolds_number] = baseline
        self._save_fvm_baseline_plots(baseline)

        print(f"\nFVM baseline {case_name} completed")
        print(f"  Fluid cells: {baseline['n_fluid_cells']}")
        print(f"  Obstacle faces: {baseline['n_obstacle_faces']}")
        print(f"  max_speed: {baseline['max_speed']:.6f}")

        return baseline

    def _save_fvm_baseline_plots(self, baseline):
        """
        Save FVM baseline plots for later visual comparison.
        """
        fig_dir = os.path.join(self.output_dir, 'figures')
        vis = FVMVisualizer(baseline['mesh'])
        case_name = baseline['case_name']

        fig, ax = vis.plot_velocity_field(show_mesh=False)
        plt.savefig(os.path.join(fig_dir, f'{case_name}_velocity.png'), dpi=150, bbox_inches='tight')
        plt.close()

        fig, ax = vis.plot_pressure_field(show_mesh=False)
        plt.savefig(os.path.join(fig_dir, f'{case_name}_pressure.png'), dpi=150, bbox_inches='tight')
        plt.close()

    def _compute_fdm_vs_fvm_errors(self, mesh, fvm_baseline):
        """
        Compare one FDM result against an FVM baseline on the FDM grid.
        """
        if fvm_baseline is None:
            return {}

        fluid_mask = (mesh.cell_type == 0)
        sample_points = np.column_stack((mesh.X[fluid_mask], mesh.Y[fluid_mask]))
        if sample_points.size == 0:
            return {}

        fdm_speed = np.sqrt(mesh.u[fluid_mask]**2 + mesh.v[fluid_mask]**2)
        fdm_u = mesh.u[fluid_mask]
        fdm_v = mesh.v[fluid_mask]
        fdm_p = mesh.p[fluid_mask]

        centers = fvm_baseline['centers']
        fvm_u = griddata(centers, fvm_baseline['u'], sample_points, method='linear')
        fvm_v = griddata(centers, fvm_baseline['v'], sample_points, method='linear')
        fvm_p = griddata(centers, fvm_baseline['p'], sample_points, method='linear')
        fvm_speed = griddata(centers, fvm_baseline['speed'], sample_points, method='linear')

        valid = ~(np.isnan(fvm_u) | np.isnan(fvm_v) | np.isnan(fvm_p) | np.isnan(fvm_speed))
        if not np.any(valid):
            return {}

        # Pressure has an arbitrary reference level, so remove the mean before
        # comparing pressure fields.
        fdm_p_centered = fdm_p[valid] - np.mean(fdm_p[valid])
        fvm_p_centered = fvm_p[valid] - np.mean(fvm_p[valid])

        return {
            'fvm_baseline_case': fvm_baseline['case_name'],
            'fvm_baseline_nx': fvm_baseline['nx'],
            'fvm_baseline_ny': fvm_baseline['ny'],
            'fvm_baseline_steps': fvm_baseline['n_steps'],
            'fvm_baseline_final_time': fvm_baseline['final_time'],
            'fvm_baseline_max_speed': fvm_baseline['max_speed'],
            'error_l2_u_vs_fvm': self._relative_l2_error(fdm_u[valid], fvm_u[valid]),
            'error_l2_v_vs_fvm': self._relative_l2_error(fdm_v[valid], fvm_v[valid]),
            'error_l2_speed_vs_fvm': self._relative_l2_error(fdm_speed[valid], fvm_speed[valid]),
            'error_l2_pressure_vs_fvm': self._relative_l2_error(fdm_p_centered, fvm_p_centered),
            'error_max_speed_vs_fvm': self._relative_error(
                float(np.max(fdm_speed)), fvm_baseline['max_speed']
            ),
            'fvm_comparison_points': int(np.sum(valid))
        }

    def _relative_l2_error(self, value, reference_value):
        """
        Compute relative L2 error against a reference array.
        """
        denominator = np.linalg.norm(reference_value)
        if denominator < 1e-14:
            return None
        return float(np.linalg.norm(value - reference_value) / denominator)

    def _compute_conservation_diagnostics(self, mesh):
        """
        Compute mass-conservation diagnostics for the FDM solution.

        The two-dimensional flow rate is evaluated as the line integral of the
        horizontal velocity over the inlet and outlet boundaries.
        """
        inlet_mask = (mesh.cell_type == 2)
        outlet_mask = (mesh.cell_type == 3)

        def boundary_flux(mask):
            if not np.any(mask):
                return None, None
            u_values = mesh.u[mask]
            return float(np.sum(u_values) * mesh.dy), float(np.mean(u_values))

        flux_in, mean_u_in = boundary_flux(inlet_mask)
        flux_out, mean_u_out = boundary_flux(outlet_mask)
        flux_in_target = self.inlet_velocity * self.reference_length

        flux_imbalance = None
        flux_imbalance_relative = None
        if flux_in is not None and flux_out is not None:
            flux_imbalance = flux_out - flux_in
            flux_imbalance_relative = abs(flux_imbalance) / max(abs(flux_in), 1e-14)

        div_l2 = None
        div_max = None
        if mesh.nx > 2 and mesh.ny > 2:
            interior = np.s_[1:-1, 1:-1]
            fluid = (mesh.cell_type[interior] == 0)
            if np.any(fluid):
                divergence = (
                    (mesh.u[1:-1, 2:] - mesh.u[1:-1, :-2]) / (2 * mesh.dx)
                    + (mesh.v[2:, 1:-1] - mesh.v[:-2, 1:-1]) / (2 * mesh.dy)
                )
                div_values = divergence[fluid]
                div_l2 = float(np.sqrt(np.mean(div_values**2)))
                div_max = float(np.max(np.abs(div_values)))

        return {
            'flux_in': flux_in,
            'flux_in_target': flux_in_target,
            'flux_out': flux_out,
            'flux_imbalance': flux_imbalance,
            'flux_imbalance_relative': flux_imbalance_relative,
            'mean_u_inlet': mean_u_in,
            'mean_u_outlet': mean_u_out,
            'divergence_l2': div_l2,
            'divergence_max': div_max,
        }

    def run_single_case(self, reynolds_number, nx, ny, max_time=20.0,
                        fvm_baseline=None, spatial_scheme='中心差分'):
        """
        Run a single simulation case

        Parameters:
            reynolds_number: Reynolds number
            nx, ny: Grid resolution
            max_time: Maximum simulation time

        Returns:
            dict: Simulation results
        """
        case_name = f"Re{reynolds_number}_N{nx}x{ny}"
        print("\n" + "=" * 70)
        print(f"Running case: {case_name}")
        print("=" * 70)

        # Create mesh
        mesh = self.create_mesh(nx, ny)

        # Setup flow parameters
        nu = self.get_viscosity(reynolds_number)
        dt = self.get_time_step(nx, ny, reynolds_number)

        flow_params = {
            'reynolds': reynolds_number,
            'viscosity': nu,
            'dt': dt,
            'inlet_velocity': self.inlet_velocity
        }

        solver_params = {
            'spatial_scheme': spatial_scheme,
            'temporal_scheme': '显式欧拉',
            'convergence_tolerance': self.convergence_tolerance,
            'cd_convergence_tolerance': self.cd_convergence_tolerance,
            'cd_convergence_window_time': self.cd_convergence_window_time,
            'max_iterations': 100000,
            'check_convergence_interval': 10
        }

        # Create solver
        solver = NavierStokesSolver(mesh, flow_params, solver_params)

        # Run simulation
        output_interval = 100
        result = solver.run_simulation(
            total_time=max_time,
            output_interval=output_interval,
            convergence_check=True
        )

        # Export time history
        history_file = os.path.join(self.output_dir, 'history', f'{case_name}_history.csv')
        solver.export_history(history_file)

        # Generate visualizations
        vis = FlowVisualizer(mesh)

        # Save all plots
        fig_dir = os.path.join(self.output_dir, 'figures')

        # Velocity field
        fig, ax = vis.plot_velocity_field(skip=max(1, nx//40))
        plt.savefig(os.path.join(fig_dir, f'{case_name}_velocity.png'), dpi=150, bbox_inches='tight')
        plt.close()

        # Pressure field
        fig, ax = vis.plot_pressure_field()
        plt.savefig(os.path.join(fig_dir, f'{case_name}_pressure.png'), dpi=150, bbox_inches='tight')
        plt.close()

        # Streamlines
        fig, ax = vis.plot_streamlines(density=1.0)
        plt.savefig(os.path.join(fig_dir, f'{case_name}_streamlines.png'), dpi=150, bbox_inches='tight')
        plt.close()

        # Vorticity
        fig, ax = vis.plot_vorticity()
        plt.savefig(os.path.join(fig_dir, f'{case_name}_vorticity.png'), dpi=150, bbox_inches='tight')
        plt.close()

        # Compute additional quantities
        max_u = np.max(np.abs(mesh.u))
        max_v = np.max(np.abs(mesh.v))
        max_p = np.max(mesh.p)
        min_p = np.min(mesh.p)

        # Store results
        case_result = {
            'case_name': case_name,
            'reynolds': reynolds_number,
            'nx': nx,
            'ny': ny,
            'dx': mesh.dx,
            'dy': mesh.dy,
            'dt': dt,
            'nu': nu,
            'reference_length': self.reference_length,
            'inlet_velocity': self.inlet_velocity,
            'converged': result['converged'],
            'diverged': result['diverged'],
            'final_time': result['final_time'],
            'final_steps': result['final_steps'],
            'final_residual': result['final_residual'],
            'convergence_reason': result.get('convergence_reason', ''),
            'final_cd_relative_change': result.get('final_cd_relative_change'),
            'C_d': result['final_C_d'],
            'C_l': result['final_C_l'],
            'max_u': max_u,
            'max_v': max_v,
            'max_p': max_p,
            'min_p': min_p
        }

        case_result.update(self._compute_conservation_diagnostics(mesh))
        case_result.update(self._compute_fdm_vs_fvm_errors(mesh, fvm_baseline))

        self.results_summary.append(case_result)

        print(f"\nCase {case_name} completed successfully")
        if case_result['flux_imbalance_relative'] is not None:
            print(f"  Mass flux in/out: {case_result['flux_in']:.6f} / "
                  f"{case_result['flux_out']:.6f}")
            print(f"  Relative flux imbalance: "
                  f"{100 * case_result['flux_imbalance_relative']:.3f}%")

        return case_result

    def run_all_cases(self):
        """
        Run the selected batch cases from the experiment plan

        Reynolds numbers: 20, 200
        Grid resolutions: 80x32, 120x48, 160x64, 200x80
        """
        reynolds_numbers = [20, 200]
        grid_resolutions = [(80, 32), (120, 48), (160, 64), (200, 80)]

        total_cases = len(reynolds_numbers) * len(grid_resolutions)
        current_case = 0

        print("\n" + "=" * 70)
        print("BATCH EXPERIMENT: Reynolds Number Study")
        print("=" * 70)
        print(f"Total cases to run: {total_cases}")
        print(f"Reynolds numbers: {reynolds_numbers}")
        print(f"Grid resolutions: {grid_resolutions}")
        if self.enable_fvm_baseline:
            print(f"FVM baseline resolution: {self.fvm_baseline_resolution}")
            print(f"FVM baseline steps per Re: {self.fvm_baseline_steps}")
        print(f"Output directory: {self.output_dir}")
        print("=" * 70)

        start_time = datetime.now()

        for Re in reynolds_numbers:
            fvm_baseline = None
            if self.enable_fvm_baseline:
                try:
                    fvm_baseline = self.run_fvm_baseline(Re)
                except Exception as e:
                    print(f"ERROR in FVM baseline for Re={Re}: {e}")
                    import traceback
                    traceback.print_exc()

            for nx, ny in grid_resolutions:
                current_case += 1
                print(f"\n>>> Progress: {current_case}/{total_cases} <<<")

                try:
                    self.run_single_case(Re, nx, ny, fvm_baseline=fvm_baseline)
                except Exception as e:
                    print(f"ERROR in case Re={Re}, grid={nx}x{ny}: {e}")
                    import traceback
                    traceback.print_exc()

                    # Record failed case
                    self.results_summary.append({
                        'case_name': f"Re{Re}_N{nx}x{ny}",
                        'reynolds': Re,
                        'nx': nx,
                        'ny': ny,
                        'converged': False,
                        'diverged': True,
                        'error': str(e)
                    })

        end_time = datetime.now()
        elapsed = end_time - start_time

        print("\n" + "=" * 70)
        print("BATCH EXPERIMENT COMPLETED")
        print("=" * 70)
        print(f"Total time: {elapsed}")
        print(f"Successful cases: {sum(1 for r in self.results_summary if r.get('converged', False))}")
        print(f"Failed cases: {sum(1 for r in self.results_summary if r.get('diverged', False))}")

        # Export summary
        self.export_summary()
        self.export_fvm_baselines()

        # Perform grid convergence analysis
        self.analyze_grid_convergence()

        # Summarize non-converged cases
        self.summarize_nonconverged_cases()

    def export_summary(self):
        """
        Export summary of all results to CSV
        """
        summary_file = os.path.join(self.output_dir, 'summary_all_cases.csv')

        with open(summary_file, 'w', newline='') as f:
            if not self.results_summary:
                return

            fieldnames = sorted({
                key
                for result in self.results_summary
                for key in result.keys()
            })
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            for result in self.results_summary:
                writer.writerow(result)

        print(f"\nSummary exported to: {summary_file}")

    def export_fvm_baselines(self):
        """
        Export compact FVM baseline metadata to CSV.
        """
        if not self.fvm_baselines:
            return

        baseline_file = os.path.join(self.output_dir, 'data', 'fvm_baselines.csv')
        fieldnames = [
            'case_name',
            'reynolds',
            'nx',
            'ny',
            'nu',
            'n_steps',
            'final_time',
            'n_cells',
            'n_fluid_cells',
            'n_obstacle_faces',
            'max_u',
            'max_v',
            'max_speed',
            'max_p',
            'min_p'
        ]

        with open(baseline_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for baseline in self.fvm_baselines.values():
                writer.writerow({
                    key: baseline.get(key)
                    for key in fieldnames
                })

        print(f"FVM baseline summary exported to: {baseline_file}")

    def analyze_grid_convergence(self):
        """
        Perform grid convergence analysis for each Reynolds number
        """
        print("\n" + "=" * 70)
        print("GRID CONVERGENCE ANALYSIS")
        print("=" * 70)

        reynolds_numbers = [20, 200]
        grid_names = ["80x32", "120x48", "160x64", "200x80"]

        for Re in reynolds_numbers:
            print(f"\n--- Reynolds number: {Re} ---")

            analyzer = GridConvergenceAnalyzer()

            # Add results for this Re
            for result in self.results_summary:
                if result['reynolds'] == Re and result.get('converged', False):
                    grid_name = f"{result['nx']}x{result['ny']}"
                    h = result['dx']  # Use dx as characteristic spacing

                    quantities = {
                        'C_d': result['C_d'],
                        'C_l': result['C_l'],
                        'max_u': result['max_u'],
                        'max_v': result['max_v']
                    }

                    analyzer.add_result(grid_name, h, quantities)

            # Check if we have enough grids
            if len(analyzer.results) < 3:
                print(f"  Insufficient converged results for Re={Re}")
                continue

            # Analyze drag coefficient
            try:
                analyzer.print_summary('C_d')

                # Export to CSV
                conv_file = os.path.join(self.output_dir, 'data', f'convergence_Re{Re}.csv')
                analyzer.export_to_csv(conv_file)
            except Exception as e:
                print(f"  Error in convergence analysis: {e}")

    def _get_status_label(self, result):
        """
        Get normalized status label for a case
        """
        if result.get('diverged', False):
            return 'diverged'
        if result.get('converged', False):
            return 'converged'
        return 'not_converged'

    def _build_reference_cases(self):
        """
        Build the finest converged reference case for each Reynolds number
        """
        grouped = defaultdict(list)

        for result in self.results_summary:
            if result.get('converged', False):
                grouped[result['reynolds']].append(result)

        references = {}
        for reynolds, cases in grouped.items():
            references[reynolds] = min(cases, key=lambda r: r.get('dx', float('inf')))

        return references

    def _relative_error(self, value, reference_value):
        """
        Compute relative error against a reference value
        """
        if value is None or reference_value is None:
            return None
        if abs(reference_value) < 1e-14:
            return None
        return abs(value - reference_value) / abs(reference_value)

    def summarize_nonconverged_cases(self):
        """
        Summarize which cases did not converge and estimate their errors
        """
        print("\n" + "=" * 70)
        print("NON-CONVERGED CASE SUMMARY")
        print("=" * 70)

        references = self._build_reference_cases()
        nonconverged_rows = []

        for result in self.results_summary:
            status = self._get_status_label(result)
            if status == 'converged':
                continue

            reynolds = result.get('reynolds')
            reference = references.get(reynolds)
            final_residual = result.get('final_residual')
            residual_ratio = None
            if final_residual is not None:
                residual_ratio = final_residual / self.convergence_tolerance

            row = {
                'case_name': result.get('case_name'),
                'status': status,
                'reynolds': reynolds,
                'nx': result.get('nx'),
                'ny': result.get('ny'),
                'final_time': result.get('final_time'),
                'final_steps': result.get('final_steps'),
                'final_residual': final_residual,
                'residual_over_tolerance': residual_ratio,
                'reference_case': reference.get('case_name') if reference else '',
                'error_C_d': self._relative_error(result.get('C_d'), reference.get('C_d')) if reference else None,
                'error_C_l': self._relative_error(result.get('C_l'), reference.get('C_l')) if reference else None,
                'error_max_u': self._relative_error(result.get('max_u'), reference.get('max_u')) if reference else None,
                'error_max_v': self._relative_error(result.get('max_v'), reference.get('max_v')) if reference else None,
                'error_max_p': self._relative_error(result.get('max_p'), reference.get('max_p')) if reference else None,
                'error_min_p': self._relative_error(result.get('min_p'), reference.get('min_p')) if reference else None,
                'error_message': result.get('error', '')
            }
            nonconverged_rows.append(row)

        if not nonconverged_rows:
            print("All cases converged within the specified tolerance.")
            return

        for row in nonconverged_rows:
            print(f"\nCase: {row['case_name']}")
            print(f"  Status: {row['status']}")
            if row['final_residual'] is not None:
                print(f"  Final residual: {row['final_residual']:.3e}")
            if row['residual_over_tolerance'] is not None:
                print(f"  Residual / tolerance: {row['residual_over_tolerance']:.2f}")
            if row['reference_case']:
                print(f"  Reference case: {row['reference_case']}")
                for key in ['error_C_d', 'error_C_l', 'error_max_u', 'error_max_v', 'error_max_p', 'error_min_p']:
                    value = row[key]
                    if value is not None:
                        print(f"  {key}: {value:.3%}")
            if row['error_message']:
                print(f"  Error: {row['error_message']}")

        output_file = os.path.join(self.output_dir, 'summary_nonconverged_cases.csv')
        with open(output_file, 'w', newline='') as f:
            fieldnames = list(nonconverged_rows[0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(nonconverged_rows)

        print(f"\nNon-converged case summary exported to: {output_file}")


def main():
    """
    Main function to run batch experiments
    """
    # Create experiment manager
    manager = BatchExperimentManager(output_dir='experiment_results')

    # Run all cases
    manager.run_all_cases()

    print("\n" + "=" * 70)
    print("All experiments completed!")
    print("Check the 'experiment_results' directory for outputs")
    print("=" * 70)


if __name__ == '__main__':
    main()
