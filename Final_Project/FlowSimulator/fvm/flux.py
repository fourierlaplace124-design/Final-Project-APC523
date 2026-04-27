"""
Flux Calculation for Finite Volume Method
Computes convective and diffusive fluxes at cell faces
"""

import numpy as np


def compute_fluxes(mesh, viscosity, scheme='upwind'):
    """
    Compute convective and diffusive fluxes at all faces

    Convective flux: F_conv = rho * u_face * phi_face * A
    Diffusive flux: F_diff = mu * grad_phi · n * A

    Parameters:
        mesh: UnstructuredMesh object
        viscosity: kinematic viscosity (nu)
        scheme: 'upwind', 'central', or 'hybrid'
    """
    for face in mesh.faces:
        owner = mesh.cells[face.owner]

        if face.neighbor is not None:
            neighbor = mesh.cells[face.neighbor]

            # Compute convective flux
            if scheme == 'upwind':
                flux_u_conv, flux_v_conv = compute_upwind_flux(
                    face, owner, neighbor)
            elif scheme == 'central':
                flux_u_conv, flux_v_conv = compute_central_flux(
                    face, owner, neighbor)
            elif scheme == 'hybrid':
                flux_u_conv, flux_v_conv = compute_hybrid_flux(
                    face, owner, neighbor, viscosity)
            else:
                raise ValueError(f"Unknown scheme: {scheme}")

            # Compute diffusive flux
            flux_u_diff, flux_v_diff = compute_diffusive_flux(
                face, owner, neighbor, viscosity)

            # Total flux
            face.flux_u = flux_u_conv + flux_u_diff
            face.flux_v = flux_v_conv + flux_v_diff

        else:
            # Boundary face
            flux_u_conv, flux_v_conv = compute_boundary_convective_flux(face, owner)
            flux_u_diff, flux_v_diff = compute_boundary_diffusive_flux(
                face, owner, viscosity)

            face.flux_u = flux_u_conv + flux_u_diff
            face.flux_v = flux_v_conv + flux_v_diff


def compute_upwind_flux(face, owner, neighbor):
    """
    Upwind scheme for convective flux (first-order, stable)

    Choose upwind value based on face velocity direction
    """
    # Face velocity (normal component)
    u_n = face.u_face * face.normal[0] + face.v_face * face.normal[1]

    # Upwind selection
    if u_n > 0:
        # Flow from owner to neighbor
        u_upwind = owner.u
        v_upwind = owner.v
    else:
        # Flow from neighbor to owner
        u_upwind = neighbor.u
        v_upwind = neighbor.v

    # Convective flux
    flux_u = u_n * u_upwind * face.area
    flux_v = u_n * v_upwind * face.area

    return flux_u, flux_v


def compute_central_flux(face, owner, neighbor):
    """
    Central difference scheme (second-order, may oscillate)

    Use face-reconstructed values
    """
    # Face velocity (normal component)
    u_n = face.u_face * face.normal[0] + face.v_face * face.normal[1]

    # Central values (already computed in reconstruction)
    flux_u = u_n * face.u_face * face.area
    flux_v = u_n * face.v_face * face.area

    return flux_u, flux_v


def compute_hybrid_flux(face, owner, neighbor, viscosity):
    """
    Hybrid scheme: switch between upwind and central based on Peclet number

    Pe = |u| * h / nu
    If Pe > 2: use upwind (convection-dominated)
    If Pe < 2: use central (diffusion-dominated)
    """
    # Face velocity magnitude
    u_mag = np.sqrt(face.u_face**2 + face.v_face**2)

    # Characteristic length (distance between cells)
    h = np.linalg.norm(neighbor.center - owner.center)

    # Peclet number
    Pe = u_mag * h / (viscosity + 1e-10)

    if Pe > 2.0:
        return compute_upwind_flux(face, owner, neighbor)
    else:
        return compute_central_flux(face, owner, neighbor)


def compute_diffusive_flux(face, owner, neighbor, viscosity):
    """
    Diffusive flux using face-centered gradient

    F_diff = mu * grad_phi · n * A

    For orthogonal meshes: grad_phi · n ≈ (phi_neighbor - phi_owner) / d
    """
    # Distance between cell centers
    d = np.linalg.norm(neighbor.center - owner.center)

    # Normal gradient (orthogonal contribution)
    grad_u_n = (neighbor.u - owner.u) / d
    grad_v_n = (neighbor.v - owner.v) / d

    # Diffusive contribution to the outward flux is -nu grad(phi).  The
    # residual accumulator subtracts outward fluxes from the owner cell, so
    # this sign gives +nu Laplacian(phi) in the momentum equation.
    flux_u = -viscosity * grad_u_n * face.area
    flux_v = -viscosity * grad_v_n * face.area

    return flux_u, flux_v


def compute_boundary_convective_flux(face, owner):
    """
    Convective flux at boundary faces
    """
    # Face velocity (normal component)
    u_n = face.u_face * face.normal[0] + face.v_face * face.normal[1]

    if face.boundary_type == 'inlet':
        # Use boundary values
        flux_u = u_n * face.u_face * face.area
        flux_v = u_n * face.v_face * face.area

    elif face.boundary_type == 'outlet':
        # Use cell values (outflow)
        flux_u = u_n * owner.u * face.area
        flux_v = u_n * owner.v * face.area

    elif face.boundary_type in ['wall', 'obstacle']:
        # No-slip: zero flux
        flux_u = 0.0
        flux_v = 0.0

    else:
        # Default: use face values
        flux_u = u_n * face.u_face * face.area
        flux_v = u_n * face.v_face * face.area

    return flux_u, flux_v


