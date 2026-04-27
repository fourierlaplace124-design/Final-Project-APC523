"""
Comparison Framework: FDM vs FVM
Compares accuracy, performance, and robustness of both methods
"""

import numpy as np
import matplotlib.pyplot as plt
import time
import json
from pathlib import Path

# Import FDM components
import sys
sys.path.append(str(Path(__file__).parent))
from Final_Project.FlowSimulator.mesh_generator import generate_mesh
from Final_Project.FlowSimulator.solver import NavierStokesSolver as FDMSolver
from Final_Project.FlowSimulator.visualizer import FlowVisualizer as FDMVisualizer

# Import FVM components
from Final_Project.FlowSimulator.fvm.mesh_generators import MeshGenerator
from Final_Project.FlowSimulator.fvm.fvm_solver import FVMSolver
from Final_Project.FlowSimulator.fvm.fvm_visualizer import FVMVisualizer
from Final_Project.FlowSimulator.fvm.gradient import compute_gradients_least_squares


class FDMFVMComparison:
    """Compare FDM and FVM solvers"""

    def __init__(self, config_file=None):
        """
        Initialize comparison

        Parameters:
            config_file: JSON configuration file (optional)
        """
        self.config = self._load_config(config_file) if config_file else None
        self.results = {
            'fdm': {},
            'fvm': {}
        }

    def _load_config(self, config_file):
        """Load configuration from JSON file"""
        with open(config_file, 'r') as f:
            return json.load(f)

    def run_fdm(self, nx, ny, domain, viscosity, inlet_velocity,
                n_steps=100, dt=0.001):
        """
        Run FDM simulation

        Parameters:
            nx, ny: grid resolution
            domain: [xmin, xmax, ymin, ymax]
            viscosity: kinematic viscosity
            inlet_velocity: (u, v) at inlet
            n_steps: number of time steps
            dt: time step size
        """
        print("\n" + "="*60)
        print("Running FDM Simulation")
        print("="*60)

        start_time = time.time()

        # Create mesh
        if self.config:
            mesh_data = generate_mesh(self.config, nx, ny)
        else:
            # Simple rectangular domain
            mesh_data = self._create_simple_fdm_mesh(nx, ny, domain)

        # Create solver
        solver = FDMSolver(mesh_data, viscosity=viscosity, density=1.0)
        solver.dt = dt

        # Set initial and boundary conditions
        solver.u.fill(0.0)
        solver.v.fill(0.0)
        solver.p.fill(0.0)

        # Run simulation
        for step in range(n_steps):
            solver.step()

            if (step + 1) % 10 == 0:
                u_max = np.max(np.abs(solver.u))
                v_max = np.max(np.abs(solver.v))
                p_max = np.max(np.abs(solver.p))
                print(f"Step {step+1:4d} | u_max={u_max:.4f} | "
                      f"v_max={v_max:.4f} | p_max={p_max:.4f}")

        elapsed_time = time.time() - start_time

        # Store results
        self.results['fdm'] = {
            'solver': solver,
            'mesh': mesh_data,
            'time': elapsed_time,
            'n_cells': nx * ny,
            'u': solver.u.copy(),
            'v': solver.v.copy(),
            'p': solver.p.copy()
        }

        print(f"\nFDM completed in {elapsed_time:.2f}s")
        print(f"  Grid: {nx} x {ny} = {nx*ny} cells")
        print(f"  Time per step: {elapsed_time/n_steps:.4f}s")

        return solver

    def run_fvm(self, nx, ny, domain, viscosity, inlet_velocity,
                n_steps=100, cfl_max=0.5):
        """
        Run FVM simulation

        Parameters:
            nx, ny: mesh resolution
            domain: [xmin, xmax, ymin, ymax]
            viscosity: kinematic viscosity
            inlet_velocity: (u, v) at inlet
            n_steps: number of time steps
            cfl_max: maximum CFL number
        """
        print("\n" + "="*60)
        print("Running FVM Simulation")
        print("="*60)

        start_time = time.time()

        # Create mesh
        mesh = MeshGenerator.generate_structured_quad(nx, ny, domain)

        # Create solver
        solver = FVMSolver(mesh, viscosity=viscosity, density=1.0)
        solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)
        solver.set_boundary_conditions(
            inlet_velocity=inlet_velocity,
            outlet_pressure=0.0
        )

        # Run simulation
        solver.run(n_steps=n_steps, output_interval=10, cfl_max=cfl_max)

        elapsed_time = time.time() - start_time

        # Store results
        u_vals = np.array([cell.u for cell in mesh.cells])
        v_vals = np.array([cell.v for cell in mesh.cells])
        p_vals = np.array([cell.p for cell in mesh.cells])

        self.results['fvm'] = {
            'solver': solver,
            'mesh': mesh,
            'time': elapsed_time,
            'n_cells': mesh.n_cells,
            'u': u_vals,
            'v': v_vals,
            'p': p_vals
        }

        print(f"\nFVM completed in {elapsed_time:.2f}s")
        print(f"  Mesh: {mesh.n_cells} cells")
        print(f"  Time per step: {elapsed_time/n_steps:.4f}s")

        return solver

    def _create_simple_fdm_mesh(self, nx, ny, domain):
        """Create simple rectangular mesh for FDM"""
        xmin, xmax, ymin, ymax = domain
        x = np.linspace(xmin, xmax, nx)
        y = np.linspace(ymin, ymax, ny)

        mesh_data = {
            'x': x,
            'y': y,
            'nx': nx,
            'ny': ny,
            'dx': (xmax - xmin) / (nx - 1),
            'dy': (ymax - ymin) / (ny - 1),
            'is_fluid': np.ones((nx, ny), dtype=bool),
            'boundary_type': np.zeros((nx, ny), dtype=int)
        }

        # Mark boundaries
        mesh_data['boundary_type'][0, :] = 1   # inlet
        mesh_data['boundary_type'][-1, :] = 2  # outlet
        mesh_data['boundary_type'][:, 0] = 3   # wall
        mesh_data['boundary_type'][:, -1] = 3  # wall

        return mesh_data

    def compare_accuracy(self, analytical_solution=None):
        """
        Compare accuracy of FDM and FVM

        Parameters:
            analytical_solution: dict with 'u', 'v', 'p' arrays (optional)
        """
        print("\n" + "="*60)
        print("Accuracy Comparison")
        print("="*60)

        if analytical_solution:
            # Compare against analytical solution
            u_exact = analytical_solution['u']
            v_exact = analytical_solution['v']
            p_exact = analytical_solution['p']

            # FDM errors
            u_fdm = self.results['fdm']['u']
            v_fdm = self.results['fdm']['v']
            p_fdm = self.results['fdm']['p']

            error_u_fdm = np.linalg.norm(u_fdm - u_exact) / np.linalg.norm(u_exact)
            error_v_fdm = np.linalg.norm(v_fdm - v_exact) / np.linalg.norm(v_exact)
            error_p_fdm = np.linalg.norm(p_fdm - p_exact) / np.linalg.norm(p_exact)

            print(f"\nFDM Relative Errors:")
            print(f"  u: {error_u_fdm:.6e}")
            print(f"  v: {error_v_fdm:.6e}")
            print(f"  p: {error_p_fdm:.6e}")

            # FVM errors
            u_fvm = self.results['fvm']['u']
            v_fvm = self.results['fvm']['v']
            p_fvm = self.results['fvm']['p']

            error_u_fvm = np.linalg.norm(u_fvm - u_exact) / np.linalg.norm(u_exact)
            error_v_fvm = np.linalg.norm(v_fvm - v_exact) / np.linalg.norm(v_exact)
            error_p_fvm = np.linalg.norm(p_fvm - p_exact) / np.linalg.norm(p_exact)

            print(f"\nFVM Relative Errors:")
            print(f"  u: {error_u_fvm:.6e}")
            print(f"  v: {error_v_fvm:.6e}")
            print(f"  p: {error_p_fvm:.6e}")

        else:
            # Compare FDM vs FVM (no analytical solution)
            print("\nNo analytical solution provided.")
            print("Comparing FDM vs FVM directly...")

            u_fdm = self.results['fdm']['u'].flatten()
            v_fdm = self.results['fdm']['v'].flatten()
            p_fdm = self.results['fdm']['p'].flatten()

            u_fvm = self.results['fvm']['u']
            v_fvm = self.results['fvm']['v']
            p_fvm = self.results['fvm']['p']

            # Interpolate to compare (if different grid sizes)
            if len(u_fdm) != len(u_fvm):
                print("  Warning: Different grid sizes, comparison is approximate")

            print(f"\nFDM Statistics:")
            print(f"  u: min={u_fdm.min():.4f}, max={u_fdm.max():.4f}, mean={u_fdm.mean():.4f}")
            print(f"  v: min={v_fdm.min():.4f}, max={v_fdm.max():.4f}, mean={v_fdm.mean():.4f}")
            print(f"  p: min={p_fdm.min():.4f}, max={p_fdm.max():.4f}, mean={p_fdm.mean():.4f}")

            print(f"\nFVM Statistics:")
            print(f"  u: min={u_fvm.min():.4f}, max={u_fvm.max():.4f}, mean={u_fvm.mean():.4f}")
            print(f"  v: min={v_fvm.min():.4f}, max={v_fvm.max():.4f}, mean={v_fvm.mean():.4f}")
            print(f"  p: min={p_fvm.min():.4f}, max={p_fvm.max():.4f}, mean={p_fvm.mean():.4f}")

    def compare_performance(self):
        """Compare computational performance"""
        print("\n" + "="*60)
        print("Performance Comparison")
        print("="*60)

        fdm_time = self.results['fdm']['time']
        fvm_time = self.results['fvm']['time']
        fdm_cells = self.results['fdm']['n_cells']
        fvm_cells = self.results['fvm']['n_cells']

        print(f"\nFDM:")
        print(f"  Total time: {fdm_time:.2f}s")
        print(f"  Cells: {fdm_cells}")
        print(f"  Time per cell: {fdm_time/fdm_cells*1000:.4f}ms")

        print(f"\nFVM:")
        print(f"  Total time: {fvm_time:.2f}s")
        print(f"  Cells: {fvm_cells}")
        print(f"  Time per cell: {fvm_time/fvm_cells*1000:.4f}ms")

        print(f"\nSpeedup: {fvm_time/fdm_time:.2f}x (FDM faster)" if fdm_time < fvm_time
              else f"\nSpeedup: {fdm_time/fvm_time:.2f}x (FVM faster)")

    def visualize_comparison(self, filename='comparison.png'):
        """Create side-by-side comparison plots"""
        print("\n" + "="*60)
        print("Creating Comparison Visualization")
        print("="*60)

        fig = plt.figure(figsize=(18, 12))

        # FDM results
        fdm_solver = self.results['fdm']['solver']
        u_fdm = self.results['fdm']['u']
        v_fdm = self.results['fdm']['v']
        p_fdm = self.results['fdm']['p']
        u_mag_fdm = np.sqrt(u_fdm**2 + v_fdm**2)

        # FVM results
        fvm_mesh = self.results['fvm']['mesh']
        u_fvm = self.results['fvm']['u']
        v_fvm = self.results['fvm']['v']
        p_fvm = self.results['fvm']['p']
        u_mag_fvm = np.sqrt(u_fvm**2 + v_fvm**2)

        # Row 1: Velocity magnitude
        ax1 = plt.subplot(2, 2, 1)
        im1 = ax1.contourf(u_mag_fdm, levels=20, cmap='viridis')
        ax1.set_title('FDM: Velocity Magnitude')
        ax1.set_aspect('equal')
        plt.colorbar(im1, ax=ax1)

        ax2 = plt.subplot(2, 2, 2)
        vis_fvm = FVMVisualizer(fvm_mesh)
        vis_fvm._plot_cell_scalar(ax2, u_mag_fvm, cmap='viridis', alpha=0.8)
        vis_fvm._plot_boundaries(ax2)
        ax2.set_title('FVM: Velocity Magnitude')
        ax2.set_aspect('equal')
        plt.colorbar(ax2.collections[0], ax=ax2)

        # Row 2: Pressure
        ax3 = plt.subplot(2, 2, 3)
        im3 = ax3.contourf(p_fdm, levels=20, cmap='RdBu_r')
        ax3.set_title('FDM: Pressure')
        ax3.set_aspect('equal')
        plt.colorbar(im3, ax=ax3)

        ax4 = plt.subplot(2, 2, 4)
        vis_fvm._plot_cell_scalar(ax4, p_fvm, cmap='RdBu_r', alpha=0.8)
        vis_fvm._plot_boundaries(ax4)
        ax4.set_title('FVM: Pressure')
        ax4.set_aspect('equal')
        plt.colorbar(ax4.collections[0], ax=ax4)

        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        print(f"Saved comparison to {filename}")

        return fig

    def generate_report(self, filename='comparison_report.txt'):
        """Generate text report of comparison"""
        with open(filename, 'w') as f:
            f.write("="*60 + "\n")
            f.write("FDM vs FVM Comparison Report\n")
            f.write("="*60 + "\n\n")

            f.write("FDM Results:\n")
            f.write(f"  Cells: {self.results['fdm']['n_cells']}\n")
            f.write(f"  Time: {self.results['fdm']['time']:.2f}s\n")
            f.write(f"  u range: [{self.results['fdm']['u'].min():.4f}, "
                   f"{self.results['fdm']['u'].max():.4f}]\n")
            f.write(f"  v range: [{self.results['fdm']['v'].min():.4f}, "
                   f"{self.results['fdm']['v'].max():.4f}]\n")
            f.write(f"  p range: [{self.results['fdm']['p'].min():.4f}, "
                   f"{self.results['fdm']['p'].max():.4f}]\n\n")

            f.write("FVM Results:\n")
            f.write(f"  Cells: {self.results['fvm']['n_cells']}\n")
            f.write(f"  Time: {self.results['fvm']['time']:.2f}s\n")
            f.write(f"  u range: [{self.results['fvm']['u'].min():.4f}, "
                   f"{self.results['fvm']['u'].max():.4f}]\n")
            f.write(f"  v range: [{self.results['fvm']['v'].min():.4f}, "
                   f"{self.results['fvm']['v'].max():.4f}]\n")
            f.write(f"  p range: [{self.results['fvm']['p'].min():.4f}, "
                   f"{self.results['fvm']['p'].max():.4f}]\n\n")

            speedup = (self.results['fvm']['time'] / self.results['fdm']['time']
                      if self.results['fdm']['time'] < self.results['fvm']['time']
                      else self.results['fdm']['time'] / self.results['fvm']['time'])
            faster = "FDM" if self.results['fdm']['time'] < self.results['fvm']['time'] else "FVM"

            f.write(f"Performance: {faster} is {speedup:.2f}x faster\n")

        print(f"Saved report to {filename}")


if __name__ == '__main__':
    print("FDM vs FVM Comparison Framework\n")

    # Test case: Simple channel flow
    comparison = FDMFVMComparison()

    # Parameters
    nx, ny = 40, 20
    domain = [0, 4, 0, 2]
    viscosity = 0.01
    inlet_velocity = (1.0, 0.0)
    n_steps = 50

    # Run both solvers
    comparison.run_fdm(nx, ny, domain, viscosity, inlet_velocity, n_steps=n_steps)
    comparison.run_fvm(nx, ny, domain, viscosity, inlet_velocity, n_steps=n_steps)

    # Compare results
    comparison.compare_accuracy()
    comparison.compare_performance()
    comparison.visualize_comparison('fdm_fvm_comparison.png')
    comparison.generate_report('fdm_fvm_report.txt')

    print("\nComparison completed!")
