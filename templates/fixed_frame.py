"""
固定框架模板
Fixed Frame Template for Pastry Molds

这个模块定义了糕点模具的固定框架（底座和面板）
框架尺寸基于样本分析（乐高组和卡皮巴拉组），永久不变

作者：Code-to-STL System
版本：v2.0（修正版）
"""

from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCC.Core.gp import gp_Pnt, gp_Dir, gp_Ax2


def create_base_frame():
    """
    生成底座框架（带角部圆柱凸起和内壁）

    基于样例分析的精确结构：
    - 外壁：130×115×33mm
    - 内壁：约98×?mm，从底部到Z=30mm
    - 顶部收窄台阶：127.3×110.4×2.93mm
    - 角部圆柱：直径约8.5mm

    Returns:
        TopoDS_Shape: 底座框架的几何对象
    """
    from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut

    # 1. 创建外部框架（底座主体）：130×115×33mm
    outer_box = BRepPrimAPI_MakeBox(
        gp_Pnt(-65, -57.5, 0),
        gp_Pnt(65, 57.5, 33)
    ).Shape()

    # 2. 创建内部空腔（从底部到Z=30mm）
    # 基于详细分析：内壁在X: -54 到 52，Y: -51 到 51
    # 注意：实测显示cavity略微不对称
    inner_cavity = BRepPrimAPI_MakeBox(
        gp_Pnt(-54, -51, 0),    # 起点
        gp_Pnt(52, 51, 30)      # 终点
    ).Shape()

    # 从外框中减去内部空腔
    base = BRepAlgoAPI_Cut(outer_box, inner_cavity).Shape()

    # 3. 创建顶部收窄台阶（Z=30mm到Z=33mm）
    # 基于Z=32.93mm分析：外边缘X: ±64, Y: ±55；内开口X: ±54, Y: ±45
    top_step_box = BRepPrimAPI_MakeBox(
        gp_Pnt(-64, -55, 30),
        gp_Pnt(64, 55, 33)
    ).Shape()

    # 顶部台阶的内部空腔
    top_inner_cavity = BRepPrimAPI_MakeBox(
        gp_Pnt(-54, -45, 30),
        gp_Pnt(54, 45, 33)
    ).Shape()

    top_step = BRepAlgoAPI_Cut(top_step_box, top_inner_cavity).Shape()

    # 组合底部和顶部
    base = BRepAlgoAPI_Fuse(base, top_step).Shape()

    # 4. 添加四个角的圆柱凸起
    # 基于精确测量：位置(±58.8, ±50.1)，直径8.5mm
    corner_positions = [
        (-58.8, -50.1),   # 左下角
        (58.8, -50.1),    # 右下角
        (-58.8, 50.1),    # 左上角
        (58.8, 50.1),     # 右上角
    ]

    cylinder_radius = 4.25  # 直径8.5mm (半径4.25mm)
    cylinder_height = 33

    for x, y in corner_positions:
        axis = gp_Ax2(gp_Pnt(x, y, 0), gp_Dir(0, 0, 1))
        cylinder = BRepPrimAPI_MakeCylinder(axis, cylinder_radius, cylinder_height).Shape()
        base = BRepAlgoAPI_Fuse(base, cylinder).Shape()

    return base


def create_panel_frame():
    """
    生成面板框架（带角部圆柱镂空孔）

    尺寸：135 × 120 × 2 mm
    位置：Z = 32.93 ~ 34.93 mm（位于底座顶部）
    角部圆柱孔：直径5mm（配合底座凸起）

    结构：
    - 主体面板（镂空前的基础面板）
    - 四个角的圆柱镂空（未在此函数实现，需要在组合时镂空）

    Returns:
        TopoDS_Shape: 面板框架的几何对象（未镂空）
    """
    # 创建面板主体：135×120×2mm
    # 注意：X偏移2.5mm，Y偏移2.5mm（比底座大5mm），Z从32.93mm开始
    panel = BRepPrimAPI_MakeBox(
        gp_Pnt(-67.5, -60, 32.93),   # 起点
        gp_Pnt(67.5, 60, 34.93)      # 终点
    ).Shape()

    return panel


def get_frame_dimensions():
    """
    获取框架尺寸信息（用于验证）

    Returns:
        dict: 包含底座和面板尺寸的字典
    """
    return {
        'base': {
            'length': 130,  # mm
            'width': 115,   # mm
            'height': 33,   # mm
        },
        'panel': {
            'length': 135,  # mm
            'width': 120,   # mm
            'height': 2,    # mm
        }
    }


if __name__ == "__main__":
    # 测试代码：验证框架生成
    print("测试固定框架生成...")

    base = create_base_frame()
    panel = create_panel_frame()

    print("✅ 底座框架生成成功：130×115×33 mm")
    print("✅ 面板框架生成成功：135×120×2 mm")

    dims = get_frame_dimensions()
    print(f"\n框架尺寸信息：")
    print(f"  底座：{dims['base']}")
    print(f"  面板：{dims['panel']}")
