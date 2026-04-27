"""
Run simulation from exported configuration file
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from Final_Project.FlowSimulator.mesh_generator import generate_mesh_from_config
from Final_Project.FlowSimulator.solver import NavierStokesSolver
from Final_Project.FlowSimulator.visualizer import FlowVisualizer


def run_from_config(config_file):
    """
    Run simulation from configuration file

    Parameters:
        config_file: Path to JSON configuration file
    """
    print("=" * 60)
    print("Running Simulation from Configuration")
    print("=" * 60)

    # Load configuration
    print(f"\nLoading configuration from: {config_file}")
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)

    # Generate mesh
    print("\nGenerating mesh...")
    mesh = generate_mesh_from_config(config)
    print(f"Mesh size: {mesh.nx} × {mesh.ny}")
    print(f"Grid spacing: Δx = {mesh.dx:.4f}, Δy = {mesh.dy:.4f}")

    # Visualize mesh
    print("\nVisualizing mesh...")
    fig, ax = mesh.visualize_mesh()
    plt.savefig('simulation_mesh.png', dpi=150, bbox_inches='tight')
    print("Mesh saved: simulation_mesh.png")
    plt.close()

    # Create solver
    print("\nInitializing solver...")
    flow_params = config['flow_params']
    solver_params = config['solver']

    solver = NavierStokesSolver(mesh, flow_params, solver_params)
    print(f"Reynolds number Re = {flow_params['reynolds']}")
    print(f"Kinematic viscosity ν = {flow_params['viscosity']}")
    print(f"Time step Δt = {flow_params['dt']}")

    # Check CFL condition
    inlet_velocity = flow_params['inlet_velocity']
    cfl = inlet_velocity * flow_params['dt'] / min(mesh.dx, mesh.dy)
    print(f"CFL number: {cfl:.4f} (recommended < 1.0)")

    if cfl >= 1.0:
        print("WARNING: CFL condition not satisfied! Consider reducing time step.")

    # Run simulation
    print("\nRunning simulation...")
    total_time = 10.0  # You can adjust this
    output_interval = 50

    solver.run_simulation(total_time, output_interval)

    # Visualize results
    print("\nGenerating result plots...")
    vis = FlowVisualizer(mesh)

    # Plot all results
    vis.plot_all(save_path='simulation_results.png')
    print("Results saved: simulation_results.png")

    # Plot velocity field
    fig, ax = vis.plot_velocity_field(skip=3)
    plt.savefig('simulation_velocity.png', dpi=150, bbox_inches='tight')
    print("Velocity field saved: simulation_velocity.png")
    plt.close()

    # Plot streamlines
    fig, ax = vis.plot_streamlines(density=2)
    plt.savefig('simulation_streamlines.png', dpi=150, bbox_inches='tight')
    print("Streamlines saved: simulation_streamlines.png")
    plt.close()

    # Plot vorticity
    fig, ax = vis.plot_vorticity()
    plt.savefig('simulation_vorticity.png', dpi=150, bbox_inches='tight')
    print("Vorticity saved: simulation_vorticity.png")
    plt.close()

    # Export mesh data
    print("\nExporting mesh data...")
    mesh.export_to_file('simulation_mesh_data.json')

    print("\n" + "=" * 60)
    print("Simulation Complete!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  - simulation_mesh.png")
    print("  - simulation_results.png")
    print("  - simulation_velocity.png")
    print("  - simulation_streamlines.png")
    print("  - simulation_vorticity.png")
    print("  - simulation_mesh_data.json")


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    else:
        # Default configuration file
        config_file = 'config.json'

    try:
        run_from_config(config_file)
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_file}' not found!")
        print("\nUsage: python run_simulation.py [config_file.json]")
        print("Example: python run_simulation.py my_config.json")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
