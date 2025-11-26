# Code-to-STL: 糕点模具STL生成系统

自动化生成糕点模具的3D打印STL文件系统。通过固定框架模板和可变图案设计，快速生成用于烘焙的定制模具。

## 功能特点

- 🏗️ **固定框架模板**：基于实际样例分析的标准底座和面板框架
- 🎨 **图案复制系统**：自动将单个图案复制到2×2网格布局（4个位置）
- 🔧 **精确配合设计**：底座角部圆柱凸起与面板孔位精确匹配
- 📦 **STL导出**：直接生成可用于3D打印的STL文件

## 系统架构

```
codetostl/
├── templates/          # 固定框架模板
│   └── fixed_frame.py  # 底座和面板框架生成
├── utils/              # 工具函数
│   └── pattern_replicator.py  # 图案复制和镂空
├── stl_examples/       # 参考样例STL文件
├── test_without_llm.py # 测试脚本（使用预定义图案）
└── output/             # 生成的STL文件输出目录
```

## 快速开始

### 环境要求

- Python 3.8+
- Miniconda/Anaconda

### 安装步骤

1. **克隆仓库**
```bash
git clone https://github.com/harryc904/codetostl.git
cd codetostl
```

2. **创建Conda环境**
```bash
conda create -n pastry_mold python=3.10
conda activate pastry_mold
```

3. **安装依赖**
```bash
conda install -c conda-forge pythonocc-core
pip install openai python-dotenv
```

4. **配置环境变量**（可选，仅在使用LLM功能时需要）
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OpenAI API Key
```

### 运行测试

```bash
python test_without_llm.py
```

生成的STL文件将保存在 `output/` 目录：
- `star_pattern_base.stl` - 底座（130×115×33mm）
- `star_pattern_panel.stl` - 面板（135×120×2mm）

## 模具尺寸规格

### 底座框架
- **外部尺寸**：130 × 115 × 33 mm
- **中央镂空**：106 × 102 × 30 mm（大型贯穿式）
- **顶部台阶**：128 × 110 mm外框，108 × 90 mm内开口
- **角部圆柱**：直径8.5mm，位置(±58.8, ±50.1)

### 面板框架
- **外部尺寸**：135 × 120 × 2 mm
- **图案位置**：2×2网格，间距65mm(X) × 57.5mm(Y)
- **角部孔位**：直径9mm（比底座凸起大0.5mm余量）

## 项目文档

- `QUICK_START.md` - 详细的快速开始指南
- `mold_design_requirements.md` - 模具设计需求和规格
- `projectscope.md` - 项目范围和架构说明

## 技术栈

- **OpenCASCADE** (pythonocc-core) - 工业级CAD几何内核
- **Python 3.10** - 主要编程语言
- **OpenAI API** (可选) - LLM图案生成功能

## 示例输出

测试脚本会生成五角星图案的糕点模具：
- 底座包含4个角部定位凸起和大型中央空腔
- 面板包含4个五角星镂空（2×2布局）和4个角部孔

## 许可证

MIT License

## 作者

Code-to-STL System

## 致谢

基于对乐高和卡皮巴拉糕点模具样例的深度分析和测量。
