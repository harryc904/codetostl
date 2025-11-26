#!/usr/bin/env python3
"""
快速实验脚本 - AI生成糕点模具STL
Quick Test Script for AI-Generated Pastry Mold STL

功能：
1. 调用LLM生成单个图案代码
2. 执行代码生成图案几何
3. 复制到4个位置（2×2网格）
4. 与固定框架组合
5. 导出STL文件

使用方法：
    export OPENAI_API_KEY="your-key-here"
    python quick_test.py

作者：Code-to-STL System
版本：v1.0
"""

import os
import sys
from openai import OpenAI
from OCC.Extend.DataExchange import write_stl_file
from dotenv import load_dotenv

# 加载.env文件中的环境变量
load_dotenv()

# 导入自定义模块
sys.path.insert(0, os.path.dirname(__file__))
from templates.fixed_frame import create_base_frame, create_panel_frame
from utils.pattern_replicator import (
    cut_patterns_in_base,
    cut_patterns_and_corners_in_panel
)


# ==================== System Prompt ====================
SYSTEM_PROMPT = """你是糕点模具图案设计师，精通3D几何建模。

你的任务：生成**单个图案**的可执行Python代码（约40×40×3mm）

输出要求：
- ⚠️ **严格禁止**：输出任何解释性文字、注释说明、或代码块标记（如 ```python）
- ✅ **必须**：直接输出纯Python代码，可立即执行
- ✅ **必须**：代码的最后一行必须定义变量 `pattern_shape`
- ✅ **必须**：图案中心位于原点 (0, 0, 0)
- ✅ **必须**：图案尺寸约 40×40mm（XY平面），高度3mm（Z方向）

可用函数库：
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCC.Core.gp import gp_Pnt, gp_Dir, gp_Ax2
import math

设计约束：
- 最小线条宽度：≥ 1mm
- 凸起高度：3mm
- 所有内角添加圆角（≥ 0.5mm，使用BRepFilletAPI_MakeFillet）
- 避免悬空结构

示例（五角星简化版）：
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCC.Core.gp import gp_Ax2, gp_Pnt, gp_Dir
import math

# 创建5个圆柱组成五角星
star_points = []
for i in range(5):
    angle = i * 2 * math.pi / 5 - math.pi / 2
    x = 15 * math.cos(angle)
    y = 15 * math.sin(angle)
    axis = gp_Ax2(gp_Pnt(x, y, 0), gp_Dir(0, 0, 1))
    cylinder = BRepPrimAPI_MakeCylinder(axis, 4, 3).Shape()
    star_points.append(cylinder)

# 合并所有点
pattern_shape = star_points[0]
for point in star_points[1:]:
    pattern_shape = BRepAlgoAPI_Fuse(pattern_shape, point).Shape()

现在开始处理用户的需求。请严格按照上述规则生成代码。
"""


def generate_pattern_code(user_input, api_key=None):
    """
    调用LLM生成图案代码

    Args:
        user_input (str): 用户描述的图案需求
        api_key (str): OpenAI API密钥（可选，从环境变量读取）

    Returns:
        str: LLM生成的Python代码
    """
    if api_key:
        client = OpenAI(api_key=api_key)
    else:
        client = OpenAI()  # 从环境变量OPENAI_API_KEY读取

    print(f"🤖 正在调用LLM生成图案代码...")
    print(f"   用户需求：{user_input}\n")

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ],
        temperature=0.2,
        max_tokens=2000
    )

    generated_code = response.choices[0].message.content
    return generated_code


def execute_pattern_code(code):
    """
    在沙箱中执行LLM生成的代码

    Args:
        code (str): Python代码

    Returns:
        TopoDS_Shape: 生成的图案几何对象

    Raises:
        Exception: 代码执行失败
    """
    print("⚙️  执行图案代码...")

    # 定义允许的全局命名空间
    exec_globals = {
        '__builtins__': __builtins__,
    }

    try:
        exec(code, exec_globals)
        pattern_shape = exec_globals.get('pattern_shape')

        if pattern_shape is None:
            raise ValueError("代码未定义 'pattern_shape' 变量")

        print("✅ 图案生成成功\n")
        return pattern_shape

    except Exception as e:
        print(f"❌ 代码执行失败：{e}")
        print(f"\n生成的代码：\n{code}\n")
        raise


def main():
    """主函数"""
    print("="*60)
    print("  快速实验：AI生成糕点模具STL")
    print("="*60)
    print()

    # 检查API密钥
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ 错误：未找到OPENAI_API_KEY环境变量")
        print("\n请选择以下任一方式设置API密钥：")
        print("  方式1：创建.env文件")
        print("    1) 复制 .env.example 为 .env")
        print("    2) 编辑 .env 文件，填入你的API密钥")
        print("\n  方式2：使用环境变量")
        print("    export OPENAI_API_KEY='your-key-here'")
        sys.exit(1)

    # 用户输入（可修改为命令行参数）
    user_input = "生成一个简单的五角星图案，适合糕点印花"

    try:
        # 步骤1：调用LLM生成图案代码
        generated_code = generate_pattern_code(user_input)
        print("生成的代码：")
        print("-" * 60)
        print(generated_code)
        print("-" * 60)
        print()

        # 步骤2：执行代码生成图案
        pattern_shape = execute_pattern_code(generated_code)

        # 步骤3：加载固定框架
        print("🔧 加载固定框架模板...")
        base_frame = create_base_frame()
        panel_frame = create_panel_frame()
        print("  ✓ 底座框架：130×115×33 mm（带角部圆柱凸起）")
        print("  ✓ 面板框架：135×120×2 mm")
        print()

        # 步骤4：在底座中镂空图案
        print("🔨 在底座中镂空4个图案位置...")
        final_base = cut_patterns_in_base(base_frame, pattern_shape)
        print()

        # 步骤5：在面板中镂空图案和角部圆柱孔
        print("🔨 在面板中镂空图案和角部圆柱孔...")
        final_panel = cut_patterns_and_corners_in_panel(panel_frame, pattern_shape)
        print()

        # 步骤6：导出STL文件
        print("📦 导出STL文件...")
        os.makedirs("output", exist_ok=True)

        base_path = "output/star_pattern_base.stl"
        panel_path = "output/star_pattern_panel.stl"

        write_stl_file(final_base, base_path)   # 底座：镂空图案 + 角部凸起
        write_stl_file(final_panel, panel_path)  # 面板：镂空图案 + 角部孔

        print(f"  ✓ 底座：{base_path}")
        print(f"  ✓ 面板：{panel_path}")
        print()

        # 完成
        print("="*60)
        print("✅ 完成！糕点模具STL文件已生成")
        print("="*60)
        print()
        print("下一步：")
        print("  1. 用MeshLab或Cura打开STL文件验证")
        print("  2. 检查4个图案是否正确布局（2×2网格）")
        print("  3. 确认文件无破洞，可直接打印")
        print()

    except Exception as e:
        print(f"\n❌ 实验失败：{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
