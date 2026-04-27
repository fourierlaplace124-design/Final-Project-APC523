# 流体模拟前处理工具

基于Python和PyQt5的流体模拟前处理工具，支持手动绘制几何形状并设置流动参数，使用有限差分方法进行数值求解。

## 功能特性

- **交互式几何绘制**
  - 绘制计算域边界
  - 添加障碍物
  - 定义入口和出口边界
  - 实时可视化

- **有限差分网格生成**
  - 结构化笛卡尔网格
  - 自动标记边界类型
  - 可调节网格分辨率

- **流动参数设置**
  - 雷诺数控制
  - 入口速度设定
  - 运动粘度调节
  - 时间步长配置

- **数值求解器**
  - Navier-Stokes方程求解
  - 多种差分格式（中心差分、迎风格式）
  - 分步投影法（Chorin's method）
  - 压力泊松方程求解

- **结果可视化**
  - 速度场分布
  - 压力场分布
  - 流线图
  - 涡量场
  - 动画生成

## 安装

### 1. 克隆或下载项目

```bash
cd FlowSimulator
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

或手动安装：

```bash
pip install PyQt5 numpy scipy matplotlib
```

## 使用方法

### 启动GUI界面

```bash
python main.py
```

### 操作步骤

1. **绘制几何形状**
   - 点击"绘制计算域"按钮
   - 在画布上左键点击添加顶点
   - 右键完成当前形状
   - 继续添加障碍物、入口、出口

2. **设置参数**
   - 在右侧面板设置网格数量
   - 配置流动参数（雷诺数、速度等）
   - 选择差分格式和时间格式

3. **导出配置**
   - 点击"导出配置"保存为JSON文件
   - 配置文件包含所有几何和参数信息

4. **生成网格**
   - 点击"生成网格"创建有限差分网格
   - 网格会自动标记边界类型

## 文件结构

```
FlowSimulator/
├── main.py              # 主程序（GUI界面）
├── mesh_generator.py    # 网格生成模块
├── solver.py           # 有限差分求解器
├── visualizer.py       # 结果可视化模块
├── requirements.txt    # 依赖包列表
└── README.md          # 说明文档
```

## 模块说明

### main.py - GUI主程序

提供交互式绘图界面，包含：
- `DrawingCanvas`: 绘图画布类
- `FlowSimulatorGUI`: 主窗口类

### mesh_generator.py - 网格生成

- `FiniteDifferenceMesh`: 有限差分网格类
  - 生成结构化笛卡尔网格
  - 标记障碍物、入口、出口
  - 设置边界条件
  - 网格可视化

### solver.py - 数值求解器

- `NavierStokesSolver`: NS方程求解器
  - 对流项计算（中心差分/迎风格式）
  - 扩散项计算
  - 压力泊松方程求解
  - 分步投影法时间推进

### visualizer.py - 可视化

- `FlowVisualizer`: 流场可视化工具
  - 速度场绘制
  - 压力场绘制
  - 流线图
  - 涡量场
  - 动画生成

## 使用示例

### 示例1: 圆柱绕流

```python
import numpy as np
from mesh_generator import FiniteDifferenceMesh
from solver import NavierStokesSolver
from visualizer import FlowVisualizer

# 创建网格
mesh = FiniteDifferenceMesh(100, 60, [0, 10, 0, 6])

# 添加圆形障碍物
theta = np.linspace(0, 2*np.pi, 50)
obstacle = np.column_stack([
    3 + 0.5 * np.cos(theta),
    3 + 0.5 * np.sin(theta)
])
mesh.mark_obstacle(obstacle)

# 设置边界条件
mesh.set_boundary_conditions(inlet_velocity=1.0)

# 创建求解器
flow_params = {
    'reynolds': 100,
    'viscosity': 0.01,
    'dt': 0.001
}
solver_params = {
    'spatial_scheme': '中心差分',
    'temporal_scheme': '显式欧拉'
}
solver = NavierStokesSolver(mesh, flow_params, solver_params)

# 运行模拟
solver.run_simulation(total_time=10.0, output_interval=100)

# 可视化结果
vis = FlowVisualizer(mesh)
vis.plot_all(save_path='result.png')
```

### 示例2: 从配置文件加载

```python
import json
from mesh_generator import generate_mesh_from_config

# 加载配置
with open('config.json', 'r') as f:
    config = json.load(f)

# 生成网格
mesh = generate_mesh_from_config(config)

# 可视化网格
fig, ax = mesh.visualize_mesh()
import matplotlib.pyplot as plt
plt.show()
```

## 技术细节

### 有限差分方法

- **空间离散**: 二阶中心差分或一阶迎风格式
- **时间推进**: 分步投影法（Fractional Step Method）
- **压力求解**: 泊松方程迭代求解（Jacobi迭代）

### 边界条件

- **入口**: Dirichlet边界（固定速度）
- **出口**: Neumann边界（零梯度）
- **壁面**: 无滑移边界条件
- **障碍物**: 无滑移边界条件

## 注意事项

1. **稳定性条件**: 确保满足CFL条件
   ```
   Δt ≤ min(Δx, Δy) / |V_max|
   ```

2. **网格分辨率**: 网格数量影响计算精度和速度
   - 粗网格: 快速但精度低
   - 细网格: 精度高但计算慢

3. **雷诺数**: 高雷诺数流动需要更细的网格和更小的时间步长

## 未来改进

- [ ] 添加更多差分格式（QUICK、MUSCL等）
- [ ] 实现隐式时间推进方法
- [ ] 支持非结构化网格
- [ ] 添加湍流模型
- [ ] 并行计算支持
- [ ] 实时模拟预览

## 参考文献

1. Chorin, A. J. (1968). Numerical solution of the Navier-Stokes equations.
2. Ferziger, J. H., & Perić, M. (2002). Computational Methods for Fluid Dynamics.
3. Versteeg, H. K., & Malalasekera, W. (2007). An Introduction to Computational Fluid Dynamics.

## 许可证

MIT License

## 作者

APC523 Scientific Computing Project
