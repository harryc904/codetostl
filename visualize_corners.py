#!/usr/bin/env python3
"""
提取并可视化角部结构
通过切片分析来理解角部圆柱的尺寸
"""

import sys
import os
from OCC.Extend.DataExchange import read_stl_file
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_VERTEX
from OCC.Core.BRep import BRep_Tool
from collections import defaultdict
import math


def analyze_corners_by_slicing(shape, name, z_level):
    """通过切片分析角部结构"""
    print(f"\n{'='*60}")
    print(f"切片分析: {name} @ Z={z_level}mm")
    print('='*60)

    # 收集指定Z层的所有顶点
    vertices_at_z = []
    exp = TopExp_Explorer(shape, TopAbs_VERTEX)

    z_tolerance = 0.5  # Z坐标容差

    while exp.More():
        vertex = exp.Current()
        pnt = BRep_Tool.Pnt(vertex)

        if abs(pnt.Z() - z_level) < z_tolerance:
            vertices_at_z.append((pnt.X(), pnt.Y()))

        exp.Next()

    print(f"在Z={z_level}±{z_tolerance}mm处找到 {len(vertices_at_z)} 个顶点")

    if not vertices_at_z:
        return

    # 计算边界
    xs = [v[0] for v in vertices_at_z]
    ys = [v[1] for v in vertices_at_z]

    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)

    print(f"X范围: {xmin:.2f} ~ {xmax:.2f} (宽度: {xmax-xmin:.2f}mm)")
    print(f"Y范围: {ymin:.2f} ~ {ymax:.2f} (高度: {ymax-ymin:.2f}mm)")

    # 定义四个角的区域（从边界内缩10mm）
    corner_regions = [
        ("左下", xmin, xmin+15, ymin, ymin+15),
        ("右下", xmax-15, xmax, ymin, ymin+15),
        ("左上", xmin, xmin+15, ymax-15, ymax),
        ("右上", xmax-15, xmax, ymax-15, ymax),
    ]

    print(f"\n分析四个角部区域:")

    for label, x1, x2, y1, y2 in corner_regions:
        # 找到这个区域的所有顶点
        corner_verts = [(x, y) for x, y in vertices_at_z
                        if x1 <= x <= x2 and y1 <= y <= y2]

        if not corner_verts:
            print(f"  {label}: 无顶点")
            continue

        # 计算中心
        cx = sum(v[0] for v in corner_verts) / len(corner_verts)
        cy = sum(v[1] for v in corner_verts) / len(corner_verts)

        # 计算到中心的距离分布
        distances = [math.sqrt((v[0]-cx)**2 + (v[1]-cy)**2) for v in corner_verts]

        # 找出最常见的半径（可能是圆柱半径）
        distance_bins = defaultdict(int)
        for d in distances:
            bin_key = round(d, 0)  # 四舍五入到最近的整数
            distance_bins[bin_key] += 1

        # 找出最常见的半径
        if distance_bins:
            most_common_radius = max(distance_bins.items(), key=lambda x: x[1])[0]

            print(f"  {label}角:")
            print(f"    中心: ({cx:.1f}, {cy:.1f})")
            print(f"    顶点数: {len(corner_verts)}")
            print(f"    最常见半径: {most_common_radius:.1f}mm (直径: {most_common_radius*2:.1f}mm)")

            # 显示半径分布
            print(f"    半径分布:")
            for radius in sorted(distance_bins.keys())[:5]:
                count = distance_bins[radius]
                if count > 10:  # 只显示顶点数较多的
                    print(f"      {radius:.1f}mm: {count}个顶点")


def find_central_cavity(shape, name):
    """查找中央镂空区域"""
    print(f"\n{'='*60}")
    print(f"中央镂空区域分析: {name}")
    print('='*60)

    # 收集Z=0和Z=30附近的顶点（底座底部和顶部）
    bottom_verts = []
    top_verts = []

    exp = TopExp_Explorer(shape, TopAbs_VERTEX)

    while exp.More():
        vertex = exp.Current()
        pnt = BRep_Tool.Pnt(vertex)

        if abs(pnt.Z()) < 0.5:
            bottom_verts.append((pnt.X(), pnt.Y()))
        elif abs(pnt.Z() - 30) < 2:
            top_verts.append((pnt.X(), pnt.Y()))

        exp.Next()

    print(f"底部顶点数: {len(bottom_verts)}")
    print(f"顶部顶点数: {len(top_verts)}")

    # 分析底部顶点分布，找出内部镂空的边界
    if bottom_verts:
        xs = [v[0] for v in bottom_verts]
        ys = [v[1] for v in bottom_verts]

        # 统计X和Y的分布，找出间隙
        x_hist = defaultdict(int)
        y_hist = defaultdict(int)

        for x, y in bottom_verts:
            x_hist[round(x, 0)] += 1
            y_hist[round(y, 0)] += 1

        print(f"\nX坐标分布（底部）:")
        print(f"  外侧: X ≈ {min(xs):.1f} 和 X ≈ {max(xs):.1f}")

        # 找出X坐标的间隙（顶点数为0或很少的区域）
        x_range = range(int(min(xs)), int(max(xs))+1)
        low_density_x = [x for x in x_range if x_hist[x] < 10]

        if low_density_x:
            print(f"  镂空区域X: {min(low_density_x)} ~ {max(low_density_x)} (宽度: {max(low_density_x)-min(low_density_x)}mm)")

        print(f"\nY坐标分布（底部）:")
        print(f"  外侧: Y ≈ {min(ys):.1f} 和 Y ≈ {max(ys):.1f}")

        y_range = range(int(min(ys)), int(max(ys))+1)
        low_density_y = [y for y in y_range if y_hist[y] < 10]

        if low_density_y:
            print(f"  镂空区域Y: {min(low_density_y)} ~ {max(low_density_y)} (高度: {max(low_density_y)-min(low_density_y)}mm)")


def main():
    """主函数"""
    print("\n" + "="*70)
    print("  角部和镂空结构详细分析")
    print("="*70)

    # 分析底座
    filepath = "stl_examples/乐高底座.stl"
    if os.path.exists(filepath):
        shape = read_stl_file(filepath)

        # 分析底部切片（Z=0）
        analyze_corners_by_slicing(shape, "乐高底座-底部", 0.0)

        # 分析顶部切片（Z=32.93）
        analyze_corners_by_slicing(shape, "乐高底座-顶部", 32.93)

        # 查找中央镂空
        find_central_cavity(shape, "乐高底座")

    # 分析面板
    filepath = "stl_examples/乐高面板.stl"
    if os.path.exists(filepath):
        shape = read_stl_file(filepath)

        # 分析底部切片
        analyze_corners_by_slicing(shape, "乐高面板-底部", 32.92)

        # 分析顶部切片
        analyze_corners_by_slicing(shape, "乐高面板-顶部", 34.92)

    print("\n" + "="*70)
    print("  分析完成")
    print("="*70)


if __name__ == "__main__":
    main()
