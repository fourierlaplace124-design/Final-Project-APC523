"""
Flow Simulation Preprocessing Tool - Main Program
Supports manual drawing of geometric shapes and setting flow parameters
Uses finite difference method for mesh generation
"""

import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QSpinBox,
                             QDoubleSpinBox, QGroupBox, QFormLayout, QComboBox,
                             QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QPainter, QPen, QColor, QBrush
import json


class DrawingCanvas(QWidget):
    """Interactive drawing canvas"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(800, 600)
        self.setStyleSheet("background-color: white;")

        # Drawing state
        self.drawing_mode = "polygon"  # polygon, obstacle, inlet, outlet
        self.points = []
        self.shapes = []  # Store all shapes {type, points, params}
        self.current_shape = None
        self.grid_size = 50
        self.show_grid = True

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Draw grid
        if self.show_grid:
            self.draw_grid(painter)

        # Draw completed shapes
        for shape in self.shapes:
            self.draw_shape(painter, shape)

        # Draw current points being drawn
        if self.points:
            pen = QPen(QColor(0, 0, 255), 2, Qt.DashLine)
            painter.setPen(pen)
            for i in range(len(self.points) - 1):
                painter.drawLine(self.points[i], self.points[i+1])

            # Draw points
            painter.setBrush(QBrush(QColor(255, 0, 0)))
            for point in self.points:
                painter.drawEllipse(point, 4, 4)

    def draw_grid(self, painter):
        """Draw background grid"""
        pen = QPen(QColor(220, 220, 220), 1)
        painter.setPen(pen)

        width = self.width()
        height = self.height()

        # Vertical lines
        for x in range(0, width, self.grid_size):
            painter.drawLine(x, 0, x, height)

        # Horizontal lines
        for y in range(0, height, self.grid_size):
            painter.drawLine(0, y, width, y)

    def draw_shape(self, painter, shape):
        """Draw shape"""
        shape_type = shape['type']
        points = shape['points']

        # Set color based on type
        color_map = {
            'domain': QColor(100, 100, 255, 100),
            'obstacle': QColor(150, 150, 150, 200),
            'inlet': QColor(0, 255, 0, 150),
            'outlet': QColor(255, 0, 0, 150)
        }

        color = color_map.get(shape_type, QColor(100, 100, 100, 100))

        # Fill polygon
        painter.setBrush(QBrush(color))
        painter.setPen(QPen(color.darker(), 2))

        if len(points) > 2:
            from PyQt5.QtGui import QPolygon
            polygon = QPolygon(points)
            painter.drawPolygon(polygon)

        # Draw vertices
        painter.setBrush(QBrush(QColor(255, 0, 0)))
        for point in points:
            painter.drawEllipse(point, 3, 3)

    def mousePressEvent(self, event):
        """Mouse click event"""
        if event.button() == Qt.LeftButton:
            # Add point
            point = event.pos()
            self.points.append(point)
            self.update()

        elif event.button() == Qt.RightButton:
            # Complete current shape
            if len(self.points) >= 3:
                shape = {
                    'type': self.drawing_mode,
                    'points': self.points.copy(),
                    'params': {}
                }
                self.shapes.append(shape)
                self.points = []
                self.update()
                print(f"Shape added: {self.drawing_mode}, {len(shape['points'])} vertices")

    def clear_canvas(self):
        """Clear canvas"""
        self.points = []
        self.shapes = []
        self.update()

    def undo_last_point(self):
        """Undo last point"""
        if self.points:
            self.points.pop()
            self.update()

    def set_drawing_mode(self, mode):
        """Set drawing mode"""
        self.drawing_mode = mode
        print(f"Drawing mode: {mode}")

    def get_shapes_data(self):
        """Get all shapes data"""
        return self.shapes


class FlowSimulatorGUI(QMainWindow):
    """Main window"""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Flow Simulation Preprocessing Tool - Finite Difference Method")
        self.setGeometry(100, 100, 1200, 800)

        # Main layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)

        # Left: Drawing area
        self.canvas = DrawingCanvas()
        layout.addWidget(self.canvas, stretch=3)

        # Right: Control panel
        control_panel = self.create_control_panel()
        layout.addWidget(control_panel, stretch=1)

    def create_control_panel(self):
        """Create control panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Drawing tools
        draw_group = QGroupBox("Drawing Tools")
        draw_layout = QVBoxLayout()

        btn_domain = QPushButton("Draw Domain")
        btn_domain.clicked.connect(lambda: self.canvas.set_drawing_mode('domain'))
        draw_layout.addWidget(btn_domain)

        btn_obstacle = QPushButton("Draw Obstacle")
        btn_obstacle.clicked.connect(lambda: self.canvas.set_drawing_mode('obstacle'))
        draw_layout.addWidget(btn_obstacle)

        btn_inlet = QPushButton("Draw Inlet")
        btn_inlet.clicked.connect(lambda: self.canvas.set_drawing_mode('inlet'))
        draw_layout.addWidget(btn_inlet)

        btn_outlet = QPushButton("Draw Outlet")
        btn_outlet.clicked.connect(lambda: self.canvas.set_drawing_mode('outlet'))
        draw_layout.addWidget(btn_outlet)

        btn_undo = QPushButton("Undo Last Point")
        btn_undo.clicked.connect(self.canvas.undo_last_point)
        draw_layout.addWidget(btn_undo)

        btn_clear = QPushButton("Clear Canvas")
        btn_clear.clicked.connect(self.canvas.clear_canvas)
        draw_layout.addWidget(btn_clear)

        draw_group.setLayout(draw_layout)
        layout.addWidget(draw_group)

        # Grid parameters
        grid_group = QGroupBox("Grid Parameters (Finite Difference)")
        grid_layout = QFormLayout()

        self.nx_spin = QSpinBox()
        self.nx_spin.setRange(10, 500)
        self.nx_spin.setValue(100)
        grid_layout.addRow("Grid points in X:", self.nx_spin)

        self.ny_spin = QSpinBox()
        self.ny_spin.setRange(10, 500)
        self.ny_spin.setValue(100)
        grid_layout.addRow("Grid points in Y:", self.ny_spin)

        grid_group.setLayout(grid_layout)
        layout.addWidget(grid_group)

        # Flow parameters
        flow_group = QGroupBox("Flow Parameters")
        flow_layout = QFormLayout()

        self.reynolds_spin = QDoubleSpinBox()
        self.reynolds_spin.setRange(1, 10000)
        self.reynolds_spin.setValue(100)
        flow_layout.addRow("Reynolds Number Re:", self.reynolds_spin)

        self.inlet_velocity_spin = QDoubleSpinBox()
        self.inlet_velocity_spin.setRange(0.1, 100)
        self.inlet_velocity_spin.setValue(1.0)
        flow_layout.addRow("Inlet Velocity U:", self.inlet_velocity_spin)

        self.viscosity_spin = QDoubleSpinBox()
        self.viscosity_spin.setRange(0.001, 1.0)
        self.viscosity_spin.setValue(0.01)
        self.viscosity_spin.setDecimals(4)
        flow_layout.addRow("Kinematic Viscosity ν:", self.viscosity_spin)

        self.dt_spin = QDoubleSpinBox()
        self.dt_spin.setRange(0.0001, 1.0)
        self.dt_spin.setValue(0.001)
        self.dt_spin.setDecimals(4)
        flow_layout.addRow("Time Step Δt:", self.dt_spin)

        flow_group.setLayout(flow_layout)
        layout.addWidget(flow_group)

        # Solver settings
        solver_group = QGroupBox("Solver Settings")
        solver_layout = QFormLayout()

        self.scheme_combo = QComboBox()
        self.scheme_combo.addItems(["Central Difference", "Upwind Scheme", "QUICK Scheme"])
        solver_layout.addRow("Spatial Scheme:", self.scheme_combo)

        self.time_scheme_combo = QComboBox()
        self.time_scheme_combo.addItems(["Explicit Euler", "Implicit Euler", "Crank-Nicolson"])
        solver_layout.addRow("Temporal Scheme:", self.time_scheme_combo)

        solver_group.setLayout(solver_layout)
        layout.addWidget(solver_group)

        # Export buttons
        btn_export = QPushButton("Export Configuration")
        btn_export.clicked.connect(self.export_config)
        layout.addWidget(btn_export)

        btn_generate_mesh = QPushButton("Generate Mesh")
        btn_generate_mesh.clicked.connect(self.generate_mesh)
        layout.addWidget(btn_generate_mesh)

        layout.addStretch()

        # Info label
        info_label = QLabel("Left click to add vertices\nRight click to complete shape")
        info_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(info_label)

        return panel

    def export_config(self):
        """Export configuration file"""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Configuration", "", "JSON Files (*.json)"
        )

        if filename:
            config = {
                'shapes': [],
                'grid': {
                    'nx': self.nx_spin.value(),
                    'ny': self.ny_spin.value()
                },
                'flow_params': {
                    'reynolds': self.reynolds_spin.value(),
                    'inlet_velocity': self.inlet_velocity_spin.value(),
                    'viscosity': self.viscosity_spin.value(),
                    'dt': self.dt_spin.value()
                },
                'solver': {
                    'spatial_scheme': self.scheme_combo.currentText(),
                    'temporal_scheme': self.time_scheme_combo.currentText()
                }
            }

            # Convert shape data
            for shape in self.canvas.get_shapes_data():
                shape_data = {
                    'type': shape['type'],
                    'points': [[p.x(), p.y()] for p in shape['points']]
                }
                config['shapes'].append(shape_data)

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)

            QMessageBox.information(self, "Success", f"Configuration saved to:\n{filename}")

    def generate_mesh(self):
        """Generate finite difference mesh"""
        shapes = self.canvas.get_shapes_data()
        if not shapes:
            QMessageBox.warning(self, "Warning", "Please draw geometric shapes first!")
            return

        nx = self.nx_spin.value()
        ny = self.ny_spin.value()

        # Call mesh generation module here
        QMessageBox.information(
            self, "Mesh Generation",
            f"Mesh Parameters:\n"
            f"X direction: {nx} grid points\n"
            f"Y direction: {ny} grid points\n"
            f"Total grid points: {nx * ny}\n\n"
            f"Mesh generation feature to be implemented..."
        )


def main():
    app = QApplication(sys.argv)
    window = FlowSimulatorGUI()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
