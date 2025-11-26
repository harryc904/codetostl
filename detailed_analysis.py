#!/usr/bin/env python3
"""
超详细分析STL样例文件
重点分析：圆柱尺寸、镂空区域、图案位置
"""

import sys
import os
from OCC.Extend.DataExchange import read_stl_file
from OCC.Core.Bnd import Bnd_Box
from OCC.Core.BRepBndLib import brepbndlib
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_FACE, TopAbs_EDGE, TopAbs_VERTEX
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps
from OCC.Core.BRep import BRep_Tool
from OCC.Core.GeomAbs import GeomAbs_Cylinder
from OCC.Core.BRepAdaptor import BRepAdaptor_Surface
import math


def analyze_cylindrical_features(shape, name):
    """分析圆柱特征"""
    print(f"\n🔍 分析圆柱特征: {name}")

    cylinders = []
    exp = TopExp_Explorer(shape, TopAbs_FACE)

    while exp.More():
        face = exp.Current()
        surf = BRepAdaptor_Surface(face)

        if surf.GetType() == GeomAbs_Cylinder:
            # 获取圆柱参数
            cylinder = surf.Cylinder()
            axis = cylinder.Axis()
            location = axis.Location()
            direction = axis.Direction()
            radius = cylinder.Radius()

            cylinders.append({
                'center': (location.X(), location.Y(), location.Z()),
                'direction': (direction.X(), direction.Y(), direction.Z()),
                'radius': radius,
                'diameter': radius * 2
            })

        exp.Next()

    # 过滤并分组圆柱（按半径）
    radius_groups = {}
    for cyl in cylinders:
        r = round(cyl['radius'], 1)
        if r not in radius_groups:
            radius_groups[r] = []
        radius_groups[r].append(cyl)

    print(f"  找到 {len(cylinders)} 个圆柱面")
    print(f"  圆柱半径分组:")

    for radius, group in sorted(radius_groups.items()):
        print(f"\n    半径 {radius}mm (直径 {radius*2}mm): {len(group)}个")

        # 查找角部圆柱（Z方向）
        vertical_cyls = [c for c in group if abs(c['direction'][2]) > 0.9]
        if vertical_cyls:
            print(f"      垂直圆柱: {len(vertical_cyls)}个")
            for i, cyl in enumerate(vertical_cyls[:4]):  # 只显示前4个
                x, y, z = cyl['center']
                print(f"        位置{i+1}: X={x:.1f}, Y={y:.1f}, Z={z:.1f}")


def analyze_hollow_region(shape, name):
    """分析镂空区域"""
    print(f"\n🔍 分析镂空区域: {name}")

    # 获取边界框
    bbox = Bnd_Box()
    brepbndlib.Add(shape, bbox)
    xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()

    # 计算体积
    props = GProp_GProps()
    brepgprop.VolumeProperties(shape, props)
    volume = props.Mass()

    # 边界框体积
    bbox_volume = (xmax-xmin) * (ymax-ymin) * (zmax-zmin)

    # 分析体积占比
    volume_ratio = volume / bbox_volume if bbox_volume > 0 else 0

    print(f"  边界框: {xmax-xmin:.1f} × {ymax-ymin:.1f} × {zmax-zmin:.1f} mm")
    print(f"  实际体积: {volume:.1f} mm³")
    print(f"  边界框体积: {bbox_volume:.1f} mm³")
    print(f"  体积占比: {volume_ratio*100:.1f}%")
    print(f"  镂空程度: {(1-volume_ratio)*100:.1f}%")

    return volume_ratio


