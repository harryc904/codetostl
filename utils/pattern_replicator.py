"""
图案复制工具
Pattern Replicator for 2×2 Grid Layout

将单个图案自动复制到4个固定位置（2×2网格布局）
每个糕点模具固定包含4个图案

作者：Code-to-STL System
版本：v1.0
"""

from OCC.Core.gp import gp_Trsf, gp_Vec
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse


# 4个图案位置的坐标（2×2网格）
# 坐标系：中心在原点
# 底座：X: -65~65mm, Y: -57.5~57.5mm, Z: 0~33mm
# 面板：X: -67.5~67.5mm, Y: -60~60mm, Z: 32.93~34.93mm
# 图案应放置在面板顶部（Z=34.93mm），中心均匀分布
PATTERN_POSITIONS = [
    (-32.5, -28.75, 34.93),   # 位置1：左上
    (32.5, -28.75, 34.93),    # 位置2：右上
    (-32.5, 28.75, 34.93),    # 位置3：左下
    (32.5, 28.75, 34.93),     # 位置4：右下
]


def replicate_to_4_positions(pattern_shape):
    """
    将单个图案复制到4个固定位置（2×2网格布局）

    Args:
        pattern_shape (TopoDS_Shape): 单个图案的几何对象
                                      假设图案中心在原点(0, 0, 0)
                                      尺寸约40×40mm

    Returns:
        TopoDS_Shape: 包含4个图案的组合几何对象

    布局说明：
        ┌─────────────────────────────────┐
        │  135×120mm 面板框架              │
        │                                  │
        │   [图案1]        [图案2]        │
        │   (左上)         (右上)         │
        │                                  │
        │   [图案3]        [图案4]        │
        │   (左下)         (右下)         │
        └─────────────────────────────────┘

    图案间距：
        - 水平间距（中心到中心）：65 mm
        - 垂直间距（中心到中心）：57.5 mm
        - 实际间隙（边缘到边缘）：约15-20 mm
    """
    patterns = []

    for i, pos in enumerate(PATTERN_POSITIONS, 1):
        # 创建平移变换
        trsf = gp_Trsf()
        trsf.SetTranslation(gp_Vec(pos[0], pos[1], pos[2]))

        # 应用变换到图案
        transformed = BRepBuilderAPI_Transform(pattern_shape, trsf, True).Shape()
        patterns.append(transformed)

        print(f"  ✓ 位置{i}复制完成：({pos[0]}, {pos[1]}, {pos[2]})")

    # 使用布尔并集合并4个图案
    print("  合并4个图案...")
    combined = patterns[0]
    for pattern in patterns[1:]:
        combined = BRepAlgoAPI_Fuse(combined, pattern).Shape()

    print("  ✅ 4个图案合并完成")
    return combined


def get_pattern_positions():
    """
    获取4个图案位置的坐标信息

    Returns:
        list: 包含4个位置坐标的列表 [(x, y, z), ...]
    """
    return PATTERN_POSITIONS.copy()


def validate_pattern_size(pattern_shape):
    """
    验证单个图案的尺寸是否符合要求（可选）

    Args:
        pattern_shape (TopoDS_Shape): 单个图案的几何对象

    Returns:
        tuple: (is_valid, message)

    注意：这是一个简化的验证，实际应检查边界框
    """
    # TODO: 实现边界框检查
    # 建议尺寸：40×40mm
    # 最大尺寸：45×45mm
    return True, "尺寸验证通过（简化版）"


def cut_patterns_in_base(base_frame, pattern_shape):
    """
    底座已经在create_base_frame()中创建了正确的内壁结构
    这个函数现在只是返回底座本身

    Args:
        base_frame (TopoDS_Shape): 底座框架（已有内壁结构）
        pattern_shape (TopoDS_Shape): 单个图案（未使用）

    Returns:
        TopoDS_Shape: 底座框架（无需额外处理）
    """
    print("  ✅ 底座已包含正确的内壁结构（无需额外镂空）")
    return base_frame


def cut_patterns_and_corners_in_panel(panel_frame, pattern_shape):
    """
    在面板中镂空4个图案和4个角部圆柱孔

    Args:
        panel_frame (TopoDS_Shape): 面板框架
        pattern_shape (TopoDS_Shape): 单个图案（中心在原点）

    Returns:
        TopoDS_Shape: 镂空后的面板
    """
    from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCC.Core.gp import gp_Trsf, gp_Vec, gp_Ax2, gp_Pnt, gp_Dir
    from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeCylinder

    print("  镂空面板图案...")

    result = panel_frame

    # 1. 镂空4个图案位置
    # 注意：图案需要从面板底部开始镂空，穿透整个面板厚度
    panel_pattern_positions = [
        (-32.5, -28.75, 32.93),   # 从面板底部开始
        (32.5, -28.75, 32.93),
        (-32.5, 28.75, 32.93),
        (32.5, 28.75, 32.93),
    ]

    for i, pos in enumerate(panel_pattern_positions, 1):
        # 创建平移变换
        trsf = gp_Trsf()
        trsf.SetTranslation(gp_Vec(pos[0], pos[1], pos[2]))

        # 应用变换到图案
        transformed = BRepBuilderAPI_Transform(pattern_shape, trsf, True).Shape()

        # 从面板中减去图案
        result = BRepAlgoAPI_Cut(result, transformed).Shape()
        print(f"    ✓ 图案位置{i}镂空完成：({pos[0]}, {pos[1]}, {pos[2]})")

    # 2. 镂空4个角部圆柱孔（配合底座凸起）
    print("  镂空角部圆柱孔...")
    corner_positions = [
        (-58.8, -50.1),   # 左下角（与底座凸起位置精确对应）
        (58.8, -50.1),    # 右下角
        (-58.8, 50.1),    # 左上角
        (58.8, 50.1),     # 右上角
    ]

    cylinder_radius = 4.5  # 直径9mm，比底座凸起(8.5mm)略大，留0.5mm余量
    cylinder_height = 10   # 高度10mm（穿透面板2mm+余量）

    for x, y in corner_positions:
        # 创建圆柱（从面板底部开始）
        axis = gp_Ax2(gp_Pnt(x, y, 32.93), gp_Dir(0, 0, 1))
        cylinder = BRepPrimAPI_MakeCylinder(axis, cylinder_radius, cylinder_height).Shape()

        # 从面板中减去圆柱
        result = BRepAlgoAPI_Cut(result, cylinder).Shape()

    print("    ✓ 4个角部圆柱孔镂空完成")
    print("  ✅ 面板镂空完成")
    return result


if __name__ == "__main__":
    # 测试代码：创建一个简单的测试图案
    print("测试图案复制工具...")

    from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox

    # 创建一个简单的测试图案（20×20×3mm的小方块）
    test_pattern = BRepPrimAPI_MakeBox(
        -10, -10, 0,  # 起点（中心在原点）
        10, 10, 3     # 终点
    ).Shape()

    print("\n生成测试图案（20×20×3mm）...")
    print("复制到4个位置：")

    # 复制测试
    four_patterns = replicate_to_4_positions(test_pattern)

    print("\n✅ 测试完成！")
    print(f"4个图案位置：")
    for i, pos in enumerate(get_pattern_positions(), 1):
        print(f"  位置{i}：{pos}")
