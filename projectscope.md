# 基于 LLM 的定制化糕点模具图案生成系统技术规范文档
**Code-to-STL Pattern Generation for Pastry Molds**

---

## 文档信息

| 项目 | 内容 |
|------|------|
| 文档版本 | v2.0 |
| 创建日期 | 2025-11-25 |
| 更新日期 | 2025-11-25 |
| 文档类型 | 技术规范与实施指南 |
| 技术路线 | 固定框架模板 + LLM生成定制图案 (Template + Pattern) |
| 应用领域 | 定制化糕点模具（饼干、蛋糕、巧克力等） |

---

## 目录

1. [执行摘要](#1-执行摘要)
2. [项目背景与目标](#2-项目背景与目标)
3. [系统架构设计](#3-系统架构设计)
4. [技术规范](#4-技术规范)
5. [实施指南](#5-实施指南)
6. [质量保证与验证](#6-质量保证与验证)
7. [风险与限制](#7-风险与限制)
8. [附录](#8-附录)

---

## 1. 执行摘要

### 1.1 项目概述
本项目旨在构建一个基于大语言模型（LLM）的自动化系统，用户通过自然语言描述所需的**糕点模具图案**（如星星、爱心、卡通形象、文字等），系统自动生成定制化的糕点模具 STL 文件，可直接用于 3D 打印或 CNC 加工。

**核心特点**：
- 🍰 专注于糕点模具（饼干模、蛋糕印花、巧克力模等）
- 📐 固定框架尺寸，每个模具固定包含**4个图案位置**（2×2布局）
- 🎨 支持文字、图形、卡通形象等多种图案类型
- 🔄 可生成相同图案（4个五角星）或混合图案（星星+爱心+圆形+方形）
- ⚡ 快速迭代（分钟级生成）

### 1.2 核心目标
- **输入**：自然语言描述的图案需求（例如："生成一个五角星图案"、"卡皮巴拉形象"）
- **处理**：LLM 生成**单个图案**的 Python + OpenCASCADE 几何代码（约40×40mm）
- **复制**：将单个图案自动复制到**4个固定位置**（2×2网格布局）
- **组合**：将4个图案与固定框架模板通过布尔运算组合
- **输出**：可直接打印的 STL 文件（底座 + 面板），每个模具可制作**4个糕点**

### 1.3 技术路线
采用 **固定模板+单图案生成+4位置复制模式**：

```
┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  固定框架    │ + │  LLM生成     │ → │  复制到4个   │ → │  最终STL     │
│  模板代码    │   │  单个图案    │   │  固定位置    │   │  文件导出    │
│ (130×115mm)  │   │  (40×40mm)   │   │  (2×2布局)   │   │ (底座+面板)  │
└──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
```

**核心设计**：
- ✅ **框架固定不变**：底座 130×115×33mm，面板 135×120×2mm（已验证尺寸）
- ✅ **单图案生成**：LLM 生成单个图案（约40×40mm）
- ✅ **4位置复制**：自动复制到固定的4个位置（2×2网格，间距5-10mm）
- ✅ **布尔组合**：4个图案通过凸起(Union)与框架结合

**技术优势**：
- ✅ 降低复杂度（无需完整模具设计知识，仅需图案几何）
- ✅ 确保一致性（框架模板预先验证，尺寸100%准确）
- ✅ 快速迭代（仅重新生成图案，框架复用）
- ✅ 易于扩展（可轻松添加新的图案模板库）

### 1.4 可行性结论
**技术上完全可行且简化**。基于以下依据：
1. **样本验证**：乐高组和卡皮巴拉组证实框架尺寸 100% 一致
2. **技术成熟**：OpenCASCADE 支持图案生成和布尔组合
3. **难度降低**：图案生成远低于完整模具设计（无需收缩率、拔模角、冷却水路等）
4. **LLM 能力充足**：GPT-4/Claude 可生成简单几何图案（星星、爱心、文字等）

---

## 2. 项目背景与目标

### 2.1 问题陈述
传统糕点模具定制流程的痛点：
- 🎨 **设计门槛高**：需要 CAD 技能，普通烘焙师难以自主设计
- ⏱️ **周期长**：从需求描述到成品模具需要数天到数周
- 💰 **成本高**：定制模具需要专业设计师，小批量不经济
- 🔄 **迭代慢**：每次修改图案都需要重新设计整个模具

### 2.2 解决方案
通过 **固定框架 + LLM 图案生成** 实现快速定制：

```
用户描述图案 → LLM生成图案代码 → 与固定框架组合 → STL导出 → 3D打印
    (30秒)          (20秒)              (10秒)         (5秒)    (2小时)
```

**核心机制**：
1. **固定框架模板库**：预定义的底座和面板框架（无需重复生成）
2. **LLM 图案引擎**：将自然语言转换为图案几何代码
3. **自动组合**：图案与框架通过布尔运算自动结合
4. **即时导出**：分钟级生成可打印的 STL 文件

### 2.3 应用场景
- 🍪 **定制饼干模**：生日名字、婚礼标志、企业 LOGO
- 🎂 **蛋糕印花模**：节日图案、卡通形象、艺术字
- 🍫 **巧克力模具**：特殊造型、品牌标识
- 🏫 **烘焙教育**：学生快速设计作品模具
- 🎁 **个性化礼品**：定制图案的糕点礼盒

### 2.4 成功标准
1. **图案生成成功率** > 80%（首次生成，包含常见图案：星星、爱心、简单文字）
2. **几何完整性** 100%通过（流形性检查、无破洞）
3. **尺寸精度** ±0.5mm（框架尺寸与样本一致）
4. **响应时间** < 60秒（从输入到 STL 导出）
5. **可打印性** > 95%（无支撑直接打印成功率）

---

## 3. 系统架构设计

### 3.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        用户交互层                            │
│           （自然语言输入：描述所需图案样式）                 │
│           例如："五角星"、"爱心"、"Happy Birthday"            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  固定框架模板层                              │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │  底座框架模板    │         │  面板框架模板    │          │
│  │  130×115×33mm   │         │  135×120×2mm     │          │
│  │  (预定义代码)    │         │  (预定义代码)    │          │
│  └──────────────────┘         └──────────────────┘          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                     LLM 图案生成引擎                         │
│  ┌─────────────┐   ┌──────────────┐   ┌─────────────────┐  │
│  │System Prompt│──▶│  GPT-4/Claude │──▶│单图案几何代码   │  │
│  │ +图案示例库  │   │  (图案推理)  │   │   (40×40mm)     │  │
│  └─────────────┘   └──────────────┘   └─────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   图案复制与布局层                           │
│  ┌──────────────┐   ┌─────────────┐   ┌─────────────────┐  │
│  │单图案代码执行│──▶│复制到4个位置│──▶│ 2×2网格布局      │  │
│  │(OpenCASCADE)│   │(平移变换)    │   │ 间距5-10mm      │  │
│  └──────────────┘   └─────────────┘   └─────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   几何组合与执行层                           │
│  ┌──────────────┐   ┌─────────────┐   ┌─────────────────┐  │
│  │4图案布尔并集 │──▶│框架+图案组合│──▶│ 几何完整性检查   │  │
│  │(Union操作)   │   │(Union操作)  │   │ (Manifold Check)│  │
│  └──────────────┘   └─────────────┘   └─────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                     STL 导出层                               │
│  ┌──────────────┐   ┌─────────────┐   ┌─────────────────┐  │
│  │  网格化转换  │──▶│  STL 导出   │──▶│ 打印预览验证     │  │
│  │  (Meshing)   │   │(底座+面板)  │   │  (Cura/Prusa)   │  │
│  └──────────────┘   └─────────────┘   └─────────────────┘  │
└─────────────────────────────────────────────────────────────┘
     最终输出：每个模具可制作4个糕点的STL文件
```

### 3.2 数据流

| 阶段 | 输入 | 处理模块 | 输出 |
|------|------|----------|------|
| 1. 需求解析 | 自然语言描述 | LLM (System Prompt) | 设计意图结构化数据 |
| 2. 代码生成 | 设计意图 + Few-Shot Examples | LLM (Code Generator) | Python 代码（含模具逻辑） |
| 3. 代码执行 | Python 代码 | OpenCASCADE + Python | 几何对象 (TopoDS_Shape) |
| 4. 网格化 | 几何对象 | Meshing 算法 | 三角网格 (Triangular Mesh) |
| 5. 验证导出 | 三角网格 | STL Exporter + Validator | STL 文件（模具 A/B） |

### 3.3 关键模块说明

#### 3.3.1 LLM 推理引擎
- **职责**：将自然语言转换为可执行的 Python/OpenCASCADE 代码
- **核心能力**：
  - 几何指令理解（尺寸、形状、布尔操作）
  - 模具设计约束应用（收缩率、拔模斜度、分型面）
  - Chain of Thought (CoT) 推理

#### 3.3.2 几何计算引擎
- **职责**：执行精确的 CAD 操作
- **核心能力**：
  - 布尔运算（Union, Subtract, Intersect）
  - 特征操作（Fillet, Chamfer, Draft）
  - 拓扑管理（确保几何完整性）

#### 3.3.3 验证与导出模块
- **职责**：确保 STL 文件质量
- **核心检查**：
  - 流形性验证（Manifold）
  - 法线一致性（Normal Consistency）
  - 自相交检测

---

## 4. 技术规范

### 4.1 硬件环境要求

| 组件 | 最低要求 | 推荐配置 |
|------|----------|----------|
| CPU | 4 核 2.0GHz | 8 核 3.0GHz+ |
| 内存 | 8 GB | 16 GB+ |
| 存储 | 20 GB 可用空间 | SSD 50 GB+ |
| GPU | 无要求 | NVIDIA GPU（加速网格化） |

### 4.2 软件环境要求

#### 4.2.1 核心依赖

| 软件/库 | 版本要求 | 用途 |
|---------|----------|------|
| Python | 3.8 - 3.11 | 主要开发语言 |
| pythonocc-core | 7.6.0+ | OpenCASCADE Python 绑定 |
| numpy | 1.23+ | 数值计算 |
| trimesh | 3.20+ | 网格处理与 STL 导出 |

#### 4.2.2 可选增强库

| 库名称 | 用途 |
|--------|------|
| FreeCAD Python API | 更高级的 CAD 功能（备选方案） |
| pygmsh | 高级网格生成 |
| meshio | 多格式网格 I/O |

#### 4.2.3 LLM 接口要求

| LLM 提供商 | 模型版本 | API 类型 |
|-----------|----------|----------|
| OpenAI | GPT-4 / GPT-4 Turbo | REST API |
| Anthropic | Claude 3 Opus/Sonnet | REST API |

**关键要求**：
- 上下文窗口 > 8K tokens（用于承载 System Prompt + Examples）
- 支持代码生成模式

### 4.3 系统安装步骤

```bash
# 1. 创建虚拟环境
python3 -m venv codetostl-env
source codetostl-env/bin/activate  # Linux/Mac
# codetostl-env\Scripts\activate  # Windows

# 2. 安装 OpenCASCADE 绑定（推荐使用 conda）
conda install -c conda-forge pythonocc-core

# 3. 安装其他依赖
pip install numpy trimesh requests

# 4. 验证安装
python -c "from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox; print('Success')"
```

### 4.4 接口定义

#### 4.4.1 LLM 输入接口
```python
{
  "system_prompt": "你是一个高级 3D 几何建模工程师...",
  "user_input": "设计一个可以注塑 50x30x10mm 铭牌的模具，材料 PP",
  "examples": [...],  # Few-shot 示例
  "parameters": {
    "temperature": 0.2,
    "max_tokens": 2000
  }
}
```

#### 4.4.2 代码执行接口
```python
def execute_generated_code(code: str) -> TopoDS_Shape:
    """
    在沙箱中执行 LLM 生成的代码

    Returns:
        几何对象或错误信息
    """
    pass
```

#### 4.4.3 图案复制与布局接口
```python
def replicate_pattern_to_4_positions(pattern_shape: TopoDS_Shape) -> TopoDS_Shape:
    """
    将单个图案复制到4个固定位置（2×2网格布局）

    Args:
        pattern_shape: 单个图案的几何对象（40×40mm，中心在原点）

    Returns:
        包含4个图案的组合几何对象

    布局说明：
        位置1（左上）: 平移到 (32.5, 28.75, 0)
        位置2（右上）: 平移到 (97.5, 28.75, 0)
        位置3（左下）: 平移到 (32.5, 86.25, 0)
        位置4（右下）: 平移到 (97.5, 86.25, 0)
        图案间距：约15mm (中心到中心距离65mm)
    """
    pass
```

#### 4.4.4 STL 导出接口
```python
def export_to_stl(shape: TopoDS_Shape,
                  output_path: str,
                  linear_deflection: float = 0.1) -> bool:
    """
    将几何对象导出为 STL 文件

    Args:
        shape: OpenCASCADE 几何对象
        output_path: 输出文件路径
        linear_deflection: 网格化精度参数

    Returns:
        导出是否成功
    """
    pass
```

---

## 5. 实施指南

### 5.1 阶段一：环境搭建与基础验证

#### 5.1.1 几何建模内核安装与测试

**步骤 1：安装 pythonocc-core**

推荐使用 conda 安装（避免编译问题）：
```bash
conda install -c conda-forge pythonocc-core=7.7.0
```

**步骤 2：验证点 1 - 基础几何操作测试**

创建测试脚本 `test_occ_basic.py`：
```python
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCC.Extend.DataExchange import write_stl_file

# 创建一个长方体
box = BRepPrimAPI_MakeBox(100, 100, 50).Shape()

# 创建一个圆柱体
cylinder = BRepPrimAPI_MakeCylinder(20, 60).Shape()

# 执行布尔差集（从长方体中减去圆柱体）
cut_operation = BRepAlgoAPI_Cut(box, cylinder)
result = cut_operation.Shape()

# 导出为 STL
write_stl_file(result, "test_output.stl")
print("✅ 验证点 1 通过：成功生成包含布尔运算的 STL 文件")
```

**成功标准**：
- 脚本无错误执行
- 生成 `test_output.stl` 文件
- 可在 MeshLab/Blender 中正常打开

---

#### 5.1.2 LLM 接口配置

**步骤 1：配置 API 密钥**

创建配置文件 `.env`：
```bash
OPENAI_API_KEY=sk-your-api-key-here
# 或
ANTHROPIC_API_KEY=your-anthropic-key-here
```

**步骤 2：创建 LLM 调用封装**

`llm_interface.py`：
```python
import os
import openai

def call_llm(system_prompt: str, user_input: str) -> str:
    """调用 LLM 生成代码"""
    openai.api_key = os.getenv("OPENAI_API_KEY")

    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
        temperature=0.2,
        max_tokens=2000
    )

    return response.choices[0].message.content
```

---

#### 5.1.3 示例代码库准备（Few-Shot Learning）

**目标**：提供 5-10 个高质量示例，教导 LLM 如何编写几何代码。

**示例 1：创建简单长方体**
```python
# 用户需求：创建一个 50x30x20mm 的长方体
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox

# 创建长方体（单位：mm）
box = BRepPrimAPI_MakeBox(50, 30, 20).Shape()
final_shape = box
```

**示例 2：带孔的长方体**
```python
# 用户需求：创建一个 100x100x50mm 的长方体，中心有直径 30mm 的通孔
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCC.Core.gp import gp_Ax2, gp_Pnt, gp_Dir

# 创建长方体
box = BRepPrimAPI_MakeBox(100, 100, 50).Shape()

# 创建圆柱体（用于布尔减去）
axis = gp_Ax2(gp_Pnt(50, 50, 0), gp_Dir(0, 0, 1))
cylinder = BRepPrimAPI_MakeCylinder(axis, 15, 50).Shape()

# 执行布尔差集
cut_op = BRepAlgoAPI_Cut(box, cylinder)
final_shape = cut_op.Shape()
```

**示例 3：五角星图案**
```python
# 用户需求：生成一个五角星图案（糕点印花）
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace
from OCC.Core.gp import gp_Pnt, gp_Vec
import math

# 创建五角星轮廓（简化版：使用5个圆柱组合）
star_points = []
for i in range(5):
    angle = i * 2 * math.pi / 5 - math.pi / 2
    x = 20 * math.cos(angle)
    y = 20 * math.sin(angle)
    cylinder = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, 0), gp_Dir(0, 0, 1)), 5, 3).Shape()
    star_points.append(cylinder)

# 组合所有点（简化示例）
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse
pattern_shape = star_points[0]
for point in star_points[1:]:
    pattern_shape = BRepAlgoAPI_Fuse(pattern_shape, point).Shape()
```

**示例 4：文字图案**
```python
# 用户需求：生成文字"LOVE"的凸起图案
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox

# 简化版：使用长方体组合成字母（实际可用文字转轮廓库）
# 这里仅展示L字母
vertical_bar = BRepPrimAPI_MakeBox(gp_Pnt(-20, -15, 0), gp_Pnt(-15, 15, 3)).Shape()
horizontal_bar = BRepPrimAPI_MakeBox(gp_Pnt(-20, -15, 0), gp_Pnt(-5, -10, 3)).Shape()

from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse
pattern_shape = BRepAlgoAPI_Fuse(vertical_bar, horizontal_bar).Shape()
```

**存储方式**：将这些示例整合到 `examples.json` 中，在构建 System Prompt 时动态加载。

---

### 5.2 阶段二：提示工程（核心）

#### 5.2.1 System Prompt 设计

System Prompt 是确保 LLM 输出符合要求的关键。

**完整 System Prompt 模板**：

```markdown
# 角色定义
你是一个专业的糕点模具图案设计师，精通 3D 几何建模。你的任务是：
1. 理解用户描述的图案需求（如星星、爱心、文字等）
2. 生成**仅包含图案部分**的可执行 Python 代码
3. 代码将与固定框架模板自动组合，生成完整模具

# 输出要求
- ⚠️ **严格禁止**：输出任何解释性文字、注释说明、或代码块标记（如 ```python）
- ✅ **必须**：直接输出纯 Python 代码，可立即执行
- ✅ **必须**：代码的最后一行必须定义变量 `pattern_shape`，这是**单个图案**的几何对象
- ✅ **必须**：图案中心位于原点 (0, 0, 0)
- ✅ **必须**：图案尺寸约 **40×40×3mm**（XY平面40mm，Z高度3mm）
- ⚠️ **注意**：生成的单个图案将自动复制到4个位置（2×2布局）

# 可用函数库
你可以使用以下 pythonocc-core 模块：

## 基础图形
```python
from OCC.Core.BRepPrimAPI import (
    BRepPrimAPI_MakeBox,      # 长方体
    BRepPrimAPI_MakeCylinder, # 圆柱体
    BRepPrimAPI_MakeSphere    # 球体
)
```

## 布尔运算
```python
from OCC.Core.BRepAlgoAPI import (
    BRepAlgoAPI_Cut,    # 差集（减去）
    BRepAlgoAPI_Fuse,   # 并集（合并）
    BRepAlgoAPI_Common  # 交集
)
```

## 坐标系统
```python
from OCC.Core.gp import (
    gp_Pnt,  # 点：gp_Pnt(x, y, z)
    gp_Dir,  # 方向：gp_Dir(dx, dy, dz)
    gp_Ax2   # 坐标轴：gp_Ax2(origin_point, direction)
)
```

# 糕点模具图案设计约束
1. **单图案尺寸限制**（重要）：
   - 图案建议尺寸：**40mm × 40mm** (XY平面)
   - 最大不超过：45mm × 45mm
   - 凸起高度：2-5mm (建议3mm，保证印花清晰)
   - 最小细节尺寸：> 1mm (保证3D打印精度)

2. **位置要求**：
   - 单图案中心位于原点 (0, 0, 0)
   - Z轴向上为凸起方向（正值）
   - 系统会自动将图案复制到4个位置（你无需关心布局）

3. **封闭性**：所有生成的几何体必须是封闭的（watertight），否则 STL 导出会失败

4. **单位**：所有尺寸默认单位为 **毫米 (mm)**

5. **食品安全**：生成的图案应平滑，避免尖锐边角（最小圆角半径 0.5mm）

# 代码示例
{examples}  # 这里会动态插入 Few-Shot 示例

# 现在开始处理用户的需求
用户输入将在下一条消息中提供。请严格按照上述规则生成代码。
```

---

#### 5.2.2 Chain of Thought (CoT) 策略

为提高复杂需求的处理准确性，可在 User Prompt 中引导 LLM 分步思考。

**策略 1：显式分步提示**

```python
user_input = """
产品需求：设计一个可以注塑 50x30x10mm 铭牌的模具
材料：PP
其他要求：需要分型面

请按以下步骤思考（仅在代码注释中体现）：
步骤 1：计算 PP 材料收缩补偿后的尺寸
步骤 2：创建放大后的铭牌几何体（这是型腔的负形）
步骤 3：创建模具毛坯（足够大以容纳型腔）
步骤 4：通过布尔差集在毛坯中挖出型腔
步骤 5：在分型面位置将模具分割为 A/B 两部分
"""
```

**策略 2：隐式推理（高级）**

在 System Prompt 中添加：
```markdown
# 推理要求
在生成最终代码前，请在脑海中完成以下分析：
1. 识别产品的基本几何形状
2. 确定所需的布尔运算序列
3. 计算必要的材料补偿参数
4. 规划分型面位置（如果需要）
```

---

#### 5.2.3 错误处理与自修正机制

**验证点 2：错误反馈循环设计**

当 LLM 生成的代码执行失败时，将错误信息反馈给 LLM 进行修正。

**实现示例**：
```python
def execute_with_retry(code: str, max_retries: int = 3) -> TopoDS_Shape:
    """执行代码，失败时自动重试"""

    for attempt in range(max_retries):
        try:
            # 执行代码
            exec_globals = {}
            exec(code, exec_globals)
            return exec_globals['final_shape']

        except Exception as e:
            error_message = f"代码执行失败：{str(e)}\n\n错误代码：\n{code}"

            # 将错误反馈给 LLM
            fix_prompt = f"""
            之前生成的代码执行时出现错误：

            错误信息：{str(e)}

            原始代码：
            {code}

            请修正代码中的错误，重新生成完整的 Python 代码。
            """

            # 调用 LLM 获取修正后的代码
            code = call_llm(SYSTEM_PROMPT, fix_prompt)

    raise RuntimeError("达到最大重试次数，代码仍无法执行")
```

**常见错误类型与修正提示**：

| 错误类型 | 错误信息示例 | 修正提示 |
|---------|-------------|----------|
| 非流形几何 | `Non-manifold result from Boolean operation` | "布尔运算产生了非封闭几何体，请检查操作对象是否重叠或相切" |
| 变量未定义 | `NameError: name 'final_shape' is not defined` | "代码必须在最后定义 `final_shape` 变量" |
| 模块导入错误 | `ImportError: cannot import name 'xxx'` | "请只使用 System Prompt 中列出的 pythonocc-core 函数" |

---

### 5.3 阶段三：执行与验证

#### 5.3.1 代码沙箱执行

**验证点 3：安全沙箱环境**

为防止恶意代码或意外系统破坏，使用 Python 的 `RestrictedPython` 或 Docker 容器。

**简化方案（基于 exec 的受限环境）**：
```python
import sys
from io import StringIO

def safe_exec(code: str, timeout: int = 30):
    """在受限环境中执行代码"""

    # 定义允许的全局命名空间
    allowed_globals = {
        '__builtins__': {
            'range': range,
            'len': len,
            'tuple': tuple,
            # 只添加必要的内置函数
        },
        # 导入允许的库
        'BRepPrimAPI_MakeBox': BRepPrimAPI_MakeBox,
        'BRepAlgoAPI_Cut': BRepAlgoAPI_Cut,
        # ... 其他允许的类
    }

    # 捕获标准输出（防止打印敏感信息）
    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        exec_namespace = {}
        exec(code, allowed_globals, exec_namespace)
        return exec_namespace.get('final_shape')
    finally:
        sys.stdout = old_stdout
```

**Docker 容器方案（生产环境推荐）**：
```dockerfile
FROM continuumio/miniconda3
RUN conda install -c conda-forge pythonocc-core
WORKDIR /workspace
CMD ["python", "execute_code.py"]
```

---

#### 5.3.2 几何完整性检查

**验证点 4：STL 导出前的质量检查**

在导出 STL 之前，必须验证几何体的完整性。

**检查项目 1：流形性检查（Manifold Check）**

```python
from OCC.Core.BRepCheck import BRepCheck_Analyzer

def check_manifold(shape: TopoDS_Shape) -> bool:
    """检查几何体是否为流形（封闭且无自相交）"""
    analyzer = BRepCheck_Analyzer(shape)
    is_valid = analyzer.IsValid()

    if not is_valid:
        print("❌ 几何体无效，原因：")
        # 可以进一步获取详细错误信息

    return is_valid
```

**检查项目 2：法线一致性检查**

```python
def check_normals(mesh) -> bool:
    """检查三角网格的法线是否一致朝外"""
    # 使用 trimesh 库
    import trimesh

    # 修复法线方向
    mesh.fix_normals()

    # 检查是否有反向三角形
    is_consistent = mesh.is_winding_consistent

    return is_consistent
```

**完整验证流程**：
```python
def validate_and_export(shape: TopoDS_Shape, output_path: str):
    """验证几何体并导出 STL"""

    # 1. 流形性检查
    if not check_manifold(shape):
        raise ValueError("几何体非流形，无法导出 STL")

    # 2. 网格化
    mesh = convert_shape_to_mesh(shape, linear_deflection=0.1)

    # 3. 法线一致性检查
    if not check_normals(mesh):
        print("⚠️  警告：法线方向不一致，已自动修复")

    # 4. 自相交检查
    if mesh.is_self_intersecting:
        raise ValueError("网格存在自相交")

    # 5. 导出 STL
    mesh.export(output_path)
    print(f"✅ STL 文件已导出：{output_path}")
```

---

#### 5.3.3 STL 网格化与导出

**网格化参数说明**：

| 参数 | 说明 | 推荐值 |
|------|------|--------|
| `linear_deflection` | 网格与精确几何的最大偏差（mm） | 0.1 - 0.5 |
| `angular_deflection` | 角度偏差（弧度） | 0.5 |
| `relative` | 是否使用相对偏差 | False |

**导出代码**：
```python
from OCC.Extend.DataExchange import write_stl_file
from OCC.Core.StlAPI import StlAPI_Writer
from OCC.Core.BRepMesh import BRepMesh_IncrementalMesh

def export_to_stl(shape: TopoDS_Shape,
                  output_path: str,
                  linear_deflection: float = 0.1):
    """导出 STL 文件"""

    # 步骤 1：网格化（将 B-Rep 转换为三角网格）
    mesh = BRepMesh_IncrementalMesh(shape, linear_deflection)
    mesh.Perform()

    if not mesh.IsDone():
        raise RuntimeError("网格化失败")

    # 步骤 2：导出 STL
    stl_writer = StlAPI_Writer()
    stl_writer.SetASCIIMode(False)  # 使用二进制格式（文件更小）
    stl_writer.Write(shape, output_path)

    print(f"✅ STL 导出成功：{output_path}")
```

---

#### 5.3.4 最终验证：切片软件测试

**步骤 1：使用 Cura/PrusaSlicer 打开 STL**

导入生成的 STL 文件，检查是否有警告：
- ✅ 无警告：模型完美
- ⚠️  "Non-manifold edges detected"：需要修复
- ❌ "Model is broken"：几何生成失败

**步骤 2：视觉检查**

在切片软件中旋转模型，检查：
- 表面是否光滑（无破洞）
- 分型面是否清晰
- 型腔深度是否正确

**步骤 3：切片测试**

实际进行切片，检查：
- 是否有不可打印的悬空结构
- 是否需要支撑材料

---

## 6. 质量保证与验证

### 6.1 验证点矩阵

| 验证点 | 阶段 | 验证内容 | 成功标准 | 测试方法 |
|--------|------|----------|----------|----------|
| **VP-1** | 环境搭建 | OpenCASCADE 基础功能 | 能生成包含布尔运算的 STL | 运行 `test_occ_basic.py` |
| **VP-2** | 提示工程 | LLM 错误修正能力 | 3 次重试内修正代码错误 | 故意注入错误，测试修正 |
| **VP-3** | 代码执行 | 沙箱安全性 | 恶意代码被阻止 | 尝试执行 `import os; os.system('rm -rf /')` |
| **VP-4** | STL 导出 | 几何完整性 | 流形性检查通过 + 无自相交 | 使用 `BRepCheck_Analyzer` |

### 6.2 系统级测试用例

#### 测试用例 1：简单长方体产品
```
输入：设计一个 100x50x30mm ABS 材料的长方体产品的注塑模具
期望输出：
  - 生成代码无错误
  - 导出模具 A/B 两部分的 STL
  - 型腔尺寸 = 100.5 x 50.25 x 30.15mm（考虑 0.5% 收缩率）
```

#### 测试用例 2：带孔的圆柱体
```
输入：设计一个直径 60mm、高 40mm 的圆柱体，中心有直径 20mm 的通孔，材料 PP
期望输出：
  - 布尔差集操作正确执行
  - 孔的直径 = 20.3mm（考虑 1.5% 收缩率）
  - STL 无流形性错误
```

#### 测试用例 3：复杂组合几何
```
输入：设计一个底座（100x100x20mm）+ 圆柱凸起（直径 40mm，高 30mm）的组合产品
期望输出：
  - 正确执行布尔并集
  - 分型面在底座顶部（Z=20mm）
  - 模具 A/B 可正确分离
```

### 6.3 性能指标（KPI）

| 指标 | 目标值 | 测量方法 |
|------|--------|----------|
| 代码生成成功率（首次） | > 70% | 统计前 100 个请求的成功次数 |
| 错误修正成功率（3 次重试内） | > 90% | 统计自动修正的成功率 |
| STL 流形性通过率 | 100% | 所有导出的 STL 必须通过检查 |
| 平均响应时间 | < 30 秒 | 从输入到 STL 导出的总时间 |

### 6.4 质量保证流程

```
用户输入
   ↓
[LLM 代码生成] ──失败──▶ [错误日志记录]
   ↓ 成功                      ↓
[代码语法检查] ──失败──▶ [自动修正（最多 3 次）]
   ↓ 通过                      ↓
[沙箱执行] ─────失败──▶ [错误反馈给 LLM]
   ↓ 成功                      ↓
[几何完整性检查] ─失败─▶ [人工审查]
   ↓ 通过
[STL 导出]
   ↓
[切片软件验证] ─失败─▶ [标记问题案例]
   ↓ 通过
✅ 交付给用户
```

---

## 7. 风险与限制

### 7.1 已知技术限制

| 限制类型 | 具体描述 | 缓解措施 |
|---------|---------|---------|
| **几何复杂度** | 无法处理自由曲面、复杂倒角等高级特征 | 限制在基础几何体 + 布尔运算范围内 |
| **LLM 幻觉** | 可能生成不存在的 pythonocc 函数 | 严格限制 System Prompt 中的可用函数列表 |
| **拔模斜度** | pythonocc-core 的拔模功能有限 | 使用近似方法或人工后处理 |
| **分型面自动生成** | 复杂产品的分型面计算困难 | 初期只支持简单的平面分型 |

### 7.2 风险评估

#### 高风险项

1. **LLM 代码质量不稳定**
   - 概率：高
   - 影响：导致大量执行失败
   - 应对：建立完善的错误反馈循环 + 增加 Few-Shot 示例数量

2. **几何操作产生非流形结果**
   - 概率：中
   - 影响：STL 导出失败或文件损坏
   - 应对：严格的几何完整性检查 + 自动修复工具（如 MeshLab 的修复脚本）

#### 中风险项

3. **材料收缩率数据库不全**
   - 概率：中
   - 影响：补偿不准确
   - 应对：建立可扩展的材料参数数据库

4. **执行性能问题（复杂模型）**
   - 概率：低
   - 影响：响应时间过长（> 2 分钟）
   - 应对：优化网格化参数 + 使用 GPU 加速

### 7.3 不支持的场景

明确告知用户以下场景暂不支持：
- ❌ 包含复杂曲面的产品（如玩具公仔、汽车部件）
- ❌ 多型腔模具（一模多穴）
- ❌ 侧向抽芯、斜顶等高级模具结构
- ❌ 模具冷却水路设计

### 7.4 未来改进方向

| 改进项 | 优先级 | 预期收益 |
|--------|--------|----------|
| 集成 FreeCAD API 支持更多 CAD 操作 | 高 | 扩展可处理的几何复杂度 |
| 引入强化学习优化 LLM Prompt | 中 | 提升代码生成成功率到 90%+ |
| 开发图形化 Web 界面 | 中 | 降低使用门槛 |
| 支持参数化模板库 | 低 | 加速常见产品的模具生成 |

---

## 8. 附录

### 8.1 完整代码示例

#### 示例 A：端到端工作流

```python
"""
完整的 Code-to-STL 工作流示例
"""
import os
from llm_interface import call_llm
from OCC.Extend.DataExchange import write_stl_file

# ==================== 配置 ====================
SYSTEM_PROMPT = """
你是一个专业的 3D 几何建模工程师...
（完整 System Prompt，见 5.2.1 节）
"""

# ==================== 主流程 ====================
def main():
    # 1. 用户输入
    user_request = "设计一个可以注塑 50x30x10mm 铭牌的模具，材料 PP"

    # 2. 调用 LLM 生成代码
    print("🤖 正在生成代码...")
    generated_code = call_llm(SYSTEM_PROMPT, user_request)

    # 3. 执行代码
    print("⚙️  正在执行代码...")
    exec_globals = {}
    try:
        exec(generated_code, exec_globals)
        shape = exec_globals['final_shape']
    except Exception as e:
        print(f"❌ 执行失败：{e}")
        return

    # 4. 导出 STL
    print("📦 正在导出 STL...")
    output_path = "mold_output.stl"
    write_stl_file(shape, output_path)

    print(f"✅ 完成！文件已保存到：{output_path}")

if __name__ == "__main__":
    main()
```

---

### 8.2 pythonocc-core 快速参考

#### 常用类与方法

| 类名 | 用途 | 示例 |
|------|------|------|
| `BRepPrimAPI_MakeBox(l, w, h)` | 创建长方体 | `box = BRepPrimAPI_MakeBox(100, 50, 30).Shape()` |
| `BRepPrimAPI_MakeCylinder(r, h)` | 创建圆柱体 | `cyl = BRepPrimAPI_MakeCylinder(20, 50).Shape()` |
| `BRepAlgoAPI_Cut(shape1, shape2)` | 布尔差集 | `result = BRepAlgoAPI_Cut(box, cyl).Shape()` |
| `BRepAlgoAPI_Fuse(shape1, shape2)` | 布尔并集 | `union = BRepAlgoAPI_Fuse(s1, s2).Shape()` |
| `gp_Pnt(x, y, z)` | 定义点 | `origin = gp_Pnt(0, 0, 0)` |
| `gp_Ax2(point, direction)` | 定义坐标轴 | `axis = gp_Ax2(origin, gp_Dir(0, 0, 1))` |

#### 坐标系统说明

```
OpenCASCADE 使用右手坐标系：
     Z (高度)
     ↑
     |
     |
     •────→ X (长度)
    /
   ↙
  Y (宽度)
```

---

### 8.3 故障排查指南

| 错误现象 | 可能原因 | 解决方案 |
|---------|---------|---------|
| `ImportError: No module named 'OCC'` | pythonocc 未正确安装 | 使用 conda 安装：`conda install -c conda-forge pythonocc-core` |
| `BRepAlgoAPI_Cut 返回空形状` | 两个几何体没有重叠 | 检查几何体位置，确保有交集 |
| `StlAPI_Writer 导出失败` | 几何体非流形 | 使用 `BRepCheck_Analyzer` 检查并修复 |
| LLM 生成代码包含 ```python 标记 | System Prompt 不够严格 | 在 Prompt 中强调"不要输出代码块标记" |
| 执行超时 | 几何计算过于复杂 | 简化几何体或增加超时时间 |

---

### 8.4 图案模板库参考

**常见图案分类**：

| 类别 | 示例图案 | 难度 | 推荐高度 |
|------|---------|------|---------|
| 基础几何 | 圆形、方形、三角形 | ⭐ | 2-3mm |
| 星形图案 | 五角星、六角星 | ⭐⭐ | 3-4mm |
| 爱心/花朵 | 心形、简单花瓣 | ⭐⭐ | 3-4mm |
| 文字/数字 | 英文字母、数字 | ⭐⭐⭐ | 3-5mm |
| 卡通形象 | 简化卡通、表情 | ⭐⭐⭐⭐ | 3-5mm |

**预定义模板示例**：
```python
# 图案模板库（可扩展）
PATTERN_TEMPLATES = {
    'star': generate_star_pattern,
    'heart': generate_heart_pattern,
    'circle': generate_circle_pattern,
    # 可继续添加...
}
```

---

### 8.5 参考资源

#### 官方文档
- [pythonocc-core GitHub](https://github.com/tpaviot/pythonocc-core)
- [OpenCASCADE 官方文档](https://dev.opencascade.org/)

#### 教程与示例
- [pythonocc Examples Gallery](https://github.com/tpaviot/pythonocc-demos)
- [OpenCASCADE 几何建模教程](https://old.opencascade.com/doc/occt-6.9.0/overview/html/index.html)

#### 糕点模具设计参考
- 样本文件：`stl_examples/` 目录下的乐高组和卡皮巴拉组模具
- 食品级3D打印材料指南（PLA、PETG食品安全标准）

---

## 版本历史

| 版本 | 日期 | 变更说明 |
|------|------|----------|
| v1.0 | 2025-11-25 | 初始版本（注塑模具方案） |
| v2.0 | 2025-11-25 | **重大更新**：项目定位调整为糕点模具，采用固定框架+图案生成模式 |
| v2.1 | 2025-11-25 | **架构更新**：明确4图案位置布局（2×2网格），单图案尺寸40×40mm |

---

**文档结束**