def analyze_z_layers(shape, name):
    """分析Z轴层级结构"""
    print(f"\n🔍 分析Z轴层级: {name}")

    # 收集所有顶点的Z坐标
    z_coords = set()
    exp = TopExp_Explorer(shape, TopAbs_VERTEX)

    while exp.More():
        vertex = exp.Current()
        pnt = BRep_Tool.Pnt(vertex)
        z_coords.add(round(pnt.Z(), 2))
        exp.Next()

    z_sorted = sorted(z_coords)

    print(f"  Z坐标层级数: {len(z_sorted)}")
    print(f"  最低Z: {z_sorted[0]:.2f} mm")
    print(f"  最高Z: {z_sorted[-1]:.2f} mm")

    # 查找主要层级（顶点数量较多的层）
    z_counts = {}
    exp = TopExp_Explorer(shape, TopAbs_VERTEX)

    while exp.More():
        vertex = exp.Current()
        pnt = BRep_Tool.Pnt(vertex)
        z = round(pnt.Z(), 2)
        z_counts[z] = z_counts.get(z, 0) + 1
        exp.Next()

    # 找出顶点最多的层级
    top_layers = sorted(z_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    print(f"\n  主要层级（按顶点数）:")
    for z, count in top_layers:
        print(f"    Z={z:.2f}mm: {count}个顶点")


def analyze_corner_region(shape, name):
    """分析角部区域"""
    print(f"\n🔍 分析角部区域: {name}")

    # 获取边界框
    bbox = Bnd_Box()
    brepbndlib.Add(shape, bbox)
    xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()

    # 定义四个角的预期位置
    corners = [
        (xmin, ymin, "左下"),
        (xmax, ymin, "右下"),
        (xmin, ymax, "左上"),
        (xmax, ymax, "右上")
    ]

    print(f"  四个角的预期位置:")
    for x, y, label in corners:
        print(f"    {label}: X={x:.1f}, Y={y:.1f}")

    # 在每个角附近查找顶点密集区域
    corner_tolerance = 10  # 10mm容差

    for x_corner, y_corner, label in corners:
        nearby_vertices = []
        exp = TopExp_Explorer(shape, TopAbs_VERTEX)

        while exp.More():
            vertex = exp.Current()
            pnt = BRep_Tool.Pnt(vertex)

            dist = math.sqrt((pnt.X()-x_corner)**2 + (pnt.Y()-y_corner)**2)
            if dist < corner_tolerance:
                nearby_vertices.append((pnt.X(), pnt.Y(), pnt.Z()))

            exp.Next()

        if nearby_vertices:
            # 计算这些顶点的中心
            avg_x = sum(v[0] for v in nearby_vertices) / len(nearby_vertices)
            avg_y = sum(v[1] for v in nearby_vertices) / len(nearby_vertices)
            print(f"    {label}角顶点中心: X={avg_x:.1f}, Y={avg_y:.1f} ({len(nearby_vertices)}个顶点)")


def main():
    """主函数"""
    print("\n" + "="*70)
    print("  STL样例文件超详细结构分析")
    print("="*70)

    samples = [
        ("stl_examples/乐高底座.stl", "乐高底座"),
        ("stl_examples/乐高面板.stl", "乐高面板"),
    ]

    for filepath, name in samples:
        if not os.path.exists(filepath):
            print(f"\n⚠️  文件不存在: {filepath}")
            continue

        try:
            print(f"\n\n{'='*70}")
            print(f"分析: {name}")
            print('='*70)

            shape = read_stl_file(filepath)

            # 1. 基础信息
            bbox = Bnd_Box()
            brepbndlib.Add(shape, bbox)
            xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()

            print(f"\n📐 基础尺寸:")
            print(f"  X: {xmin:.2f} ~ {xmax:.2f} mm (范围: {xmax-xmin:.2f} mm)")
            print(f"  Y: {ymin:.2f} ~ {ymax:.2f} mm (范围: {ymax-ymin:.2f} mm)")
            print(f"  Z: {zmin:.2f} ~ {zmax:.2f} mm (范围: {zmax-zmin:.2f} mm)")

            # 2. 圆柱特征分析
            analyze_cylindrical_features(shape, name)

            # 3. 镂空区域分析
            analyze_hollow_region(shape, name)

            # 4. Z轴层级分析
            analyze_z_layers(shape, name)

            # 5. 角部区域分析
            analyze_corner_region(shape, name)

        except Exception as e:
            print(f"\n❌ 分析失败: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "="*70)
    print("  分析完成")
    print("="*70)


if __name__ == "__main__":
    main()
