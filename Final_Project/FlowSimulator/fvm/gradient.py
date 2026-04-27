"""
Gradient Calculation for Unstructured Meshes
Uses least squares method for arbitrary cell connectivity
"""

import numpy as np


def compute_gradients_least_squares(mesh):
    """
    Compute gradients using least squares method

    For unstructured meshes, this is the most robust method.
    Solves: min ||A * grad - b||^2

    Parameters:
        mesh: UnstructuredMesh object
    """
    for cell in mesh.cells:
        if cell.cell_type != 'fluid':
            cell.grad_u = np.zeros(2)
            cell.grad_v = np.zeros(2)
            cell.grad_p = np.zeros(2)
            continue

        if len(cell.neighbors) < 2:
            # Not enough neighbors to compute gradient
            cell.grad_u = np.zeros(2)
            cell.grad_v = np.zeros(2)
            cell.grad_p = np.zeros(2)
            continue

        # Build least squares system: A * grad = b
        A = []
        b_u = []
        b_v = []
        b_p = []

        for neighbor_id in cell.neighbors:
            neighbor = mesh.cells[neighbor_id]

            # Position difference
            dx = neighbor.center[0] - cell.center[0]
            dy = neighbor.center[1] - cell.center[1]

            # Weight (inverse distance squared)
            distance_sq = dx**2 + dy**2
            weight = 1.0 / (distance_sq + 1e-10)

            A.append([dx * weight, dy * weight])
            b_u.append((neighbor.u - cell.u) * weight)
            b_v.append((neighbor.v - cell.v) * weight)
            b_p.append((neighbor.p - cell.p) * weight)

        A = np.array(A)
        b_u = np.array(b_u)
        b_v = np.array(b_v)
        b_p = np.array(b_p)

        # Solve least squares problem
        try:
            cell.grad_u = np.linalg.lstsq(A, b_u, rcond=None)[0]
            cell.grad_v = np.linalg.lstsq(A, b_v, rcond=None)[0]
            cell.grad_p = np.linalg.lstsq(A, b_p, rcond=None)[0]
        except:
            cell.grad_u = np.zeros(2)
            cell.grad_v = np.zeros(2)
            cell.grad_p = np.zeros(2)


def compute_gradients_green_gauss(mesh):
    """
    Compute gradients using Green-Gauss theorem

    grad(phi) = 1/V * sum(phi_face * n * A)

    Parameters:
        mesh: UnstructuredMesh object
    """
    for cell in mesh.cells:
        if cell.cell_type != 'fluid':
            cell.grad_u = np.zeros(2)
            cell.grad_v = np.zeros(2)
            cell.grad_p = np.zeros(2)
            continue

        grad_u = np.zeros(2)
        grad_v = np.zeros(2)
        grad_p = np.zeros(2)

        for face_id in cell.faces:
            face = mesh.faces[face_id]

            # Determine face value (average of owner and neighbor)
            if face.neighbor is not None:
                owner = mesh.cells[face.owner]
                neighbor = mesh.cells[face.neighbor]

                u_face = 0.5 * (owner.u + neighbor.u)
                v_face = 0.5 * (owner.v + neighbor.v)
                p_face = 0.5 * (owner.p + neighbor.p)
            else:
                # Boundary face
                u_face = cell.u
                v_face = cell.v
                p_face = cell.p

            # Determine normal direction
            if face.owner == cell.id:
                normal = face.normal
            else:
                normal = -face.normal

            # Accumulate gradient
            grad_u += u_face * normal * face.area
            grad_v += v_face * normal * face.area
            grad_p += p_face * normal * face.area

        # Divide by cell volume
        cell.grad_u = grad_u / cell.volume
        cell.grad_v = grad_v / cell.volume
        cell.grad_p = grad_p / cell.volume


if __name__ == '__main__':
    # Test gradient calculation
    from .mesh_generators import MeshGenerator

    print("Testing Gradient Calculation\n")

    # Create test mesh
    mesh = MeshGenerator.generate_structured_quad(10, 10, [0, 1, 0, 1])

    # Set test field: u = x^2, v = y^2
    # Analytical gradients: du/dx = 2x, du/dy = 0, dv/dx = 0, dv/dy = 2y
    for cell in mesh.cells:
        x, y = cell.center
        cell.u = x**2
        cell.v = y**2
        cell.p = x + y

    # Compute gradients
    compute_gradients_least_squares(mesh)

    # Check accuracy
    print("Checking gradient accuracy (u = x^2, v = y^2):")
    errors_u = []
    errors_v = []

    for cell in mesh.cells:
        x, y = cell.center

        # Analytical gradients
        grad_u_exact = np.array([2*x, 0.0])
        grad_v_exact = np.array([0.0, 2*y])

        # Computed gradients
        error_u = np.linalg.norm(cell.grad_u - grad_u_exact)
        error_v = np.linalg.norm(cell.grad_v - grad_v_exact)

        errors_u.append(error_u)
        errors_v.append(error_v)

    print(f"  Max error in grad_u: {max(errors_u):.6f}")
    print(f"  Max error in grad_v: {max(errors_v):.6f}")
    print(f"  Mean error in grad_u: {np.mean(errors_u):.6f}")
    print(f"  Mean error in grad_v: {np.mean(errors_v):.6f}")

    print("\nGradient calculation test completed!")
