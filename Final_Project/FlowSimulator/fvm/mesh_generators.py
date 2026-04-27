"""
Mesh Generators for Unstructured Meshes
Supports structured quad, triangular, and custom geometries
"""

import numpy as np
from matplotlib.path import Path
from .unstructured_mesh import UnstructuredMesh


class MeshGenerator:
    """Mesh generator for various geometries"""

    @staticmethod
    def generate_structured_quad(nx, ny, domain_bounds):
        """
        Generate structured quadrilateral mesh

        Parameters:
            nx: Number of cells in X direction
            ny: Number of cells in Y direction
            domain_bounds: [xmin, xmax, ymin, ymax]

        Returns:
            UnstructuredMesh object
        """
        xmin, xmax, ymin, ymax = domain_bounds
        mesh = UnstructuredMesh()

        print(f"Generating structured quad mesh: {nx} x {ny}")

        # Generate vertices
        x = np.linspace(xmin, xmax, nx + 1)
        y = np.linspace(ymin, ymax, ny + 1)

        vertex_map = {}
        for j in range(ny + 1):
            for i in range(nx + 1):
                vid = mesh.add_vertex(np.array([x[i], y[j]]))
                vertex_map[(i, j)] = vid

        # Generate quadrilateral cells
        for j in range(ny):
            for i in range(nx):
                vertices = [
                    vertex_map[(i, j)],
                    vertex_map[(i+1, j)],
                    vertex_map[(i+1, j+1)],
                    vertex_map[(i, j+1)]
                ]
                mesh.add_cell(vertices)

        # Build faces
        mesh.build_faces()

        # Mark boundaries
        # Left boundary (inlet)
        left_verts = [vertex_map[(0, j)] for j in range(ny + 1)]
        mesh.mark_boundary(left_verts, 'inlet')

        # Right boundary (outlet)
        right_verts = [vertex_map[(nx, j)] for j in range(ny + 1)]
        mesh.mark_boundary(right_verts, 'outlet')

        # Top and bottom (walls)
        top_verts = [vertex_map[(i, ny)] for i in range(nx + 1)]
        bottom_verts = [vertex_map[(i, 0)] for i in range(nx + 1)]
        mesh.mark_boundary(top_verts, 'wall')
        mesh.mark_boundary(bottom_verts, 'wall')

        return mesh

    @staticmethod
    def generate_triangular(points, triangles):
        """
        Generate mesh from triangulation

        Parameters:
            points: Vertex coordinates array [[x1,y1], [x2,y2], ...]
            triangles: Triangle indices array [[v1,v2,v3], ...]

        Returns:
            UnstructuredMesh object
        """
        mesh = UnstructuredMesh()

        print(f"Generating triangular mesh: {len(triangles)} triangles")

        # Add vertices
        for point in points:
            mesh.add_vertex(np.array(point))

        # Add triangular cells
        for tri in triangles:
            mesh.add_cell(list(tri))

        # Build faces
        mesh.build_faces()

        return mesh

    @staticmethod
    def generate_channel_with_obstacle(channel_length, channel_height,
                                      obstacle_center, obstacle_size,
                                      nx, ny):
        """
        Generate channel flow with rectangular obstacle

        Parameters:
            channel_length: Channel length
            channel_height: Channel height
            obstacle_center: [x, y] obstacle center
            obstacle_size: [width, height] obstacle size
            nx: Number of cells in X
            ny: Number of cells in Y

        Returns:
            UnstructuredMesh object
        """
        mesh = UnstructuredMesh()

        print(f"Generating channel with obstacle: {nx} x {ny}")

        # Generate base structured mesh
        x = np.linspace(0, channel_length, nx + 1)
        y = np.linspace(0, channel_height, ny + 1)

        vertex_map = {}
        for j in range(ny + 1):
            for i in range(nx + 1):
                vid = mesh.add_vertex(np.array([x[i], y[j]]))
                vertex_map[(i, j)] = vid

        # Obstacle bounds
        obs_x_min = obstacle_center[0] - obstacle_size[0] / 2
        obs_x_max = obstacle_center[0] + obstacle_size[0] / 2
        obs_y_min = obstacle_center[1] - obstacle_size[1] / 2
        obs_y_max = obstacle_center[1] + obstacle_size[1] / 2

        # Generate cells (skip obstacle region)
        obstacle_verts = []
        for j in range(ny):
            for i in range(nx):
                # Check if cell is in obstacle region
                cell_x = (x[i] + x[i+1]) / 2
                cell_y = (y[j] + y[j+1]) / 2

                in_obstacle = (obs_x_min <= cell_x <= obs_x_max and
                              obs_y_min <= cell_y <= obs_y_max)

                vertices = [
                    vertex_map[(i, j)],
                    vertex_map[(i+1, j)],
                    vertex_map[(i+1, j+1)],
                    vertex_map[(i, j+1)]
                ]

                cell_id = mesh.add_cell(vertices)

                if in_obstacle:
                    mesh.cells[cell_id].cell_type = 'solid'
                    obstacle_verts.extend(vertices)

        # Build faces
        mesh.build_faces()

        # Mark boundaries
        left_verts = [vertex_map[(0, j)] for j in range(ny + 1)]
        right_verts = [vertex_map[(nx, j)] for j in range(ny + 1)]
        top_verts = [vertex_map[(i, ny)] for i in range(nx + 1)]
        bottom_verts = [vertex_map[(i, 0)] for i in range(nx + 1)]

        mesh.mark_boundary(left_verts, 'inlet')
        mesh.mark_boundary(right_verts, 'outlet')
        mesh.mark_boundary(top_verts, 'wall')
        mesh.mark_boundary(bottom_verts, 'wall')
        mesh.mark_boundary(list(set(obstacle_verts)), 'obstacle')

        return mesh

    @staticmethod
    def generate_channel_with_polygon_obstacle(channel_length, channel_height,
                                               obstacle_vertices, nx, ny):
        """
        Generate channel flow with a polygonal solid obstacle.

        The base mesh remains structured quadrilateral. Cells whose centers lie
        inside the polygon are marked solid, and fluid-solid faces are converted
        to no-slip obstacle boundary faces.

        Parameters:
            channel_length: Channel length
            channel_height: Channel height
            obstacle_vertices: Polygon vertices [[x1, y1], [x2, y2], ...]
            nx: Number of cells in X
            ny: Number of cells in Y

        Returns:
            UnstructuredMesh object
        """
        mesh = UnstructuredMesh()

        print(f"Generating channel with polygon obstacle: {nx} x {ny}")

        x = np.linspace(0, channel_length, nx + 1)
        y = np.linspace(0, channel_height, ny + 1)
        polygon = Path(np.asarray(obstacle_vertices))

        vertex_map = {}
        for j in range(ny + 1):
            for i in range(nx + 1):
                vid = mesh.add_vertex(np.array([x[i], y[j]]))
                vertex_map[(i, j)] = vid

        for j in range(ny):
            for i in range(nx):
                vertices = [
                    vertex_map[(i, j)],
                    vertex_map[(i + 1, j)],
                    vertex_map[(i + 1, j + 1)],
                    vertex_map[(i, j + 1)]
                ]

                cell_id = mesh.add_cell(vertices)
                cell_center = mesh.cells[cell_id].center
                if polygon.contains_point(cell_center):
                    mesh.cells[cell_id].cell_type = 'solid'

        mesh.build_faces()

        left_verts = [vertex_map[(0, j)] for j in range(ny + 1)]
        right_verts = [vertex_map[(nx, j)] for j in range(ny + 1)]
        top_verts = [vertex_map[(i, ny)] for i in range(nx + 1)]
        bottom_verts = [vertex_map[(i, 0)] for i in range(nx + 1)]

        mesh.mark_boundary(left_verts, 'inlet')
        mesh.mark_boundary(right_verts, 'outlet')
        mesh.mark_boundary(top_verts, 'wall')
        mesh.mark_boundary(bottom_verts, 'wall')

        MeshGenerator._convert_solid_interfaces_to_obstacle_boundaries(mesh)

        return mesh

    @staticmethod
    def _convert_solid_interfaces_to_obstacle_boundaries(mesh):
        """
        Convert fluid-solid interior faces to obstacle boundary faces.
        """
        obstacle_faces = []

        for face in mesh.faces:
            if face.neighbor is None:
                continue

            owner = mesh.cells[face.owner]
            neighbor = mesh.cells[face.neighbor]

            if owner.cell_type == neighbor.cell_type:
                continue

            fluid_cell = owner if owner.cell_type == 'fluid' else neighbor
            solid_cell = neighbor if owner.cell_type == 'fluid' else owner

            face.owner = fluid_cell.id
            face.neighbor = None
            face.boundary_type = 'obstacle'

            if face.id in solid_cell.faces:
                solid_cell.faces.remove(face.id)
            if solid_cell.id in fluid_cell.neighbors:
                fluid_cell.neighbors.remove(solid_cell.id)
            if fluid_cell.id in solid_cell.neighbors:
                solid_cell.neighbors.remove(fluid_cell.id)

            # Ensure the face normal points outward from the fluid cell.
            outward = face.center - fluid_cell.center
            if np.dot(face.normal, outward) < 0:
                face.normal = -face.normal

            obstacle_faces.append(face.id)

        mesh.boundary_faces['obstacle'] = obstacle_faces
        print(f"Marked {len(obstacle_faces)} faces as 'obstacle'")


if __name__ == '__main__':
    # Test mesh generators
    print("Testing Mesh Generators\n")

    # Test 1: Structured quad mesh
    print("Test 1: Structured Quad Mesh")
    mesh1 = MeshGenerator.generate_structured_quad(10, 8, [0, 10, 0, 8])
    mesh1.print_info()

    fig, ax = mesh1.visualize(show_normals=True)
    import matplotlib.pyplot as plt
    plt.savefig('test_structured_quad.png', dpi=150)
    print("Saved: test_structured_quad.png\n")
    plt.close()

    # Test 2: Channel with obstacle
    print("Test 2: Channel with Obstacle")
    mesh2 = MeshGenerator.generate_channel_with_obstacle(
        channel_length=10,
        channel_height=4,
        obstacle_center=[5, 2],
        obstacle_size=[1, 1],
        nx=40,
        ny=16
    )
    mesh2.print_info()

    fig, ax = mesh2.visualize()
    plt.savefig('test_channel_obstacle.png', dpi=150)
    print("Saved: test_channel_obstacle.png\n")
    plt.close()

    print("All tests completed!")
