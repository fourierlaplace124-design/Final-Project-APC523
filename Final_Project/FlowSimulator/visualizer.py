"""
Result Visualization Module
For displaying flow field, pressure field and other results
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Polygon
import matplotlib.colors as mcolors


class FlowVisualizer:
    """Flow field visualization tool"""

    def __init__(self, mesh):
        """
        Initialize visualization tool

        Parameters:
            mesh: FiniteDifferenceMesh object
        """
        self.mesh = mesh

    def plot_velocity_field(self, skip=5, figsize=(12, 8)):
        """
        Plot velocity field

        Parameters:
            skip: Arrow spacing (draw one arrow every skip points)
            figsize: Figure size
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Calculate velocity magnitude
        velocity_magnitude = np.sqrt(self.mesh.u**2 + self.mesh.v**2)

        # Draw velocity magnitude contours
        contour = ax.contourf(self.mesh.X, self.mesh.Y, velocity_magnitude,
                              levels=20, cmap='jet', alpha=0.7)
        plt.colorbar(contour, ax=ax, label='Velocity Magnitude |V|')

        # Draw velocity vectors
        ax.quiver(self.mesh.X[::skip, ::skip], self.mesh.Y[::skip, ::skip],
                 self.mesh.u[::skip, ::skip], self.mesh.v[::skip, ::skip],
                 color='white', alpha=0.8, scale=20)

        # Draw obstacles
        self.draw_obstacles(ax)

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title('Velocity Field Distribution')
        ax.set_aspect('equal')
        plt.tight_layout()

        return fig, ax

    def plot_pressure_field(self, figsize=(12, 8)):
        """Plot pressure field"""
        fig, ax = plt.subplots(figsize=figsize)

        # Draw pressure contours
        contour = ax.contourf(self.mesh.X, self.mesh.Y, self.mesh.p,
                              levels=20, cmap='RdBu_r')
        plt.colorbar(contour, ax=ax, label='Pressure p')

        # Draw obstacles
        self.draw_obstacles(ax)

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title('Pressure Field Distribution')
        ax.set_aspect('equal')
        plt.tight_layout()

        return fig, ax

    def plot_streamlines(self, density=1.0, figsize=(12, 8)):
        """
        Plot streamlines

        Parameters:
            density: Streamline density
            figsize: Figure size
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Calculate velocity magnitude
        velocity_magnitude = np.sqrt(self.mesh.u**2 + self.mesh.v**2)

        # Background: velocity magnitude
        contour = ax.contourf(self.mesh.X, self.mesh.Y, velocity_magnitude,
                              levels=20, cmap='viridis', alpha=0.6)
        plt.colorbar(contour, ax=ax, label='Velocity Magnitude |V|')

        # Plot streamlines
        ax.streamplot(self.mesh.X, self.mesh.Y, self.mesh.u, self.mesh.v,
                     color='white', density=density, linewidth=1.3,
                     arrowsize=1.5, arrowstyle='->')

        # Draw obstacles
        self.draw_obstacles(ax)

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title('Streamlines')
        ax.set_aspect('equal')
        plt.tight_layout()

        return fig, ax

    def plot_vorticity(self, figsize=(12, 8)):
        """Plot vorticity field"""
        # Calculate vorticity ω = ∂v/∂x - ∂u/∂y
        dx = self.mesh.dx
        dy = self.mesh.dy

        vorticity = np.zeros_like(self.mesh.u)
        for j in range(1, self.mesh.ny-1):
            for i in range(1, self.mesh.nx-1):
                if self.mesh.cell_type[j, i] == 0:
                    dv_dx = (self.mesh.v[j, i+1] - self.mesh.v[j, i-1]) / (2*dx)
                    du_dy = (self.mesh.u[j+1, i] - self.mesh.u[j-1, i]) / (2*dy)
                    vorticity[j, i] = dv_dx - du_dy

        fig, ax = plt.subplots(figsize=figsize)

        # Draw vorticity
        vmax = np.max(np.abs(vorticity))
        contour = ax.contourf(self.mesh.X, self.mesh.Y, vorticity,
                              levels=20, cmap='RdBu_r',
                              vmin=-vmax, vmax=vmax)
        plt.colorbar(contour, ax=ax, label='Vorticity ω')

        # Draw obstacles
        self.draw_obstacles(ax)

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title('Vorticity Field Distribution')
        ax.set_aspect('equal')
        plt.tight_layout()

        return fig, ax

    def draw_obstacles(self, ax):
        """Draw obstacles on plot"""
        obstacle_mask = (self.mesh.cell_type == 1)

        # Find obstacle contours
        for j in range(self.mesh.ny):
            for i in range(self.mesh.nx):
                if obstacle_mask[j, i]:
                    rect = plt.Rectangle(
                        (self.mesh.X[j, i] - self.mesh.dx/2,
                         self.mesh.Y[j, i] - self.mesh.dy/2),
                        self.mesh.dx, self.mesh.dy,
                        facecolor='gray', edgecolor='black', alpha=0.8
                    )
                    ax.add_patch(rect)

    def plot_all(self, save_path=None):
        """Plot all results"""
        fig = plt.figure(figsize=(16, 12))

        # Velocity field
        ax1 = plt.subplot(2, 2, 1)
        velocity_magnitude = np.sqrt(self.mesh.u**2 + self.mesh.v**2)
        contour1 = ax1.contourf(self.mesh.X, self.mesh.Y, velocity_magnitude,
                                levels=20, cmap='jet')
        plt.colorbar(contour1, ax=ax1, label='|V|')
        ax1.quiver(self.mesh.X[::5, ::5], self.mesh.Y[::5, ::5],
                  self.mesh.u[::5, ::5], self.mesh.v[::5, ::5],
                  color='white', alpha=0.6)
        self.draw_obstacles(ax1)
        ax1.set_title('Velocity Field')
        ax1.set_aspect('equal')

        # Pressure field
        ax2 = plt.subplot(2, 2, 2)
        contour2 = ax2.contourf(self.mesh.X, self.mesh.Y, self.mesh.p,
                                levels=20, cmap='RdBu_r')
        plt.colorbar(contour2, ax=ax2, label='p')
        self.draw_obstacles(ax2)
        ax2.set_title('Pressure Field')
        ax2.set_aspect('equal')

        # Streamlines
        ax3 = plt.subplot(2, 2, 3)
        ax3.streamplot(self.mesh.X, self.mesh.Y, self.mesh.u, self.mesh.v,
                      color=velocity_magnitude, cmap='viridis', density=1.0)
        self.draw_obstacles(ax3)
        ax3.set_title('Streamlines')
        ax3.set_aspect('equal')

        # Vorticity field
        ax4 = plt.subplot(2, 2, 4)
        dx = self.mesh.dx
        dy = self.mesh.dy
        vorticity = np.zeros_like(self.mesh.u)
        for j in range(1, self.mesh.ny-1):
            for i in range(1, self.mesh.nx-1):
                if self.mesh.cell_type[j, i] == 0:
                    dv_dx = (self.mesh.v[j, i+1] - self.mesh.v[j, i-1]) / (2*dx)
                    du_dy = (self.mesh.u[j+1, i] - self.mesh.u[j-1, i]) / (2*dy)
                    vorticity[j, i] = dv_dx - du_dy

        vmax = np.max(np.abs(vorticity))
        contour4 = ax4.contourf(self.mesh.X, self.mesh.Y, vorticity,
                                levels=20, cmap='RdBu_r',
                                vmin=-vmax, vmax=vmax)
        plt.colorbar(contour4, ax=ax4, label='ω')
        self.draw_obstacles(ax4)
        ax4.set_title('Vorticity Field')
        ax4.set_aspect('equal')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Results saved to: {save_path}")

        return fig

    def create_animation(self, solver, total_time, frame_interval=10,
                        save_path=None):
        """
        Create animation

        Parameters:
            solver: NavierStokesSolver object
            total_time: Total simulation time
            frame_interval: Frame interval (save one frame every N steps)
            save_path: Save path (None means do not save)
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        num_steps = int(total_time / solver.dt)
        frames = []

        def update(frame):
            ax.clear()

            # Advance several steps
            for _ in range(frame_interval):
                solver.step_forward()

            # Draw current state
            velocity_magnitude = np.sqrt(self.mesh.u**2 + self.mesh.v**2)
            contour = ax.contourf(self.mesh.X, self.mesh.Y, velocity_magnitude,
                                 levels=20, cmap='jet')

            ax.quiver(self.mesh.X[::5, ::5], self.mesh.Y[::5, ::5],
                     self.mesh.u[::5, ::5], self.mesh.v[::5, ::5],
                     color='white', alpha=0.6)

            self.draw_obstacles(ax)

            ax.set_title(f'Time: {solver.time:.3f}s')
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_aspect('equal')

            return contour,

        num_frames = num_steps // frame_interval
        anim = FuncAnimation(fig, update, frames=num_frames,
                           interval=50, blit=False)

        if save_path:
            anim.save(save_path, writer='pillow', fps=20)
            print(f"Animation saved to: {save_path}")

        return anim


if __name__ == '__main__':
    print("Visualization module test")
