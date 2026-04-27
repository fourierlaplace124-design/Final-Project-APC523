"""
FVM Module - Finite Volume Method for Unstructured Meshes

This module provides a complete implementation of the Finite Volume Method
for solving incompressible Navier-Stokes equations on unstructured meshes.

Main Components:
    - UnstructuredMesh: Core mesh data structure
    - MeshGenerator: Mesh generation utilities
    - FVMSolver: Navier-Stokes solver using fractional step method
    - FVMVisualizer: Visualization tools for results
    - Gradient calculation: Least squares and Green-Gauss methods
    - Face reconstruction: Linear interpolation with gradient limiting
    - Flux calculation: Convective and diffusive fluxes

Example:
    >>> from fvm import MeshGenerator, FVMSolver, FVMVisualizer
    >>> mesh = MeshGenerator.generate_structured_quad(50, 50, [0, 1, 0, 1])
    >>> solver = FVMSolver(mesh, viscosity=0.01)
    >>> solver.set_boundary_conditions(inlet_velocity=(1.0, 0.0))
    >>> solver.run(n_steps=100)
    >>> vis = FVMVisualizer(mesh)
    >>> vis.plot_all('results.png')
"""

from .unstructured_mesh import UnstructuredMesh, Vertex, Face, Cell
from .mesh_generators import MeshGenerator
from .fvm_solver import FVMSolver
from .fvm_visualizer import FVMVisualizer
from .gradient import compute_gradients_least_squares, compute_gradients_green_gauss
from .reconstruction import reconstruct_face_values, compute_gradient_limiters
from .flux import compute_fluxes, compute_pressure_flux, accumulate_fluxes_to_cells

__version__ = "1.0.0"
__author__ = "FlowSimulator Team"

__all__ = [
    # Core data structures
    'UnstructuredMesh',
    'Vertex',
    'Face',
    'Cell',

    # Mesh generation
    'MeshGenerator',

    # Solver
    'FVMSolver',

    # Visualization
    'FVMVisualizer',

    # Gradient calculation
    'compute_gradients_least_squares',
    'compute_gradients_green_gauss',

    # Reconstruction
    'reconstruct_face_values',
    'compute_gradient_limiters',

    # Flux calculation
    'compute_fluxes',
    'compute_pressure_flux',
    'accumulate_fluxes_to_cells',
]
