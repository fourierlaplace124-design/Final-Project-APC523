"""
Test script to verify all new features
Run this before starting the full batch experiment
"""

import numpy as np
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mesh_generator import FiniteDifferenceMesh
from solver import NavierStokesSolver
from visualizer import FlowVisualizer
from convergence_analysis import GridConvergenceAnalyzer
from batch_experiment import BatchExperimentManager


def test_convergence_monitoring():
    """Test convergence monitoring features"""
    print("\n" + "="*70)
    print("TEST 1: Convergence Monitoring")
    print("="*70)

    # Create simple mesh
    mesh = FiniteDifferenceMesh(40, 20, [0, 10, 0, 4])

    # Add obstacle
    obstacle = np.array([
        [4.7500, 2.0000], [4.3750, 2.6495], [3.6250, 2.6495],
        [3.2500, 2.0000], [3.6250, 1.3505], [4.3750, 1.3505]
    ])
    mesh.mark_obstacle(obstacle)
    mesh.set_boundary_conditions(inlet_velocity=1.0)

    # Setup solver
    flow_params = {
        'reynolds': 20,
        'viscosity': 0.05,
        'dt': 0.002,
        'inlet_velocity': 1.0
    }

    solver_params = {
        'spatial_scheme': '中心差分',
        'temporal_scheme': '显式欧拉',
        'convergence_tolerance': 1e-5,
        'max_iterations': 1000,
        'check_convergence_interval': 10
    }

    solver = NavierStokesSolver(mesh, flow_params, solver_params)

    # Run short simulation
    result = solver.run_simulation(total_time=2.0, output_interval=50, convergence_check=True)

    # Check results
    assert 'converged' in result, "Missing 'converged' in result"
    assert 'final_C_d' in result, "Missing 'final_C_d' in result"
    assert 'final_C_l' in result, "Missing 'final_C_l' in result"
    assert len(solver.residual_history) > 0, "No residual history recorded"
    assert len(solver.cfl_history) > 0, "No CFL history recorded"

    print(f"\n✓ Convergence monitoring works!")
    print(f"  - Residual history: {len(solver.residual_history)} entries")
    print(f"  - CFL history: {len(solver.cfl_history)} entries")
    print(f"  - Final C_d: {result['final_C_d']:.4f}")
    print(f"  - Final C_l: {result['final_C_l']:.4f}")

    return solver


def test_history_export(solver):
    """Test history export functionality"""
    print("\n" + "="*70)
    print("TEST 2: History Export")
    print("="*70)

    test_file = 'test_history.csv'
    solver.export_history(test_file)

    # Check file exists
    assert os.path.exists(test_file), "History file not created"

    # Read and verify
    with open(test_file, 'r') as f:
        lines = f.readlines()
        assert len(lines) > 1, "History file is empty"
        assert 'Time' in lines[0], "Missing header in history file"
        assert 'Residual' in lines[0], "Missing Residual column"
        assert 'CFL' in lines[0], "Missing CFL column"
        assert 'C_d' in lines[0], "Missing C_d column"

    print(f"\n✓ History export works!")
    print(f"  - File created: {test_file}")
    print(f"  - Lines written: {len(lines)}")

    # Cleanup
    os.remove(test_file)


def test_grid_convergence_analysis():
    """Test grid convergence analysis tools"""
    print("\n" + "="*70)
    print("TEST 3: Grid Convergence Analysis")
    print("="*70)

    analyzer = GridConvergenceAnalyzer()

    # Add mock results (simulating three grids)
    analyzer.add_result("80x32", 0.125, {
        'C_d': 1.50,
        'C_l': 0.02,
        'max_u': 1.8
    })

    analyzer.add_result("120x48", 0.0833, {
        'C_d': 1.45,
        'C_l': 0.015,
        'max_u': 1.75
    })

    analyzer.add_result("160x64", 0.0625, {
        'C_d': 1.43,
        'C_l': 0.012,
        'max_u': 1.73
    })

    # Test Richardson extrapolation
    richardson = analyzer.compute_richardson_extrapolation('C_d')
    assert 'apparent_order' in richardson, "Missing apparent_order"
    assert 'extrapolated_value' in richardson, "Missing extrapolated_value"

    print(f"\n✓ Richardson extrapolation works!")
    print(f"  - Apparent order: {richardson['apparent_order']:.3f}")
    print(f"  - Extrapolated C_d: {richardson['extrapolated_value']:.4f}")

    # Test GCI
    gci = analyzer.compute_gci('C_d')
    assert 'GCI_fine' in gci, "Missing GCI_fine"
    assert 'GCI_medium' in gci, "Missing GCI_medium"

    print(f"\n✓ GCI computation works!")
    print(f"  - GCI_fine: {gci['GCI_fine']:.2f}%")
    print(f"  - GCI_medium: {gci['GCI_medium']:.2f}%")

    # Test export
    test_file = 'test_convergence.csv'
    analyzer.export_to_csv(test_file)
    assert os.path.exists(test_file), "Convergence file not created"

    print(f"\n✓ Convergence export works!")
    print(f"  - File created: {test_file}")

    # Cleanup
    os.remove(test_file)


