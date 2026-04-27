"""
Unstructured Mesh Data Structure for Finite Volume Method
Supports triangular and quadrilateral cells
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Tuple, Optional


@dataclass
class Vertex:
    """Mesh vertex"""
    id: int
    coords: np.ndarray  # [x, y]

    def __repr__(self):
        return f"Vertex({self.id}, [{self.coords[0]:.3f}, {self.coords[1]:.3f}])"


@dataclass
class Face:
    """Control volume interface (edge in 2D)"""
    id: int
    vertices: List[int]      # Vertex indices [v1, v2]
    center: np.ndarray       # Face center coordinates
    area: float              # Face length (in 2D)
    normal: np.ndarray       # Unit outward normal vector [nx, ny]

    owner: int               # Left cell index
    neighbor: Optional[int]  # Right cell index (None for boundary)

    boundary_type: str       # 'interior', 'inlet', 'outlet', 'wall'

    # Flow variables at face
    u_face: float = 0.0
    v_face: float = 0.0
    flux_u: float = 0.0      # u-direction flux
    flux_v: float = 0.0      # v-direction flux


@dataclass
class Cell:
    """Control volume (can be triangle, quad, or arbitrary polygon)"""
    id: int
    vertices: List[int]      # Vertex indices (counter-clockwise)
    faces: List[int] = field(default_factory=list)         # Face indices
    neighbors: List[int] = field(default_factory=list)     # Neighbor cell indices

    center: np.ndarray = None       # Cell centroid
    volume: float = 0.0             # Cell area (in 2D)

    cell_type: str = 'fluid'        # 'fluid' or 'solid'

    # Flow variables at cell center
    u: float = 0.0           # X-direction velocity
    v: float = 0.0           # Y-direction velocity
    p: float = 0.0           # Pressure

    # Gradients (for reconstruction)
    grad_u: np.ndarray = field(default_factory=lambda: np.zeros(2))  # [du/dx, du/dy]
    grad_v: np.ndarray = field(default_factory=lambda: np.zeros(2))  # [dv/dx, dv/dy]
    grad_p: np.ndarray = field(default_factory=lambda: np.zeros(2))  # [dp/dx, dp/dy]


class UnstructuredMesh:
    """Unstructured mesh class for FVM"""

    def __init__(self):
        self.vertices: List[Vertex] = []
        self.faces: List[Face] = []
        self.cells: List[Cell] = []

        self.n_vertices = 0
        self.n_faces = 0
        self.n_cells = 0

        # Boundary information
        self.boundary_faces = {
            'inlet': [],
            'outlet': [],
            'wall': [],
            'obstacle': []
        }

    def add_vertex(self, coords: np.ndarray) -> int:
        """Add a vertex to the mesh"""
        vertex = Vertex(id=self.n_vertices, coords=coords.copy())
        self.vertices.append(vertex)
        self.n_vertices += 1
        return vertex.id

    def add_cell(self, vertex_ids: List[int]) -> int:
        """Add a cell to the mesh"""
        cell = Cell(
            id=self.n_cells,
            vertices=vertex_ids,
            center=self._compute_centroid(vertex_ids),
            volume=self._compute_area(vertex_ids),
            cell_type='fluid'
        )
        self.cells.append(cell)
        self.n_cells += 1
        return cell.id

    def _compute_centroid(self, vertex_ids: List[int]) -> np.ndarray:
        """Compute polygon centroid"""
        coords = np.array([self.vertices[vid].coords for vid in vertex_ids])
        return np.mean(coords, axis=0)

    def _compute_area(self, vertex_ids: List[int]) -> float:
        """Compute polygon area using Shoelace formula"""
        coords = np.array([self.vertices[vid].coords for vid in vertex_ids])
        n = len(coords)
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += coords[i][0] * coords[j][1]
            area -= coords[j][0] * coords[i][1]
        return abs(area) / 2.0

    def build_faces(self):
        """Build faces from cell information"""
        edge_to_cells = {}  # {(v1, v2): [cell_ids]}

        # Collect all edges from cells
        for cell in self.cells:
            n_verts = len(cell.vertices)
            for i in range(n_verts):
                v1 = cell.vertices[i]
                v2 = cell.vertices[(i + 1) % n_verts]

                # Canonical edge representation (smaller index first)
                edge = tuple(sorted([v1, v2]))

                if edge not in edge_to_cells:
                    edge_to_cells[edge] = []
                edge_to_cells[edge].append(cell.id)

        # Create face objects
        for edge, cell_ids in edge_to_cells.items():
            v1, v2 = edge

            # Compute face geometry
            p1 = self.vertices[v1].coords
            p2 = self.vertices[v2].coords
            center = 0.5 * (p1 + p2)

            # Face length
            area = np.linalg.norm(p2 - p1)

            # Normal vector (perpendicular to edge)
            tangent = (p2 - p1) / area
            normal = np.array([tangent[1], -tangent[0]])  # Rotate 90 degrees CCW

            # Determine owner and neighbor
            owner = cell_ids[0]
            neighbor = cell_ids[1] if len(cell_ids) > 1 else None

            # Adjust normal direction (point from owner to neighbor)
            if neighbor is not None:
                vec_to_neighbor = self.cells[neighbor].center - self.cells[owner].center
                if np.dot(normal, vec_to_neighbor) < 0:
                    normal = -normal

            # Boundary type
            boundary_type = 'interior' if neighbor is not None else 'wall'

            face = Face(
                id=self.n_faces,
                vertices=[v1, v2],
                center=center,
                area=area,
                normal=normal,
                owner=owner,
                neighbor=neighbor,
                boundary_type=boundary_type
            )

            self.faces.append(face)

            # Update cell face lists
            self.cells[owner].faces.append(face.id)
            if neighbor is not None:
                self.cells[neighbor].faces.append(face.id)
                self.cells[owner].neighbors.append(neighbor)
                self.cells[neighbor].neighbors.append(owner)

            self.n_faces += 1

        print(f"Built {self.n_faces} faces from {self.n_cells} cells")

    def mark_boundary(self, vertex_ids: List[int], boundary_type: str):
        """Mark boundary faces by vertex IDs"""
        vertex_set = set(vertex_ids)

        for face in self.faces:
            if set(face.vertices).issubset(vertex_set):
                face.boundary_type = boundary_type
                if boundary_type not in self.boundary_faces:
                    self.boundary_faces[boundary_type] = []
                self.boundary_faces[boundary_type].append(face.id)

        print(f"Marked {len(self.boundary_faces.get(boundary_type, []))} faces as '{boundary_type}'")

    def visualize(self, show_cells=True, show_faces=True, show_vertices=False,
                  show_normals=False, figsize=(12, 10)):
        """Visualize the mesh"""
        import matplotlib.pyplot as plt
        from matplotlib.patches import Polygon as MplPolygon

        fig, ax = plt.subplots(figsize=figsize)

        # Draw cells
        if show_cells:
            for cell in self.cells:
                coords = np.array([self.vertices[vid].coords
                                  for vid in cell.vertices])

                color = 'lightblue' if cell.cell_type == 'fluid' else 'gray'
                polygon = MplPolygon(coords, facecolor=color,
                                    edgecolor='black', alpha=0.5, linewidth=1)
                ax.add_patch(polygon)

                # Mark cell center
                ax.plot(cell.center[0], cell.center[1], 'ro', markersize=3)

        # Draw faces
        if show_faces:
            for face in self.faces:
                p1 = self.vertices[face.vertices[0]].coords
                p2 = self.vertices[face.vertices[1]].coords

                # Different colors for boundary types
                if face.boundary_type == 'inlet':
                    color = 'green'
                    linewidth = 3
                elif face.boundary_type == 'outlet':
                    color = 'red'
                    linewidth = 3
                elif face.boundary_type == 'wall':
                    color = 'black'
                    linewidth = 2
                else:
                    color = 'gray'
                    linewidth = 0.5

                ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                       color=color, linewidth=linewidth)

                # Draw normal vectors
                if show_normals and face.boundary_type != 'interior':
                    scale = 0.1
                    ax.arrow(face.center[0], face.center[1],
                            face.normal[0]*scale, face.normal[1]*scale,
                            head_width=0.05, color='blue', alpha=0.6)

        # Draw vertices
        if show_vertices:
            for vertex in self.vertices:
                ax.plot(vertex.coords[0], vertex.coords[1],
                       'ko', markersize=2)

        ax.set_aspect('equal')
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title(f'Unstructured Mesh ({self.n_cells} cells, {self.n_faces} faces)')
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

        return fig, ax

    def get_statistics(self):
        """Get mesh statistics"""
        stats = {
            'n_vertices': self.n_vertices,
            'n_cells': self.n_cells,
            'n_faces': self.n_faces,
            'n_interior_faces': sum(1 for f in self.faces if f.neighbor is not None),
            'n_boundary_faces': sum(1 for f in self.faces if f.neighbor is None),
            'boundary_types': {k: len(v) for k, v in self.boundary_faces.items() if v}
        }
        return stats

    def print_info(self):
        """Print mesh information"""
        stats = self.get_statistics()
        print("\n" + "="*60)
        print("Unstructured Mesh Information")
        print("="*60)
        print(f"Vertices:        {stats['n_vertices']}")
        print(f"Cells:           {stats['n_cells']}")
        print(f"Faces:           {stats['n_faces']}")
        print(f"  - Interior:    {stats['n_interior_faces']}")
        print(f"  - Boundary:    {stats['n_boundary_faces']}")
        print("\nBoundary Types:")
        for btype, count in stats['boundary_types'].items():
            print(f"  - {btype:12s}: {count}")
        print("="*60 + "\n")
