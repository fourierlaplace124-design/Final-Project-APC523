"""
Face Value Reconstruction for Unstructured Meshes
Interpolates cell-centered values to face centers using gradients
"""

import numpy as np


def reconstruct_face_values(mesh, limiter='barth_jespersen'):
    """
    Reconstruct face values using linear interpolation with gradient limiting

    For interior faces:
        phi_face = interpolation between owner and neighbor

    For boundary faces:
        phi_face = boundary condition or extrapolation

    Parameters:
        mesh: UnstructuredMesh object
        limiter: 'none', 'barth_jespersen', or 'venkatakrishnan'
    """
    # First compute limiters if needed
    if limiter != 'none':
        compute_gradient_limiters(mesh, limiter)

    # Reconstruct values at each face
    for face in mesh.faces:
        owner = mesh.cells[face.owner]

        if face.neighbor is not None:
            # Interior face: interpolate between owner and neighbor
            neighbor = mesh.cells[face.neighbor]

            # Distance from owner to face
            dx_owner = face.center - owner.center
            # Distance from neighbor to face
            dx_neighbor = face.center - neighbor.center

            # Get limiter values
            if limiter != 'none':
                limiter_u_owner = owner.limiter_u if hasattr(owner, 'limiter_u') else 1.0
                limiter_v_owner = owner.limiter_v if hasattr(owner, 'limiter_v') else 1.0
                limiter_p_owner = owner.limiter_p if hasattr(owner, 'limiter_p') else 1.0

                limiter_u_neighbor = neighbor.limiter_u if hasattr(neighbor, 'limiter_u') else 1.0
                limiter_v_neighbor = neighbor.limiter_v if hasattr(neighbor, 'limiter_v') else 1.0
                limiter_p_neighbor = neighbor.limiter_p if hasattr(neighbor, 'limiter_p') else 1.0
            else:
                limiter_u_owner = limiter_v_owner = limiter_p_owner = 1.0
                limiter_u_neighbor = limiter_v_neighbor = limiter_p_neighbor = 1.0

            # Reconstruct from owner side
            u_owner_face = owner.u + limiter_u_owner * np.dot(owner.grad_u, dx_owner)
            v_owner_face = owner.v + limiter_v_owner * np.dot(owner.grad_v, dx_owner)
            p_owner_face = owner.p + limiter_p_owner * np.dot(owner.grad_p, dx_owner)

            # Reconstruct from neighbor side
            u_neighbor_face = neighbor.u + limiter_u_neighbor * np.dot(neighbor.grad_u, dx_neighbor)
            v_neighbor_face = neighbor.v + limiter_v_neighbor * np.dot(neighbor.grad_v, dx_neighbor)
            p_neighbor_face = neighbor.p + limiter_p_neighbor * np.dot(neighbor.grad_p, dx_neighbor)

            # Average (central interpolation)
            face.u_face = 0.5 * (u_owner_face + u_neighbor_face)
            face.v_face = 0.5 * (v_owner_face + v_neighbor_face)
            face.p_face = 0.5 * (p_owner_face + p_neighbor_face)

        else:
            # Boundary face: use boundary conditions or extrapolation
            if face.boundary_type == 'inlet':
                # Inlet: prescribed velocity
                face.u_face = owner.u  # Should be set by BC
                face.v_face = owner.v
                face.p_face = owner.p + np.dot(owner.grad_p, face.center - owner.center)

            elif face.boundary_type == 'outlet':
                # Outlet: extrapolate
                dx = face.center - owner.center
                face.u_face = owner.u + np.dot(owner.grad_u, dx)
                face.v_face = owner.v + np.dot(owner.grad_v, dx)
                face.p_face = owner.p  # Prescribed pressure at outlet

            elif face.boundary_type == 'wall' or face.boundary_type == 'obstacle':
                # Wall: no-slip condition
                face.u_face = 0.0
                face.v_face = 0.0
                face.p_face = owner.p + np.dot(owner.grad_p, face.center - owner.center)

            else:
                # Default: extrapolate from owner
                dx = face.center - owner.center
                face.u_face = owner.u + np.dot(owner.grad_u, dx)
                face.v_face = owner.v + np.dot(owner.grad_v, dx)
                face.p_face = owner.p + np.dot(owner.grad_p, dx)


def compute_gradient_limiters(mesh, limiter_type='barth_jespersen'):
    """
    Compute gradient limiters to prevent overshoots/undershoots

    Barth-Jespersen limiter: ensures face values stay within neighbor min/max
    Venkatakrishnan limiter: smoother version with adjustable parameter

    Parameters:
        mesh: UnstructuredMesh object
        limiter_type: 'barth_jespersen' or 'venkatakrishnan'
    """
    for cell in mesh.cells:
        if cell.cell_type != 'fluid':
            cell.limiter_u = 0.0
            cell.limiter_v = 0.0
            cell.limiter_p = 0.0
            continue

        # Find min/max values among neighbors
        u_values = [cell.u]
        v_values = [cell.v]
        p_values = [cell.p]

        for neighbor_id in cell.neighbors:
            neighbor = mesh.cells[neighbor_id]
            u_values.append(neighbor.u)
            v_values.append(neighbor.v)
            p_values.append(neighbor.p)

        u_min, u_max = min(u_values), max(u_values)
        v_min, v_max = min(v_values), max(v_values)
        p_min, p_max = min(p_values), max(p_values)

        # Compute limiter for each variable
        if limiter_type == 'barth_jespersen':
            cell.limiter_u = compute_barth_jespersen_limiter(
                cell, mesh, 'u', u_min, u_max)
            cell.limiter_v = compute_barth_jespersen_limiter(
                cell, mesh, 'v', v_min, v_max)
            cell.limiter_p = compute_barth_jespersen_limiter(
                cell, mesh, 'p', p_min, p_max)

        elif limiter_type == 'venkatakrishnan':
            cell.limiter_u = compute_venkatakrishnan_limiter(
                cell, mesh, 'u', u_min, u_max)
            cell.limiter_v = compute_venkatakrishnan_limiter(
                cell, mesh, 'v', v_min, v_max)
            cell.limiter_p = compute_venkatakrishnan_limiter(
                cell, mesh, 'p', p_min, p_max)