def test_batch_manager():
    """Test batch experiment manager"""
    print("\n" + "="*70)
    print("TEST 4: Batch Experiment Manager")
    print("="*70)

    manager = BatchExperimentManager(output_dir='test_batch_output')

    # Test obstacle creation
    obstacle = manager.create_obstacle_geometry()
    assert obstacle.shape == (6, 2), "Obstacle has wrong shape"
    print(f"\n✓ Obstacle geometry created: {obstacle.shape}")

    # Test mesh creation
    mesh = manager.create_mesh(40, 20)
    assert mesh.nx == 40, "Wrong mesh nx"
    assert mesh.ny == 20, "Wrong mesh ny"
    print(f"✓ Mesh created: {mesh.nx}x{mesh.ny}")

    # Test viscosity calculation
    nu = manager.get_viscosity(100)
    assert abs(nu - 0.02) < 1e-10, "Wrong viscosity calculation"
    print(f"✓ Viscosity calculation: Re=100 → nu={nu}")

    # Test time step calculation
    dt = manager.get_time_step(80, 32, 100)
    assert dt > 0, "Time step is not positive"
    print(f"✓ Time step calculation: dt={dt:.6f}")

    # Test single case (very short run)
    print("\n  Running single test case (Re=20, 40x20, 1 second)...")
    try:
        result = manager.run_single_case(reynolds_number=20, nx=40, ny=20, max_time=1.0)
        print(f"✓ Single case completed!")
        print(f"  - Converged: {result['converged']}")
        print(f"  - C_d: {result['C_d']:.4f}")
    except Exception as e:
        print(f"✗ Single case failed: {e}")
        import traceback
        traceback.print_exc()

    # Check output directory structure
    assert os.path.exists('test_batch_output'), "Output directory not created"
    assert os.path.exists('test_batch_output/figures'), "Figures directory not created"
    assert os.path.exists('test_batch_output/data'), "Data directory not created"
    assert os.path.exists('test_batch_output/history'), "History directory not created"

    print(f"\n✓ Batch manager works!")
    print(f"  - Output directory created")
    print(f"  - Subdirectories created")

    # Cleanup
    import shutil
    if os.path.exists('test_batch_output'):
        shutil.rmtree('test_batch_output')
        print(f"  - Test output cleaned up")


def test_stability_monitoring():
    """Test stability monitoring features"""
    print("\n" + "="*70)
    print("TEST 5: Stability Monitoring")
    print("="*70)

    # Create mesh
    mesh = FiniteDifferenceMesh(40, 20, [0, 10, 0, 4])
    obstacle = np.array([
        [4.7500, 2.0000], [4.3750, 2.6495], [3.6250, 2.6495],
        [3.2500, 2.0000], [3.6250, 1.3505], [4.3750, 1.3505]
    ])
    mesh.mark_obstacle(obstacle)
    mesh.set_boundary_conditions(inlet_velocity=1.0)

    # Setup solver
    flow_params = {
        'reynolds': 20,
        'viscosity': 0.05,
        'dt': 0.002,
        'inlet_velocity': 1.0
    }

    solver_params = {
        'spatial_scheme': '中心差分',
        'temporal_scheme': '显式欧拉',
        'convergence_tolerance': 1e-5,
        'max_iterations': 100,
        'check_convergence_interval': 10
    }

    solver = NavierStokesSolver(mesh, flow_params, solver_params)

    # Test CFL calculation
    cfl = solver.compute_cfl_number()
    assert cfl >= 0, "CFL number is negative"
    print(f"\n✓ CFL calculation works: CFL = {cfl:.4f}")

    # Test divergence check
    diverged = solver.check_divergence()
    assert diverged == False, "False divergence detected"
    print(f"✓ Divergence check works: diverged = {diverged}")

    # Test with artificially bad values
    mesh.u[:] = np.nan
    diverged = solver.check_divergence()
    assert diverged == True, "Failed to detect NaN"
    print(f"✓ NaN detection works: diverged = {diverged}")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*70)
    print("RUNNING ALL TESTS")
    print("="*70)
    print("\nThis will verify that all new features are working correctly.")
    print("Expected time: ~2-3 minutes")

    try:
        # Test 1: Convergence monitoring
        solver = test_convergence_monitoring()

        # Test 2: History export
        test_history_export(solver)

        # Test 3: Grid convergence analysis
        test_grid_convergence_analysis()

        # Test 4: Batch manager
        test_batch_manager()

        # Test 5: Stability monitoring
        test_stability_monitoring()

        # Summary
        print("\n" + "="*70)
        print("ALL TESTS PASSED! ✓")
        print("="*70)
        print("\nYou can now run the full batch experiment:")
        print("  python batch_experiment.py")
        print("\nOr follow the EXPERIMENT_GUIDE.md for more options.")

    except Exception as e:
        print("\n" + "="*70)
        print("TEST FAILED! ✗")
        print("="*70)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        print("\nPlease fix the error before running the full experiment.")
        return False

    return True


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
