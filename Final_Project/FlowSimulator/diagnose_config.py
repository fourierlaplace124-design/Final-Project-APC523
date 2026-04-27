"""
Diagnostic tool to analyze configuration and identify issues
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon


def analyze_config(config_file):
    """
    Analyze configuration file and identify potential issues

    Parameters:
        config_file: Path to JSON configuration file
    """
    print("=" * 60)
    print("Configuration Diagnostic Tool")
    print("=" * 60)

    # Load configuration
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)

    print(f"\nAnalyzing: {config_file}")
    print("\n" + "-" * 60)
    print("SHAPES SUMMARY")
    print("-" * 60)

    shapes_by_type = {'domain': [], 'obstacle': [], 'inlet': [], 'outlet': []}

    for i, shape in enumerate(config['shapes']):
        shape_type = shape['type']
        points = np.array(shape['points'])

        shapes_by_type[shape_type].append(points)

        # Calculate bounding box
        xmin, ymin = points.min(axis=0)
        xmax, ymax = points.max(axis=0)

        print(f"\nShape {i+1}: {shape_type.upper()}")
        print(f"  Number of vertices: {len(points)}")
        print(f"  Bounding box: X=[{xmin:.1f}, {xmax:.1f}], Y=[{ymin:.1f}, {ymax:.1f}]")
        print(f"  Area (approx): {(xmax-xmin) * (ymax-ymin):.1f}")

    # Check for issues
    print("\n" + "-" * 60)
    print("ISSUE DETECTION")
    print("-" * 60)

    issues_found = False

    # Issue 1: Check if domain exists
    if len(shapes_by_type['domain']) == 0:
        print("\nCRITICAL: No domain defined!")
        issues_found = True

    # Issue 2: Check if inlet/outlet exist
    if len(shapes_by_type['inlet']) == 0:
        print("\nWARNING: No inlet defined!")
        issues_found = True

    if len(shapes_by_type['outlet']) == 0:
        print("\nWARNING: No outlet defined!")
        issues_found = True

    # Issue 3: Check for overlapping regions
    print("\nChecking for overlapping regions...")

    # Check obstacle-outlet overlap
    for i, obs_points in enumerate(shapes_by_type['obstacle']):
        obs_bbox = [obs_points[:, 0].min(), obs_points[:, 0].max(),
                    obs_points[:, 1].min(), obs_points[:, 1].max()]

        for j, out_points in enumerate(shapes_by_type['outlet']):
            out_bbox = [out_points[:, 0].min(), out_points[:, 0].max(),
                       out_points[:, 1].min(), out_points[:, 1].max()]

            # Check bounding box overlap
            x_overlap = not (obs_bbox[1] < out_bbox[0] or obs_bbox[0] > out_bbox[1])
            y_overlap = not (obs_bbox[3] < out_bbox[2] or obs_bbox[2] > out_bbox[3])

            if x_overlap and y_overlap:
                print(f"\nPROBLEM: Obstacle {i+1} overlaps with Outlet {j+1}!")
                print(f"   Obstacle bbox: X=[{obs_bbox[0]:.1f}, {obs_bbox[1]:.1f}], Y=[{obs_bbox[2]:.1f}, {obs_bbox[3]:.1f}]")
                print(f"   Outlet bbox:   X=[{out_bbox[0]:.1f}, {out_bbox[1]:.1f}], Y=[{out_bbox[2]:.1f}, {out_bbox[3]:.1f}]")
                print(f"   -> This will cause flow to pass through the obstacle!")
                issues_found = True

    # Check obstacle-inlet overlap
    for i, obs_points in enumerate(shapes_by_type['obstacle']):
        obs_bbox = [obs_points[:, 0].min(), obs_points[:, 0].max(),
                    obs_points[:, 1].min(), obs_points[:, 1].max()]

        for j, in_points in enumerate(shapes_by_type['inlet']):
            in_bbox = [in_points[:, 0].min(), in_points[:, 0].max(),
                      in_points[:, 1].min(), in_points[:, 1].max()]

            x_overlap = not (obs_bbox[1] < in_bbox[0] or obs_bbox[0] > in_bbox[1])
            y_overlap = not (obs_bbox[3] < in_bbox[2] or obs_bbox[2] > in_bbox[3])

            if x_overlap and y_overlap:
                print(f"\nPROBLEM: Obstacle {i+1} overlaps with Inlet {j+1}!")
                print(f"   -> This will block the inlet!")
                issues_found = True

    # Issue 4: Check flow parameters
    print("\n" + "-" * 60)
    print("FLOW PARAMETERS")
    print("-" * 60)

    flow_params = config['flow_params']
    grid = config['grid']

    print(f"\nReynolds number: {flow_params['reynolds']}")
    print(f"Inlet velocity: {flow_params['inlet_velocity']}")
    print(f"Viscosity: {flow_params['viscosity']}")
    print(f"Time step: {flow_params['dt']}")
    print(f"Grid: {grid['nx']} x {grid['ny']}")

    # Estimate CFL number
    if len(shapes_by_type['domain']) > 0:
        domain_points = shapes_by_type['domain'][0]
        Lx = domain_points[:, 0].max() - domain_points[:, 0].min()
        Ly = domain_points[:, 1].max() - domain_points[:, 1].min()
        dx = Lx / (grid['nx'] - 1)
        dy = Ly / (grid['ny'] - 1)

        cfl = flow_params['inlet_velocity'] * flow_params['dt'] / min(dx, dy)
        print(f"\nEstimated CFL number: {cfl:.4f}")

        if cfl >= 1.0:
            print("WARNING: CFL condition not satisfied (CFL >= 1.0)!")
            print("   -> Simulation may be unstable!")
            print(f"   -> Recommended dt < {min(dx, dy) / flow_params['inlet_velocity']:.6f}")
            issues_found = True

    # Visualize geometry
    print("\n" + "-" * 60)
    print("GEOMETRY VISUALIZATION")
    print("-" * 60)
    print("\nGenerating geometry plot...")

    fig, ax = plt.subplots(figsize=(12, 10))

    colors = {'domain': 'blue', 'obstacle': 'gray', 'inlet': 'green', 'outlet': 'red'}
    alphas = {'domain': 0.1, 'obstacle': 0.6, 'inlet': 0.5, 'outlet': 0.5}

    for shape_type, shapes_list in shapes_by_type.items():
        for points in shapes_list:
            polygon = MplPolygon(points, facecolor=colors[shape_type],
                                edgecolor='black', alpha=alphas[shape_type],
                                linewidth=2, label=shape_type.capitalize())
            ax.add_patch(polygon)

            # Add labels
            centroid = points.mean(axis=0)
            ax.text(centroid[0], centroid[1], shape_type.upper(),
                   ha='center', va='center', fontsize=10, fontweight='bold')

    # Remove duplicate labels
    handles, labels = ax.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax.legend(by_label.values(), by_label.keys(), loc='upper right')

    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title('Configuration Geometry')
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('config_diagnostic.png', dpi=150, bbox_inches='tight')
    print("Geometry plot saved: config_diagnostic.png")

    # Summary
    print("\n" + "=" * 60)
    if issues_found:
        print("ISSUES FOUND - Please fix the configuration!")
    else:
        print("No major issues detected")
    print("=" * 60)

    plt.show()


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    else:
        config_file = 'Exp1.json'

    try:
        analyze_config(config_file)
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_file}' not found!")
        print("\nUsage: python diagnose_config.py [config_file.json]")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
