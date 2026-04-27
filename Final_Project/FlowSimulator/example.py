"""
Example Script: Flow Around Cylinder Simulation
Demonstrates how to use FlowSimulator for complete fluid simulation
"""

import numpy as np
import matplotlib.pyplot as plt
from mesh_generator import FiniteDifferenceMesh
from solver import NavierStokesSolver
from visualizer import FlowVisualizer


def cylinder_flow_example():
    """Flow around cylinder example"""

    print("=" * 60)
    print("Flow Around Cylinder Simulation Example")
    print("=" * 60)

    # 1. Create mesh
    print("\nStep 1: Create computational mesh...")
    nx, ny = 120, 80
    domain_bounds = [0, 12, 0, 8]
    mesh = FiniteDifferenceMesh(nx, ny, domain_bounds)
    print(f"Mesh size: {nx} × {ny}")
    print(f"Grid spacing: Δx = {mesh.dx:.4f}, Δy = {mesh.dy:.4f}")

    # 2. Add circular obstacle
    print("\nStep 2: Add cylinder obstacle...")
    cylinder_center = [4.0, 4.0]
    cylinder_radius = 0.5

    theta = np.linspace(0, 2*np.pi, 100)
    obstacle_points = np.column_stack([
        cylinder_center[0] + cylinder_radius * np.cos(theta),
        cylinder_center[1] + cylinder_radius * np.sin(theta)
    ])
    mesh.mark_obstacle(obstacle_points)
    print(f"Cylinder center: ({cylinder_center[0]}, {cylinder_center[1]})")
    print(f"Cylinder radius: {cylinder_radius}")

    # 3. Mark inlet and outlet
    print("\nStep 3: Set boundary conditions...")
    # Inlet (left boundary)
    inlet_points = [[0, 2], [0, 6], [1, 6], [1, 2]]
    mesh.mark_inlet(inlet_points)

    # Outlet (right boundary)
    outlet_points = [[11, 2], [11, 6], [12, 6], [12, 2]]
    mesh.mark_outlet(outlet_points)

    # Set inlet velocity
    inlet_velocity = 1.0
    mesh.set_boundary_conditions(inlet_velocity=inlet_velocity)
    print(f"Inlet velocity: {inlet_velocity} m/s")

    # 4. Visualize mesh
    print("\nStep 4: Visualize mesh...")
    fig, ax = mesh.visualize_mesh()
    plt.savefig('cylinder_mesh.png', dpi=150, bbox_inches='tight')
    print("Mesh plot saved: cylinder_mesh.png")
    plt.close()

    # 5. Create solver
    print("\nStep 5: Initialize solver...")
    flow_params = {
        'reynolds': 100,
        'viscosity': 0.01,
        'dt': 0.005
    }
    solver_params = {
        'spatial_scheme': 'Central Difference',
        'temporal_scheme': 'Explicit Euler'
    }

    solver = NavierStokesSolver(mesh, flow_params, solver_params)
    print(f"Reynolds number Re = {flow_params['reynolds']}")
    print(f"Kinematic viscosity ν = {flow_params['viscosity']}")
    print(f"Time step Δt = {flow_params['dt']}")

    # Check CFL condition
    cfl = inlet_velocity * flow_params['dt'] / min(mesh.dx, mesh.dy)
    print(f"CFL number: {cfl:.4f} (recommended < 1.0)")

    # 6. Run simulation
    print("\nStep 6: Run simulation...")
    total_time = 20.0
    output_interval = 100

    solver.run_simulation(total_time, output_interval)

    # 7. Visualize results
    print("\nStep 7: Generate result plots...")
    vis = FlowVisualizer(mesh)

    # Plot all results
    vis.plot_all(save_path='cylinder_results.png')
    print("Comprehensive results saved: cylinder_results.png")

    # Plot velocity field separately
    fig, ax = vis.plot_velocity_field(skip=3)
    plt.savefig('cylinder_velocity.png', dpi=150, bbox_inches='tight')
    print("Velocity field plot saved: cylinder_velocity.png")
    plt.close()

    # Plot streamlines separately
    fig, ax = vis.plot_streamlines(density=2)
    plt.savefig('cylinder_streamlines.png', dpi=150, bbox_inches='tight')
    print("Streamlines plot saved: cylinder_streamlines.png")
    plt.close()

    # Plot vorticity separately
    fig, ax = vis.plot_vorticity()
    plt.savefig('cylinder_vorticity.png', dpi=150, bbox_inches='tight')
    print("Vorticity plot saved: cylinder_vorticity.png")
    plt.close()

    # 8. Export mesh data
    print("\nStep 8: Export data...")
    mesh.export_to_file('cylinder_mesh_data.json')

    print("\n" + "=" * 60)
    print("Simulation complete!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  - cylinder_mesh.png          (Mesh plot)")
    print("  - cylinder_results.png       (Comprehensive results)")
    print("  - cylinder_velocity.png      (Velocity field)")
    print("  - cylinder_streamlines.png   (Streamlines)")
    print("  - cylinder_vorticity.png     (Vorticity field)")
    print("  - cylinder_mesh_data.json    (Mesh data)")


def channel_flow_example():
    """Channel flow example"""

    print("\n" + "=" * 60)
    print("Channel Flow Simulation Example")
    print("=" * 60)

    # Create mesh
    print("\nCreate channel mesh...")
    nx, ny = 100, 50
    mesh = FiniteDifferenceMesh(nx, ny, [0, 10, 0, 2])

    # Set boundary conditions
    inlet_points = [[0, 0.5], [0, 1.5], [0.5, 1.5], [0.5, 0.5]]
    mesh.mark_inlet(inlet_points)

    outlet_points = [[9.5, 0.5], [9.5, 1.5], [10, 1.5], [10, 0.5]]
    mesh.mark_outlet(outlet_points)

    mesh.set_boundary_conditions(inlet_velocity=1.0)

    # Visualize
    fig, ax = mesh.visualize_mesh()
    plt.savefig('channel_mesh.png', dpi=150, bbox_inches='tight')
    print("Channel mesh saved: channel_mesh.png")
    plt.close()

    print("Channel flow example complete!")


def backward_facing_step_example():
    """Backward facing step flow example"""

    print("\n" + "=" * 60)
    print("Backward Facing Step Flow Simulation Example")
    print("=" * 60)

    # Create mesh
    print("\nCreate backward facing step mesh...")
    nx, ny = 150, 60
    mesh = FiniteDifferenceMesh(nx, ny, [0, 15, 0, 3])

    # Add step obstacle
    step_points = [[0, 0], [3, 0], [3, 1], [0, 1]]
    mesh.mark_obstacle(step_points)

    # Set boundary conditions
    inlet_points = [[0, 1], [0, 3], [0.5, 3], [0.5, 1]]
    mesh.mark_inlet(inlet_points)

    outlet_points = [[14.5, 0], [14.5, 3], [15, 3], [15, 0]]
    mesh.mark_outlet(outlet_points)

    mesh.set_boundary_conditions(inlet_velocity=1.0)

    # Visualize
    fig, ax = mesh.visualize_mesh()
    plt.savefig('step_mesh.png', dpi=150, bbox_inches='tight')
    print("Backward facing step mesh saved: step_mesh.png")
    plt.close()

    print("Backward facing step flow example complete!")


if __name__ == '__main__':
    # Run flow around cylinder example
    cylinder_flow_example()

    # Optional: run other examples
    # channel_flow_example()
    # backward_facing_step_example()

    print("\nAll examples completed!")
