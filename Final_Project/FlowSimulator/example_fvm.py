"""
Example: Running FVM Simulation
Demonstrates basic usage of the FVM solver
"""

import numpy as np
import matplotlib.pyplot as plt
from fvm.mesh_generators import MeshGenerator
from fvm.fvm_solver import FVMSolver
from fvm.fvm_visualizer import FVMVisualizer
from fvm.gradient import compute_gradients_least_squares


def example_1_simple_channel():
    """Example 1: Simple channel flow"""
    print("\n" + "="*60)
    print("Example 1: Simple Channel Flow")
    print("="*60)

    # Create mesh
    mesh = MeshGenerator.generate_structured_quad(
        nx=40,
        ny=20,
        domain_bounds=[0, 4, 0, 2]
    )

    print(f"Mesh created: {mesh.n_cells} cells, {mesh.n_faces} faces")

    # Create solver
    solver = FVMSolver(mesh, viscosity=0.01, density=1.0)

    # Set initial conditions
    solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)

    # Set boundary conditions
    solver.set_boundary_conditions(
        inlet_velocity=(1.0, 0.0),
        outlet_pressure=0.0
    )

    # Run simulation
    print("\nRunning simulation...")
    solver.run(n_steps=100, output_interval=20, cfl_max=0.5)

    # Visualize results
    print("\nCreating visualizations...")
    vis = FVMVisualizer(mesh)

    # Compute gradients for vorticity
    compute_gradients_least_squares(mesh)

    # Create all plots
    vis.plot_all(filename='example1_channel_flow.png')

    print("\nExample 1 completed!")
    print(f"Results saved to: example1_channel_flow.png")


def example_2_channel_with_obstacle():
    """Example 2: Channel flow with obstacle"""
    print("\n" + "="*60)
    print("Example 2: Channel Flow with Obstacle")
    print("="*60)

    # Create mesh with obstacle
    mesh = MeshGenerator.generate_channel_with_obstacle(
        channel_length=10,
        channel_height=4,
        obstacle_center=[5, 2],
        obstacle_size=[1, 1],
        nx=80,
        ny=32
    )

    print(f"Mesh created: {mesh.n_cells} cells, {mesh.n_faces} faces")

    # Count solid cells
    n_solid = sum(1 for cell in mesh.cells if cell.cell_type == 'solid')
    print(f"  Fluid cells: {mesh.n_cells - n_solid}")
    print(f"  Solid cells: {n_solid}")

    # Create solver
    solver = FVMSolver(mesh, viscosity=0.01, density=1.0)

    # Set initial conditions
    solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)

    # Set boundary conditions
    solver.set_boundary_conditions(
        inlet_velocity=(1.0, 0.0),
        outlet_pressure=0.0
    )

    # Run simulation
    print("\nRunning simulation...")
    solver.run(n_steps=200, output_interval=40, cfl_max=0.5)

    # Visualize results
    print("\nCreating visualizations...")
    vis = FVMVisualizer(mesh)

    # Compute gradients for vorticity
    compute_gradients_least_squares(mesh)

    # Create individual plots
    fig1, ax1 = vis.plot_velocity_field(title="Velocity Field - Channel with Obstacle")
    plt.savefig('example2_velocity.png', dpi=150, bbox_inches='tight')
    plt.close()

    fig2, ax2 = vis.plot_streamlines(title="Streamlines - Channel with Obstacle")
    plt.savefig('example2_streamlines.png', dpi=150, bbox_inches='tight')
    plt.close()

    fig3, ax3 = vis.plot_vorticity(title="Vorticity - Channel with Obstacle")
    plt.savefig('example2_vorticity.png', dpi=150, bbox_inches='tight')
    plt.close()

    # Create combined plot
    vis.plot_all(filename='example2_all.png')

    print("\nExample 2 completed!")
    print("Results saved to:")
    print("  - example2_velocity.png")
    print("  - example2_streamlines.png")
    print("  - example2_vorticity.png")
    print("  - example2_all.png")


