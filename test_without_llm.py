#!/usr/bin/env python3
"""
测试脚本（无需LLM）- 直接使用预定义图案
Test Script Without LLM - Using Predefined Pattern

用于测试系统的复制、组合、导出功能
不需要调用OpenAI API

使用方法：
    python test_without_llm.py
"""

import os
import sys
from OCC.Extend.DataExchange import write_stl_file

# 导入自定义模块
sys.path.insert(0, os.path.dirname(__file__))
from templates.fixed_frame import create_base_frame, create_panel_frame
from utils.pattern_replicator import (
    replicate_to_4_positions,
    cut_patterns_in_base,
    cut_patterns_and_corners_in_panel
)


def create_star_pattern():
    """
    创建预定义的五角星图案
    Returns:
        TopoDS_Shape: 五角星几何对象
    """
    from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeCylinder
    from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCC.Core.gp import gp_Ax2, gp_Pnt, gp_Dir
    import math

    print("  生成五角星图案...")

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

    print("  ✅ 五角星图案生成完成")
    return pattern_shape


def main():
    """主函数"""
    print("="*60)
    print("  测试实验：糕点模具STL生成（无需LLM）")
    print("="*60)
    print()

    try:
        # 步骤1：创建预定义图案
        print("📐 步骤1：创建五角星图案（40×40×3mm）...")
        pattern_shape = create_star_pattern()
        print()

        # 步骤2：加载固定框架模板
        print("🔧 步骤2：加载固定框架模板...")
        base_frame = create_base_frame()
        panel_frame = create_panel_frame()
        print("  ✓ 底座框架：130×115×33 mm（带角部圆柱凸起）")
        print("  ✓ 面板框架：135×120×2 mm")
        print()

        # 步骤3：在底座中创建中央空腔
        print("🔨 步骤3：在底座中创建中央空腔...")
        final_base = cut_patterns_in_base(base_frame, pattern_shape)
        print()

        # 步骤4：在面板中镂空图案和角部圆柱孔
        print("🔨 步骤4：在面板中镂空图案和角部圆柱孔...")
        final_panel = cut_patterns_and_corners_in_panel(panel_frame, pattern_shape)
        print()

        # 步骤5：导出STL文件
        print("📦 步骤5：导出STL文件...")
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
        print(f"\n❌ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
