"""
FVM Navier-Stokes Solver for Unstructured Meshes
Uses fractional step method (Chorin's projection method)
"""

import numpy as np
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve, cg, bicgstab
import time


class FVMSolver:
    """Finite Volume Method solver for incompressible Navier-Stokes"""

    def __init__(self, mesh, viscosity, density=1.0):
        """
        Initialize FVM solver

        Parameters:
            mesh: UnstructuredMesh object
            viscosity: kinematic viscosity (nu)
            density: fluid density (rho)
        """
        self.mesh = mesh
        self.viscosity = viscosity
        self.density = density

        self.n_cells = mesh.n_cells
        self.dt = 0.001  # Time step (will be adjusted by CFL)
        self.min_dt = 1e-7
        self.max_dt = 5e-4
        self.momentum_relaxation = 0.15
        self.velocity_relaxation = 1.0
        self.pressure_relaxation = 1.0
        self.divergence_threshold = 1e6
        self.startup_steps = 20

        # Solver statistics
        self.time = 0.0
        self.iteration = 0

    def set_initial_conditions(self, u_init=0.0, v_init=0.0, p_init=0.0):
        """Set initial conditions for all cells"""
        for cell in self.mesh.cells:
            if cell.cell_type == 'fluid':
                cell.u = u_init
                cell.v = v_init
                cell.p = p_init

    def set_boundary_conditions(self, inlet_velocity=(1.0, 0.0), outlet_pressure=0.0):
        """
        Set boundary conditions

        Parameters:
            inlet_velocity: (u, v) at inlet
            outlet_pressure: pressure at outlet
        """
        self.inlet_u, self.inlet_v = inlet_velocity
        self.target_inlet_u, self.target_inlet_v = inlet_velocity
        self.outlet_p = outlet_pressure

        # Apply to boundary faces
        for face in self.mesh.faces:
            if face.boundary_type == 'inlet':
                owner = self.mesh.cells[face.owner]
                owner.u = self.inlet_u
                owner.v = self.inlet_v

            elif face.boundary_type == 'outlet':
                owner = self.mesh.cells[face.owner]
                owner.p = self.outlet_p

    def compute_cfl_timestep(self, cfl_max=0.5):
        """
        Compute time step based on CFL condition

        CFL = |u| * dt / h < cfl_max
        """
        dt_min = 1e10

        for cell in self.mesh.cells:
            if cell.cell_type != 'fluid':
                continue

            u_mag = np.hypot(cell.u, cell.v)
            h = np.sqrt(cell.volume)  # Characteristic length

            if u_mag > 1e-10:
                dt_cell = cfl_max * h / u_mag
                dt_min = min(dt_min, dt_cell)

        # Also consider viscous time step
        for cell in self.mesh.cells:
            if cell.cell_type != 'fluid':
                continue

            h = np.sqrt(cell.volume)
            dt_viscous = 0.25 * h**2 / self.viscosity
            dt_min = min(dt_min, dt_viscous)

        self.dt = max(self.min_dt, min(dt_min, self.max_dt))

    def solve_step(self, scheme='upwind', limiter='none'):
        """
        Solve one time step using fractional step method

        Steps:
            1. Predictor: solve momentum without pressure
            2. Pressure: solve Poisson equation for pressure
            3. Corrector: update velocity with pressure gradient
        """
        from .gradient import compute_gradients_least_squares
        from .reconstruction import reconstruct_face_values
        from .flux import compute_fluxes, compute_pressure_flux, accumulate_fluxes_to_cells

        # Step 1: Predictor (momentum without pressure)
        # Compute gradients
        compute_gradients_least_squares(self.mesh)

        # Reconstruct face values
        reconstruct_face_values(self.mesh, limiter=limiter)

        # Compute fluxes (convective + diffusive)
        compute_fluxes(self.mesh, self.viscosity, scheme=scheme)

        # Accumulate to cells
        accumulate_fluxes_to_cells(self.mesh)

        # Update velocity (predictor)
        u_star = np.zeros(self.n_cells)
        v_star = np.zeros(self.n_cells)

        for cell in self.mesh.cells:
            if cell.cell_type == 'fluid':
                u_star[cell.id] = cell.u + self.momentum_relaxation * self.dt * cell.residual_u
                v_star[cell.id] = cell.v + self.momentum_relaxation * self.dt * cell.residual_v
            else:
                u_star[cell.id] = 0.0
                v_star[cell.id] = 0.0

        # Step 2: Solve pressure Poisson equation
        # ∇²p = (1/dt) * ∇·u*
        p_new = self.solve_pressure_poisson(u_star, v_star)

        # Step 3: Corrector (update velocity with pressure gradient)
        # Update pressure
        for cell in self.mesh.cells:
            if cell.cell_type == 'fluid':
                cell.p = (
                    (1.0 - self.pressure_relaxation) * cell.p
                    + self.pressure_relaxation * p_new[cell.id]
                )
            else:
                cell.p = p_new[cell.id]

        # Compute pressure gradients
        self.compute_pressure_gradients_fvm()

        # Correct velocity
        for cell in self.mesh.cells:
            if cell.cell_type == 'fluid':
                u_corrected = u_star[cell.id] - self.dt * cell.grad_p[0]
                v_corrected = v_star[cell.id] - self.dt * cell.grad_p[1]
                cell.u = (
                    (1.0 - self.velocity_relaxation) * cell.u
                    + self.velocity_relaxation * u_corrected
                )
                cell.v = (
                    (1.0 - self.velocity_relaxation) * cell.v
                    + self.velocity_relaxation * v_corrected
                )

        # Apply boundary conditions
        self.apply_boundary_conditions()

        # Update time
        self.time += self.dt
        self.iteration += 1

    def compute_pressure_gradients_fvm(self):
        """Compute cell pressure gradients with the same face geometry as FVM."""
        for cell in self.mesh.cells:
            cell.grad_p = np.zeros(2)

        for cell in self.mesh.cells:
            if cell.cell_type != 'fluid':
                continue

            grad_p = np.zeros(2)
            for face_id in cell.faces:
                face = self.mesh.faces[face_id]
                normal = face.normal if face.owner == cell.id else -face.normal

                if face.neighbor is not None:
                    other_id = face.neighbor if face.owner == cell.id else face.owner
                    p_face = 0.5 * (cell.p + self.mesh.cells[other_id].p)
                elif face.boundary_type == 'outlet':
                    p_face = self.outlet_p
                else:
                    p_face = cell.p

                grad_p += p_face * normal * face.area

            cell.grad_p = grad_p / cell.volume

    def solve_pressure_poisson(self, u_star, v_star):
        """
        Solve pressure Poisson equation: ∇²p = (1/dt) * ∇·u*

        Using finite volume discretization:
        sum_faces (grad_p · n * A) = (1/dt) * sum_faces (u* · n * A)
        """
        # Build sparse matrix
        A = lil_matrix((self.n_cells, self.n_cells))
        b = np.zeros(self.n_cells)

        for cell in self.mesh.cells:
            if cell.cell_type != 'fluid':
                # Solid cells: p = 0
                A[cell.id, cell.id] = 1.0
                b[cell.id] = 0.0
                continue

            # Divergence of u*
            div_u_star = 0.0

            for face_id in cell.faces:
                face = self.mesh.faces[face_id]

                # Determine normal direction relative to cell
                if face.owner == cell.id:
                    normal = face.normal
                else:
                    normal = -face.normal

                # Velocity at face (interpolate u*)
                if face.neighbor is not None:
                    other_id = face.neighbor if face.owner == cell.id else face.owner
                    other = self.mesh.cells[other_id]
                    u_face = 0.5 * (u_star[cell.id] + u_star[other.id])
                    v_face = 0.5 * (v_star[cell.id] + v_star[other.id])
                else:
                    # Boundary face
                    if face.boundary_type == 'inlet':
                        u_face = self.inlet_u
                        v_face = self.inlet_v
                    elif face.boundary_type in ['wall', 'obstacle']:
                        u_face = 0.0
                        v_face = 0.0
                    else:
                        u_face = u_star[cell.id]
                        v_face = v_star[cell.id]

                # Flux through face
                flux = (u_face * normal[0] + v_face * normal[1]) * face.area
                div_u_star += flux

            # The sparse matrix below discretizes -Laplacian(p), so the RHS
            # must be -div(u*)/dt for the correction u = u* - dt grad(p).
            b[cell.id] = -div_u_star / self.dt

            # LHS: Laplacian matrix
            for face_id in cell.faces:
                face = self.mesh.faces[face_id]

                if face.neighbor is not None:
                    other_id = face.neighbor if face.owner == cell.id else face.owner
                    other = self.mesh.cells[other_id]

                    # Distance between cells
                    d = np.linalg.norm(other.center - cell.center)
                    if d < 1e-14:
                        continue

                    # Coefficient
                    coeff = face.area / d

                    A[cell.id, cell.id] += coeff
                    A[cell.id, other.id] -= coeff

                else:
                    # Boundary face
                    if face.boundary_type == 'outlet':
                        # Dirichlet BC: p = outlet_p
                        d = np.linalg.norm(face.center - cell.center)
                        coeff = face.area / d
                        A[cell.id, cell.id] += coeff
                        b[cell.id] += coeff * self.outlet_p
                    else:
                        # Neumann BC: dp/dn = 0 (no contribution)
                        pass

        # Convert to CSR format for efficient solving
        A = csr_matrix(A)

        # Solve using iterative solver
        try:
            p_new, info = cg(A, b, maxiter=1000, tol=1e-6)
            if info != 0:
                print(f"Warning: Pressure solver did not converge (info={info})")
        except:
            # Fallback to direct solver
            p_new = spsolve(A, b)

        return p_new

    def _get_field_statistics(self):
        """Return max norms for fluid cells."""
        fluid_cells = [cell for cell in self.mesh.cells if cell.cell_type == 'fluid']
        if not fluid_cells:
            return 0.0, 0.0, 0.0

        u_max = max(abs(cell.u) for cell in fluid_cells)
        v_max = max(abs(cell.v) for cell in fluid_cells)
        p_max = max(abs(cell.p) for cell in fluid_cells)
        return u_max, v_max, p_max

    def check_divergence(self):
        """Detect NaN/Inf values or clearly runaway fields."""
        u_max, v_max, p_max = self._get_field_statistics()
        finite = np.isfinite(u_max) and np.isfinite(v_max) and np.isfinite(p_max)
        bounded = (
            u_max < self.divergence_threshold
            and v_max < self.divergence_threshold
            and p_max < self.divergence_threshold ** 2
        )
        return not (finite and bounded)

    def update_boundary_conditions_for_step(self):
        """
        Ramp the inlet boundary over the first few steps to reduce startup shock.
        """
        if self.startup_steps <= 0:
            ramp = 1.0
        else:
            ramp = min(1.0, (self.iteration + 1) / self.startup_steps)

        self.inlet_u = ramp * self.target_inlet_u
        self.inlet_v = ramp * self.target_inlet_v
        self.apply_boundary_conditions()

    def apply_boundary_conditions(self):
        """Apply boundary conditions after velocity correction"""
        for face in self.mesh.faces:
            if face.boundary_type == 'inlet':
                owner = self.mesh.cells[face.owner]
                owner.u = self.inlet_u
                owner.v = self.inlet_v

            elif face.boundary_type == 'wall':
                owner = self.mesh.cells[face.owner]
                owner.u = 0.0
                owner.v = 0.0

    def run(self, n_steps=100, output_interval=10, cfl_max=0.02):
        """
        Run simulation for n_steps

        Parameters:
            n_steps: number of time steps
            output_interval: print statistics every N steps
            cfl_max: maximum CFL number
        """
        print(f"\nStarting FVM simulation")
        print(f"  Mesh: {self.n_cells} cells")
        print(f"  Viscosity: {self.viscosity}")
        print(f"  CFL max: {cfl_max}")
        print("="*60)

        start_time = time.time()

        for step in range(n_steps):
            # Compute time step
            self.compute_cfl_timestep(cfl_max)

            # Ease the inflow into the domain instead of imposing the full
            # inlet velocity abruptly on the first step.
            self.update_boundary_conditions_for_step()

            # Solve one step
            self.solve_step(scheme='upwind', limiter='none')

            if self.check_divergence():
                raise RuntimeError(
                    f"FVM diverged at step {step + 1}: non-finite or runaway field detected."
                )

            # Print statistics
            if (step + 1) % output_interval == 0:
                u_max, v_max, p_max = self._get_field_statistics()

                elapsed = time.time() - start_time
                print(f"Step {step+1:4d} | t={self.time:.4f} | dt={self.dt:.6f} | "
                      f"u_max={u_max:.4f} | v_max={v_max:.4f} | p_max={p_max:.4f} | "
                      f"time={elapsed:.2f}s")

        total_time = time.time() - start_time
        print("="*60)
        print(f"Simulation completed in {total_time:.2f}s")
        print(f"  Average time per step: {total_time/n_steps:.4f}s")


if __name__ == '__main__':
    # Test FVM solver
    from .mesh_generators import MeshGenerator

    print("Testing FVM Navier-Stokes Solver\n")

    # Test 1: Lid-driven cavity
    print("Test 1: Lid-Driven Cavity (Re=100)")
    mesh = MeshGenerator.generate_structured_quad(20, 20, [0, 1, 0, 1])

    # Mark boundaries
    # Top wall: moving (will be set as BC)
    # Other walls: stationary

    solver = FVMSolver(mesh, viscosity=0.01)
    solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)

    # For cavity: inlet is top wall, others are walls
    solver.set_boundary_conditions(inlet_velocity=(1.0, 0.0), outlet_pressure=0.0)

    # Run simulation
    solver.run(n_steps=50, output_interval=10, cfl_max=0.5)

    print("\nFVM solver test completed!")