def compute_boundary_diffusive_flux(face, owner, viscosity):
    """
    Diffusive flux at boundary faces
    """
    if face.boundary_type in ['wall', 'obstacle']:
        # Wall: compute gradient from no-slip condition
        # Distance from cell center to face
        d = np.linalg.norm(face.center - owner.center)

        # Gradient (u_wall = 0)
        grad_u_n = (0.0 - owner.u) / d
        grad_v_n = (0.0 - owner.v) / d

        flux_u = -viscosity * grad_u_n * face.area
        flux_v = -viscosity * grad_v_n * face.area

    elif face.boundary_type == 'inlet':
        # Inlet: compute gradient from prescribed velocity
        d = np.linalg.norm(face.center - owner.center)
        grad_u_n = (face.u_face - owner.u) / d
        grad_v_n = (face.v_face - owner.v) / d

        flux_u = -viscosity * grad_u_n * face.area
        flux_v = -viscosity * grad_v_n * face.area

    else:
        # Outlet or other: zero gradient
        flux_u = 0.0
        flux_v = 0.0

    return flux_u, flux_v


def compute_pressure_flux(mesh):
    """
    Compute pressure flux for momentum equation

    F_pressure = -p * n * A
    """
    for face in mesh.faces:
        owner = mesh.cells[face.owner]

        if face.neighbor is not None:
            neighbor = mesh.cells[face.neighbor]
            # Use face pressure (already reconstructed)
            p_face = face.p_face
        else:
            # Boundary: use owner pressure or BC
            if face.boundary_type == 'outlet':
                p_face = 0.0  # Prescribed outlet pressure
            else:
                p_face = owner.p

        # Pressure flux (force per unit mass)
        face.flux_p = -p_face * face.area


def accumulate_fluxes_to_cells(mesh):
    """
    Accumulate face fluxes to cell residuals

    For each cell: R = -sum(fluxes over faces)
    """
    # Initialize residuals
    for cell in mesh.cells:
        cell.residual_u = 0.0
        cell.residual_v = 0.0

    # Accumulate fluxes
    for face in mesh.faces:
        owner = mesh.cells[face.owner]

        # Owner contribution (flux out of owner)
        owner.residual_u -= face.flux_u
        owner.residual_v -= face.flux_v

        if face.neighbor is not None:
            neighbor = mesh.cells[face.neighbor]
            # Neighbor contribution (flux into neighbor)
            neighbor.residual_u += face.flux_u
            neighbor.residual_v += face.flux_v

    # Divide by cell volume to get rate of change
    for cell in mesh.cells:
        if cell.cell_type == 'fluid':
            cell.residual_u /= cell.volume
            cell.residual_v /= cell.volume


if __name__ == '__main__':
    # Test flux calculation
    from .mesh_generators import MeshGenerator
    from .gradient import compute_gradients_least_squares
    from .reconstruction import reconstruct_face_values

    print("Testing Flux Calculation\n")

    # Create test mesh
    mesh = MeshGenerator.generate_structured_quad(20, 20, [0, 1, 0, 1])

    # Set uniform flow field
    for cell in mesh.cells:
        cell.u = 1.0
        cell.v = 0.0
        cell.p = 0.0

    # Compute gradients
    compute_gradients_least_squares(mesh)

    # Reconstruct face values
    reconstruct_face_values(mesh, limiter='none')

    # Compute fluxes
    viscosity = 0.01
    compute_fluxes(mesh, viscosity, scheme='upwind')

    # Check flux conservation
    print("Test 1: Flux Conservation (uniform flow)")
    total_flux_u = 0.0
    total_flux_v = 0.0

    for face in mesh.faces:
        if face.boundary_type == 'interior':
            continue
        # Sum boundary fluxes
        total_flux_u += face.flux_u
        total_flux_v += face.flux_v

    print(f"  Total boundary flux (u): {total_flux_u:.6e}")
    print(f"  Total boundary flux (v): {total_flux_v:.6e}")
    print(f"  (Should be near zero for periodic/closed domain)")

    # Test with varying field
    print("\nTest 2: Flux Calculation (varying field)")

    for cell in mesh.cells:
        x, y = cell.center
        cell.u = np.sin(2 * np.pi * x) * np.cos(2 * np.pi * y)
        cell.v = -np.cos(2 * np.pi * x) * np.sin(2 * np.pi * y)
        cell.p = 0.0

    compute_gradients_least_squares(mesh)
    reconstruct_face_values(mesh, limiter='none')
    compute_fluxes(mesh, viscosity, scheme='central')

    # Accumulate to cells
    accumulate_fluxes_to_cells(mesh)

    # Check residuals
    residuals_u = [abs(cell.residual_u) for cell in mesh.cells if cell.cell_type == 'fluid']
    residuals_v = [abs(cell.residual_v) for cell in mesh.cells if cell.cell_type == 'fluid']

    print(f"  Max residual (u): {max(residuals_u):.6e}")
    print(f"  Max residual (v): {max(residuals_v):.6e}")
    print(f"  Mean residual (u): {np.mean(residuals_u):.6e}")
    print(f"  Mean residual (v): {np.mean(residuals_v):.6e}")

    print("\nFlux calculation test completed!")
