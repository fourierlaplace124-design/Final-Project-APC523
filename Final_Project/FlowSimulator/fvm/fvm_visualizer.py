"""
Visualization for FVM Results on Unstructured Meshes
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PolyCollection
from matplotlib.tri import Triangulation
import matplotlib.cm as cm


class FVMVisualizer:
    """Visualizer for FVM simulation results"""

    def __init__(self, mesh):
        """
        Initialize visualizer

        Parameters:
            mesh: UnstructuredMesh object
        """
        self.mesh = mesh

    def plot_velocity_field(self, figsize=(12, 10), show_mesh=True,
                           quiver_scale=20, title="Velocity Field"):
        """
        Plot velocity field with vectors and magnitude contours

        Parameters:
            figsize: figure size
            show_mesh: whether to show mesh edges
            quiver_scale: scale for velocity vectors
            title: plot title
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Get cell centers and velocities
        centers = np.array([cell.center for cell in self.mesh.cells])
        u_vals = np.array([cell.u for cell in self.mesh.cells])
        v_vals = np.array([cell.v for cell in self.mesh.cells])
        u_mag = np.sqrt(u_vals**2 + v_vals**2)

        # Plot velocity magnitude as contours
        self._plot_cell_scalar(ax, u_mag, cmap='viridis', alpha=0.7)

        # Plot velocity vectors
        skip = max(1, len(self.mesh.cells) // 400)  # Subsample for clarity
        ax.quiver(centers[::skip, 0], centers[::skip, 1],
                 u_vals[::skip], v_vals[::skip],
                 scale=quiver_scale, alpha=0.8, width=0.003)

        # Show mesh edges
        if show_mesh:
            self._plot_mesh_edges(ax, alpha=0.3, linewidth=0.5)

        # Mark boundaries
        self._plot_boundaries(ax)

        ax.set_aspect('equal')
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title(title)
        plt.colorbar(ax.collections[0], ax=ax, label='Velocity Magnitude')
        plt.tight_layout()

        return fig, ax

    def plot_pressure_field(self, figsize=(12, 10), show_mesh=True,
                           title="Pressure Field"):
        """
        Plot pressure field as contours

        Parameters:
            figsize: figure size
            show_mesh: whether to show mesh edges
            title: plot title
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Get pressure values
        p_vals = np.array([cell.p for cell in self.mesh.cells])

        # Plot pressure contours
        self._plot_cell_scalar(ax, p_vals, cmap='RdBu_r', alpha=0.8)

        # Show mesh edges
        if show_mesh:
            self._plot_mesh_edges(ax, alpha=0.3, linewidth=0.5)

        # Mark boundaries
        self._plot_boundaries(ax)

        ax.set_aspect('equal')
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title(title)
        plt.colorbar(ax.collections[0], ax=ax, label='Pressure')
        plt.tight_layout()

        return fig, ax

    def plot_streamlines(self, figsize=(12, 10), density=2, title="Streamlines"):
        """
        Plot streamlines of velocity field

        Parameters:
            figsize: figure size
            density: streamline density
            title: plot title
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Get velocity magnitude for background
        u_vals = np.array([cell.u for cell in self.mesh.cells])
        v_vals = np.array([cell.v for cell in self.mesh.cells])
        u_mag = np.sqrt(u_vals**2 + v_vals**2)

        # Plot velocity magnitude
        self._plot_cell_scalar(ax, u_mag, cmap='viridis', alpha=0.5)

        # Create interpolation grid for streamlines
        centers = np.array([cell.center for cell in self.mesh.cells])
        x_min, x_max = centers[:, 0].min(), centers[:, 0].max()
        y_min, y_max = centers[:, 1].min(), centers[:, 1].max()

        # Create regular grid
        nx, ny = 100, 100
        x_grid = np.linspace(x_min, x_max, nx)
        y_grid = np.linspace(y_min, y_max, ny)
        X, Y = np.meshgrid(x_grid, y_grid)

        # Interpolate velocity to grid
        from scipy.interpolate import griddata
        U = griddata(centers, u_vals, (X, Y), method='linear', fill_value=0.0)
        V = griddata(centers, v_vals, (X, Y), method='linear', fill_value=0.0)

        # Plot streamlines
        ax.streamplot(X, Y, U, V, density=density, color='black',
                     linewidth=1, arrowsize=1.5)

        # Mark boundaries
        self._plot_boundaries(ax)

        ax.set_aspect('equal')
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title(title)
        plt.colorbar(ax.collections[0], ax=ax, label='Velocity Magnitude')
        plt.tight_layout()

        return fig, ax

    def plot_vorticity(self, figsize=(12, 10), show_mesh=True,
                      title="Vorticity Field"):
        """
        Plot vorticity field (curl of velocity)

        vorticity = dv/dx - du/dy

        Parameters:
            figsize: figure size
            show_mesh: whether to show mesh edges
            title: plot title
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Compute vorticity from gradients
        vorticity = np.array([cell.grad_v[0] - cell.grad_u[1]
                             for cell in self.mesh.cells])

        # Plot vorticity
        self._plot_cell_scalar(ax, vorticity, cmap='RdBu_r', alpha=0.8)

        # Show mesh edges
        if show_mesh:
            self._plot_mesh_edges(ax, alpha=0.3, linewidth=0.5)

        # Mark boundaries
        self._plot_boundaries(ax)

        ax.set_aspect('equal')
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title(title)
        plt.colorbar(ax.collections[0], ax=ax, label='Vorticity')
        plt.tight_layout()

        return fig, ax

    def plot_all(self, filename=None, figsize=(16, 12)):
        """
        Plot all fields in a single figure

        Parameters:
            filename: if provided, save to file
            figsize: figure size
        """
        fig = plt.figure(figsize=figsize)

        # Velocity field
        ax1 = plt.subplot(2, 2, 1)
        u_vals = np.array([cell.u for cell in self.mesh.cells])
        v_vals = np.array([cell.v for cell in self.mesh.cells])
        u_mag = np.sqrt(u_vals**2 + v_vals**2)
        self._plot_cell_scalar(ax1, u_mag, cmap='viridis', alpha=0.8)
        self._plot_boundaries(ax1)
        ax1.set_aspect('equal')
        ax1.set_title('Velocity Magnitude')
        plt.colorbar(ax1.collections[0], ax=ax1)

        # Pressure field
        ax2 = plt.subplot(2, 2, 2)
        p_vals = np.array([cell.p for cell in self.mesh.cells])
        self._plot_cell_scalar(ax2, p_vals, cmap='RdBu_r', alpha=0.8)
        self._plot_boundaries(ax2)
        ax2.set_aspect('equal')
        ax2.set_title('Pressure')
        plt.colorbar(ax2.collections[0], ax=ax2)

        # Streamlines
        ax3 = plt.subplot(2, 2, 3)
        centers = np.array([cell.center for cell in self.mesh.cells])
        x_min, x_max = centers[:, 0].min(), centers[:, 0].max()
        y_min, y_max = centers[:, 1].min(), centers[:, 1].max()
        nx, ny = 80, 80
        x_grid = np.linspace(x_min, x_max, nx)
        y_grid = np.linspace(y_min, y_max, ny)
        X, Y = np.meshgrid(x_grid, y_grid)
        from scipy.interpolate import griddata
        U = griddata(centers, u_vals, (X, Y), method='linear', fill_value=0.0)
        V = griddata(centers, v_vals, (X, Y), method='linear', fill_value=0.0)
        ax3.streamplot(X, Y, U, V, density=1.5, color='black', linewidth=0.8)
        self._plot_boundaries(ax3)
        ax3.set_aspect('equal')
        ax3.set_title('Streamlines')

        # Vorticity
        ax4 = plt.subplot(2, 2, 4)
        vorticity = np.array([cell.grad_v[0] - cell.grad_u[1]
                             for cell in self.mesh.cells])
        self._plot_cell_scalar(ax4, vorticity, cmap='RdBu_r', alpha=0.8)
        self._plot_boundaries(ax4)
        ax4.set_aspect('equal')
        ax4.set_title('Vorticity')
        plt.colorbar(ax4.collections[0], ax=ax4)

        plt.tight_layout()

        if filename:
            plt.savefig(filename, dpi=150, bbox_inches='tight')
            print(f"Saved visualization to {filename}")

        return fig

    def _plot_cell_scalar(self, ax, values, cmap='viridis', alpha=0.8):
        """Plot scalar field on cells using polygon collection"""
        polygons = []
        colors = []

        for cell in self.mesh.cells:
            coords = np.array([self.mesh.vertices[vid].coords
                              for vid in cell.vertices])
            polygons.append(coords)
            colors.append(values[cell.id])

        collection = PolyCollection(polygons, array=np.array(colors),
                                   cmap=cmap, alpha=alpha, edgecolors='none')
        ax.add_collection(collection)
        ax.autoscale()

    def _plot_mesh_edges(self, ax, alpha=0.3, linewidth=0.5):
        """Plot mesh edges"""
        for face in self.mesh.faces:
            if face.boundary_type == 'interior':
                p1 = self.mesh.vertices[face.vertices[0]].coords
                p2 = self.mesh.vertices[face.vertices[1]].coords
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                       'k-', alpha=alpha, linewidth=linewidth)

    def _plot_boundaries(self, ax):
        """Plot boundary edges with different colors"""
        boundary_colors = {
            'inlet': 'green',
            'outlet': 'red',
            'wall': 'black',
            'obstacle': 'gray'
        }

        for face in self.mesh.faces:
            if face.boundary_type in boundary_colors:
                p1 = self.mesh.vertices[face.vertices[0]].coords
                p2 = self.mesh.vertices[face.vertices[1]].coords
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                       color=boundary_colors[face.boundary_type],
                       linewidth=2, alpha=0.8)


if __name__ == '__main__':
    # Test visualizer
    from .mesh_generators import MeshGenerator
    from .gradient import compute_gradients_least_squares

    print("Testing FVM Visualizer\n")

    # Create test mesh
    mesh = MeshGenerator.generate_channel_with_obstacle(
        channel_length=10,
        channel_height=4,
        obstacle_center=[5, 2],
        obstacle_size=[1, 1],
        nx=40,
        ny=16
    )

    # Set test velocity field (potential flow around obstacle)
    for cell in mesh.cells:
        x, y = cell.center
        if cell.cell_type == 'fluid':
            # Simple test field
            cell.u = 1.0 - 0.5 * np.exp(-((x-5)**2 + (y-2)**2))
            cell.v = 0.2 * np.sin(2 * np.pi * x / 10)
            cell.p = 1.0 - 0.5 * x / 10
        else:
            cell.u = 0.0
            cell.v = 0.0
            cell.p = 0.0

    # Compute gradients for vorticity
    compute_gradients_least_squares(mesh)

    # Create visualizer
    vis = FVMVisualizer(mesh)

    # Test individual plots
    print("Creating velocity field plot...")
    fig1, ax1 = vis.plot_velocity_field(title="Test Velocity Field")
    plt.savefig('test_fvm_velocity.png', dpi=150)
    print("Saved: test_fvm_velocity.png")
    plt.close()

    print("Creating pressure field plot...")
    fig2, ax2 = vis.plot_pressure_field(title="Test Pressure Field")
    plt.savefig('test_fvm_pressure.png', dpi=150)
    print("Saved: test_fvm_pressure.png")
    plt.close()

    print("Creating streamlines plot...")
    fig3, ax3 = vis.plot_streamlines(title="Test Streamlines")
    plt.savefig('test_fvm_streamlines.png', dpi=150)
    print("Saved: test_fvm_streamlines.png")
    plt.close()

    print("Creating vorticity plot...")
    fig4, ax4 = vis.plot_vorticity(title="Test Vorticity")
    plt.savefig('test_fvm_vorticity.png', dpi=150)
    print("Saved: test_fvm_vorticity.png")
    plt.close()

    print("Creating combined plot...")
    fig5 = vis.plot_all(filename='test_fvm_all.png')
    plt.close()

    print("\nFVM visualizer test completed!")