def compute_barth_jespersen_limiter(cell, mesh, var_name, var_min, var_max):
    """
    Barth-Jespersen limiter

    For each face, compute the maximum allowable gradient multiplier
    that keeps the reconstructed value within [var_min, var_max]
    """
    var_cell = getattr(cell, var_name)
    grad_var = getattr(cell, f'grad_{var_name}')

    limiter = 1.0
    eps = 1e-10

    # Check all faces of this cell
    for face_id in cell.faces:
        face = mesh.faces[face_id]

        # Distance to face center
        dx = face.center - cell.center

        # Reconstructed change
        delta_var = np.dot(grad_var, dx)

        if abs(delta_var) < eps:
            continue

        # Compute limiter to stay within bounds
        if delta_var > 0:
            limiter_face = (var_max - var_cell) / (delta_var + eps)
        else:
            limiter_face = (var_min - var_cell) / (delta_var - eps)

        limiter = min(limiter, limiter_face)

    return max(0.0, min(1.0, limiter))


def compute_venkatakrishnan_limiter(cell, mesh, var_name, var_min, var_max, K=5.0):
    """
    Venkatakrishnan limiter (smoother than Barth-Jespersen)

    Parameters:
        K: smoothness parameter (typical range: 0.5 to 5.0)
    """
    var_cell = getattr(cell, var_name)
    grad_var = getattr(cell, f'grad_{var_name}')

    limiter = 1.0
    eps_sq = (K * cell.volume) ** 2

    for face_id in cell.faces:
        face = mesh.faces[face_id]
        dx = face.center - cell.center
        delta_var = np.dot(grad_var, dx)

        if abs(delta_var) < 1e-10:
            continue

        if delta_var > 0:
            delta_max = var_max - var_cell
            limiter_face = (delta_max**2 + 2*delta_var*delta_max + eps_sq) / \
                          (delta_max**2 + delta_var**2 + 2*delta_var*delta_max + eps_sq)
        else:
            delta_min = var_min - var_cell
            limiter_face = (delta_min**2 + 2*delta_var*delta_min + eps_sq) / \
                          (delta_min**2 + delta_var**2 + 2*delta_var*delta_min + eps_sq)

        limiter = min(limiter, limiter_face)

    return max(0.0, min(1.0, limiter))


if __name__ == '__main__':
    # Test reconstruction
    from .mesh_generators import MeshGenerator
    from .gradient import compute_gradients_least_squares

    print("Testing Face Value Reconstruction\n")

    # Create test mesh
    mesh = MeshGenerator.generate_structured_quad(10, 10, [0, 1, 0, 1])

    # Set test field: u = x^2, v = y^2, p = x + y
    for cell in mesh.cells:
        x, y = cell.center
        cell.u = x**2
        cell.v = y**2
        cell.p = x + y

    # Compute gradients
    compute_gradients_least_squares(mesh)

    # Test reconstruction without limiter
    print("Test 1: Reconstruction without limiter")
    reconstruct_face_values(mesh, limiter='none')

    # Check accuracy at interior faces
    errors = []
    for face in mesh.faces:
        if face.neighbor is not None:
            x, y = face.center
            u_exact = x**2
            v_exact = y**2
            p_exact = x + y

            error_u = abs(face.u_face - u_exact)
            error_v = abs(face.v_face - v_exact)
            error_p = abs(face.p_face - p_exact)

            errors.append(max(error_u, error_v, error_p))

    print(f"  Max reconstruction error: {max(errors):.6e}")
    print(f"  Mean reconstruction error: {np.mean(errors):.6e}")

    # Test with discontinuous field (to test limiter)
    print("\nTest 2: Reconstruction with limiter (discontinuous field)")

    # Create discontinuous field
    for cell in mesh.cells:
        x, y = cell.center
        if x < 0.5:
            cell.u = 0.0
        else:
            cell.u = 1.0
        cell.v = y
        cell.p = 0.0

    # Compute gradients
    compute_gradients_least_squares(mesh)

    # Reconstruct with Barth-Jespersen limiter
    reconstruct_face_values(mesh, limiter='barth_jespersen')

    # Check that face values are bounded
    u_min = min(cell.u for cell in mesh.cells)
    u_max = max(cell.u for cell in mesh.cells)

    face_u_min = min(face.u_face for face in mesh.faces if face.neighbor is not None)
    face_u_max = max(face.u_face for face in mesh.faces if face.neighbor is not None)

    print(f"  Cell u range: [{u_min:.3f}, {u_max:.3f}]")
    print(f"  Face u range: [{face_u_min:.3f}, {face_u_max:.3f}]")

    if face_u_min >= u_min - 1e-6 and face_u_max <= u_max + 1e-6:
        print("  ✓ Limiter successfully bounds face values")
    else:
        print("  ✗ Limiter failed to bound face values")

    print("\nReconstruction test completed!")