def example_3_lid_driven_cavity():
    """Example 3: Lid-driven cavity (benchmark test)"""
    print("\n" + "="*60)
    print("Example 3: Lid-Driven Cavity (Re=100)")
    print("="*60)

    # Create square mesh
    mesh = MeshGenerator.generate_structured_quad(
        nx=50,
        ny=50,
        domain_bounds=[0, 1, 0, 1]
    )

    print(f"Mesh created: {mesh.n_cells} cells")

    # Create solver
    solver = FVMSolver(mesh, viscosity=0.01, density=1.0)

    # Set initial conditions
    solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)

    # For cavity: top wall moves, others are stationary
    # We'll use inlet BC for top wall (moving lid)
    solver.set_boundary_conditions(
        inlet_velocity=(1.0, 0.0),  # Top wall velocity
        outlet_pressure=0.0
    )

    # Run simulation
    print("\nRunning simulation...")
    solver.run(n_steps=300, output_interval=50, cfl_max=0.5)

    # Visualize results
    print("\nCreating visualizations...")
    vis = FVMVisualizer(mesh)

    # Compute gradients
    compute_gradients_least_squares(mesh)

    # Create plots
    vis.plot_all(filename='example3_cavity.png')

    # Extract centerline velocities for comparison with benchmark
    print("\nCenterline velocities (for benchmark comparison):")

    # U velocity along vertical centerline (x=0.5)
    centerline_cells = [cell for cell in mesh.cells
                       if abs(cell.center[0] - 0.5) < 0.02 and cell.cell_type == 'fluid']
    centerline_cells.sort(key=lambda c: c.center[1])

    print("\nU velocity along vertical centerline (x=0.5):")
    print("y\t\tu")
    for cell in centerline_cells[::5]:  # Print every 5th point
        print(f"{cell.center[1]:.4f}\t\t{cell.u:.6f}")

    print("\nExample 3 completed!")
    print(f"Results saved to: example3_cavity.png")


def example_4_convergence_study():
    """Example 4: Mesh convergence study"""
    print("\n" + "="*60)
    print("Example 4: Mesh Convergence Study")
    print("="*60)

    mesh_sizes = [20, 30, 40, 50]
    results = []

    for nx in mesh_sizes:
        ny = nx
        print(f"\nRunning with {nx}x{ny} mesh...")

        # Create mesh
        mesh = MeshGenerator.generate_structured_quad(
            nx=nx,
            ny=ny,
            domain_bounds=[0, 1, 0, 1]
        )

        # Create solver
        solver = FVMSolver(mesh, viscosity=0.01, density=1.0)
        solver.set_initial_conditions(u_init=0.0, v_init=0.0, p_init=0.0)
        solver.set_boundary_conditions(
            inlet_velocity=(1.0, 0.0),
            outlet_pressure=0.0
        )

        # Run simulation
        solver.run(n_steps=100, output_interval=100, cfl_max=0.5)

        # Compute statistics
        u_vals = np.array([cell.u for cell in mesh.cells if cell.cell_type == 'fluid'])
        v_vals = np.array([cell.v for cell in mesh.cells if cell.cell_type == 'fluid'])
        p_vals = np.array([cell.p for cell in mesh.cells if cell.cell_type == 'fluid'])

        u_max = np.max(np.abs(u_vals))
        v_max = np.max(np.abs(v_vals))
        p_max = np.max(np.abs(p_vals))

        results.append({
            'nx': nx,
            'n_cells': mesh.n_cells,
            'u_max': u_max,
            'v_max': v_max,
            'p_max': p_max
        })

        print(f"  u_max: {u_max:.6f}, v_max: {v_max:.6f}, p_max: {p_max:.6f}")

    # Plot convergence
    print("\nCreating convergence plot...")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    n_cells = [r['n_cells'] for r in results]
    u_max = [r['u_max'] for r in results]
    v_max = [r['v_max'] for r in results]
    p_max = [r['p_max'] for r in results]

    axes[0].plot(n_cells, u_max, 'o-', linewidth=2, markersize=8)
    axes[0].set_xlabel('Number of Cells')
    axes[0].set_ylabel('Max |u|')
    axes[0].set_title('U Velocity Convergence')
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(n_cells, v_max, 'o-', linewidth=2, markersize=8)
    axes[1].set_xlabel('Number of Cells')
    axes[1].set_ylabel('Max |v|')
    axes[1].set_title('V Velocity Convergence')
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(n_cells, p_max, 'o-', linewidth=2, markersize=8)
    axes[2].set_xlabel('Number of Cells')
    axes[2].set_ylabel('Max |p|')
    axes[2].set_title('Pressure Convergence')
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('example4_convergence.png', dpi=150, bbox_inches='tight')
    plt.close()

    print("\nExample 4 completed!")
    print(f"Results saved to: example4_convergence.png")


def main():
    """Run all examples"""
    print("="*60)
    print("FVM Examples")
    print("="*60)
    print("\nThis script demonstrates various FVM capabilities:")
    print("  1. Simple channel flow")
    print("  2. Channel with obstacle")
    print("  3. Lid-driven cavity (benchmark)")
    print("  4. Mesh convergence study")
    print("\nSelect example to run (1-4, or 0 for all):")

    try:
        choice = input("Enter choice: ").strip()

        if choice == '0':
            example_1_simple_channel()
            example_2_channel_with_obstacle()
            example_3_lid_driven_cavity()
            example_4_convergence_study()
        elif choice == '1':
            example_1_simple_channel()
        elif choice == '2':
            example_2_channel_with_obstacle()
        elif choice == '3':
            example_3_lid_driven_cavity()
        elif choice == '4':
            example_4_convergence_study()
        else:
            print("Invalid choice. Running Example 1 by default.")
            example_1_simple_channel()

    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60)


if __name__ == '__main__':
    main()
