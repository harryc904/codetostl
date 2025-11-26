# 快速开始 - AI生成糕点模具STL

这是一个最小化实验系统，用于快速验证"AI生成糕点模具"的概念。

## 🎯 目标

用LLM生成一个简单图案（如五角星），自动复制到4个位置（2×2布局），与固定框架组合，导出可3D打印的STL文件。

## 📋 前置要求

1. **Python环境**：Python 3.8-3.11
2. **依赖库**：
   - pythonocc-core（OpenCASCADE Python绑定）
   - openai（GPT-4 API）
3. **API密钥**：OpenAI API Key

## 🚀 安装步骤

### 步骤1：创建虚拟环境

```bash
# 使用conda（推荐）
conda create -n pastry_mold python=3.10
conda activate pastry_mold

# 或使用venv
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
```

### 步骤2：安装依赖

```bash
# 安装OpenCASCADE（推荐用conda）
conda install -c conda-forge pythonocc-core=7.7.0

# 安装其他依赖
pip install openai
```

### 步骤3：配置API密钥

```bash
# 方式1：环境变量
export OPENAI_API_KEY="sk-your-api-key-here"

# 方式2：创建.env文件
echo "OPENAI_API_KEY=sk-your-api-key-here" > .env
```

## ▶️ 运行实验

```bash
python quick_test.py
```

## 📁 项目结构

```
codetostl/
├── templates/
│   └── fixed_frame.py          # 固定框架模板（底座+面板）
├── utils/
│   └── pattern_replicator.py   # 图案复制工具（4位置布局）
├── quick_test.py               # 快速实验主脚本
├── output/                     # STL输出目录
│   ├── star_pattern_base.stl   # 底座（130×115×33mm + 4个图案）
│   └── star_pattern_panel.stl  # 面板（135×120×2mm）
└── QUICK_START.md              # 本文件
```

## 🎨 核心流程

```
用户描述图案
    ↓
LLM生成图案代码（单个，40×40mm）
    ↓
执行代码生成几何对象
    ↓
自动复制到4个位置（2×2网格）
    ↓
与固定框架组合
    ↓
导出STL文件
```

## 📐 技术参数

### 固定框架（永久不变）
- **底座**：130×115×33 mm
- **面板**：135×120×2 mm

### 图案布局（自动）
- **图案数量**：4个（2×2网格）
- **单图案尺寸**：40×40×3 mm（建议）
- **图案位置**：
  - 左上：(32.5, 28.75, 0)
  - 右上：(97.5, 28.75, 0)
  - 左下：(32.5, 86.25, 0)
  - 右下：(97.5, 86.25, 0)
- **图案间距**：15-20 mm

### 3D打印约束
- **最小线条宽度**：≥ 1 mm
- **圆角半径**：≥ 0.5 mm（内角）
- **凸起高度**：2-5 mm（推荐3mm）
- **打印方向**：面板朝下，无需支撑

## ✅ 验证步骤

1. **检查STL文件**
   ```bash
   ls -lh output/
   # 应看到2个文件：star_pattern_base.stl 和 star_pattern_panel.stl
   ```

2. **打开STL文件**
   - 用MeshLab、Cura或PrusaSlicer打开
   - 检查底座是否包含4个图案（2×2布局）
   - 验证图案间距是否合理（15-20mm）

3. **几何检查**
   - 无明显破洞（watertight）
   - 无自相交
   - 法线方向一致

4. **切片预览**
   - 导入Cura进行切片
   - 检查是否有警告信息
   - 确认可直接打印（无需支撑）

## 🔧 自定义图案

修改 `quick_test.py` 第 115 行：

```python
# 修改为你想要的图案
user_input = "生成一个爱心图案"
# 或
user_input = "生成字母A的图案"
# 或
user_input = "生成一个简单的笑脸图案"
```

## 📝 注意事项

1. **简化版本**：本系统为快速实验版本，不包含：
   - 错误重试机制
   - 完整性验证
   - 图案尺寸自动检查
   - 混合图案支持（4个位置不同图案）

2. **图案要求**：
   - 尽量使用基础几何（圆形、星形、爱心）
   - 避免复杂曲线和过多细节
   - 线条宽度≥1mm

3. **LLM限制**：
   - 首次生成可能失败（代码语法错误）
   - 可手动修改生成的代码并重新运行
   - 建议从简单图案开始

## 🐛 常见问题

### 问题1：ImportError: No module named 'OCC'
**解决**：pythonocc-core未正确安装
```bash
conda install -c conda-forge pythonocc-core
```

### 问题2：❌ 错误：未找到OPENAI_API_KEY环境变量
**解决**：设置API密钥
```bash
export OPENAI_API_KEY="your-key-here"
```

### 问题3：代码执行失败（NameError等）
**解决**：LLM生成的代码有误，检查生成的代码，手动修复后重新运行

### 问题4：STL文件有破洞
**解决**：使用MeshLab的"Repair Non-manifold"功能修复

## 📚 下一步

实验成功后，可以：
1. ✅ 扩展支持更多图案类型
2. ✅ 添加错误重试机制
3. ✅ 实现图案尺寸自动验证
4. ✅ 支持混合图案（4个位置不同）
5. ✅ 开发Web界面

## 📖 参考文档

- `projectscope.md` - 完整技术规范文档
- `mold_design_requirements.md` - 设计要求文档

---

**预计耗时**：1-2小时（从安装到生成第一个STL）

**成功标准**：生成2个STL文件，底座包含4个图案，可在MeshLab中打开

🎉 **祝实验成功！**
