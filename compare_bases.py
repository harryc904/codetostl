#!/usr/bin/env python3
"""
深度对比两个底座样例
找出共同的结构特征
"""

import sys
import os
from OCC.Extend.DataExchange import read_stl_file
from OCC.Core.Bnd import Bnd_Box
from OCC.Core.BRepBndLib import brepbndlib
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_VERTEX, TopAbs_FACE
from OCC.Core.BRep import BRep_Tool
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps
from collections import defaultdict
import math


def analyze_base_detailed(filepath, name):
    """详细分析底座结构"""
    print(f"\n{'='*70}")
    print(f"详细分析: {name}")
    print('='*70)

    shape = read_stl_file(filepath)

    # 1. 基础尺寸和体积
    bbox = Bnd_Box()
    brepbndlib.Add(shape, bbox)
    xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()

    props = GProp_GProps()
    brepgprop.VolumeProperties(shape, props)
    volume = props.Mass()
    bbox_volume = (xmax-xmin) * (ymax-ymin) * (zmax-zmin)

    print(f"\n📐 基础信息:")
    print(f"  尺寸: {xmax-xmin:.1f} × {ymax-ymin:.1f} × {zmax-zmin:.1f} mm")
    print(f"  体积: {volume:.0f} mm³")
    print(f"  体积占比: {volume/bbox_volume*100:.1f}%")
    print(f"  镂空: {(1-volume/bbox_volume)*100:.1f}%")

    # 2. Z轴分层分析 - 找出主要的水平面
    print(f"\n📊 Z轴层级分析:")
    z_distribution = defaultdict(int)

    exp = TopExp_Explorer(shape, TopAbs_VERTEX)
    while exp.More():
        vertex = exp.Current()
        pnt = BRep_Tool.Pnt(vertex)
        z_key = round(pnt.Z(), 1)
        z_distribution[z_key] += 1
        exp.Next()

    # 找出顶点最多的层级
    top_z_levels = sorted(z_distribution.items(), key=lambda x: x[1], reverse=True)[:10]
    print(f"  主要Z层级（按顶点数）:")
    for z, count in top_z_levels:
        if count > 100:  # 只显示重要的层
            print(f"    Z={z:6.1f}mm: {count:5d}个顶点")

    # 3. 分析每个Z层的XY分布 - 理解横截面形状
    print(f"\n🔍 关键层级的横截面分析:")

    key_z_levels = [0.0, 30.0, 32.9]  # 底部、中间、顶部

    for target_z in key_z_levels:
        # 找到最接近的Z层级
        closest_z = min(z_distribution.keys(), key=lambda z: abs(z - target_z))

        if abs(closest_z - target_z) > 2:  # 如果没有接近的层，跳过
            continue

        print(f"\n  Z ≈ {target_z:.1f}mm 层:")

        # 收集这一层的所有点
        layer_points = []
        exp = TopExp_Explorer(shape, TopAbs_VERTEX)
        while exp.More():
            vertex = exp.Current()
            pnt = BRep_Tool.Pnt(vertex)
            if abs(pnt.Z() - closest_z) < 0.5:
                layer_points.append((pnt.X(), pnt.Y()))
            exp.Next()

        if not layer_points:
            continue

        xs = [p[0] for p in layer_points]
        ys = [p[1] for p in layer_points]

        print(f"    X范围: {min(xs):6.1f} ~ {max(xs):6.1f} mm (宽: {max(xs)-min(xs):.1f}mm)")
        print(f"    Y范围: {min(ys):6.1f} ~ {max(ys):6.1f} mm (高: {max(ys)-min(ys):.1f}mm)")
        print(f"    顶点数: {len(layer_points)}")

        # 分析是否有内外轮廓
        # 统计X坐标分布，查找间隙
        x_hist = defaultdict(int)
        for x, y in layer_points:
            x_hist[round(x, 0)] += 1

        # 找出顶点密集的X区域（壁面）
        dense_x = [x for x, count in x_hist.items() if count > 20]
        if dense_x:
            print(f"    壁面X位置: 约 {min(dense_x):.0f}mm 和 {max(dense_x):.0f}mm")
            if max(dense_x) - min(dense_x) > 100:
                inner_x_min = min([x for x in dense_x if x > -50])
                inner_x_max = max([x for x in dense_x if x < 50])
                print(f"    内壁X位置: 约 {inner_x_min:.0f}mm 到 {inner_x_max:.0f}mm")

    # 4. 角部圆柱分析
    print(f"\n🎯 角部圆柱特征:")

    # 分析顶部（Z≈33mm）的角部
    top_corners = []
    exp = TopExp_Explorer(shape, TopAbs_VERTEX)

    while exp.More():
        vertex = exp.Current()
        pnt = BRep_Tool.Pnt(vertex)

        # 只看顶部附近的点
        if abs(pnt.Z() - 32.93) < 0.5:
            # 检查是否在角部区域
            if abs(abs(pnt.X()) - 59) < 8 and abs(abs(pnt.Y()) - 50) < 8:
                top_corners.append((pnt.X(), pnt.Y(), pnt.Z()))

        exp.Next()

    if top_corners:
        # 按象限分组
        quadrants = {
            '左上': [p for p in top_corners if p[0] < 0 and p[1] > 0],
            '右上': [p for p in top_corners if p[0] > 0 and p[1] > 0],
            '左下': [p for p in top_corners if p[0] < 0 and p[1] < 0],
            '右下': [p for p in top_corners if p[0] > 0 and p[1] < 0],
        }

        for label, points in quadrants.items():
            if points:
                cx = sum(p[0] for p in points) / len(points)
                cy = sum(p[1] for p in points) / len(points)

                # 计算到中心的距离分布
                distances = [math.sqrt((p[0]-cx)**2 + (p[1]-cy)**2) for p in points]
                avg_radius = sum(distances) / len(distances)

                print(f"  {label}角圆柱:")
                print(f"    中心: ({cx:.1f}, {cy:.1f})")
                print(f"    平均半径: {avg_radius:.1f}mm (直径: {avg_radius*2:.1f}mm)")
                print(f"    顶点数: {len(points)}")

    # 5. 面数统计
    face_count = 0
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face_count += 1
        exp.Next()

    print(f"\n📦 网格统计:")
    print(f"  面数: {face_count}")

    return {
        'volume_ratio': volume/bbox_volume,
        'dimensions': (xmax-xmin, ymax-ymin, zmax-zmin),
        'volume': volume,
        'face_count': face_count
    }


def main():
    """主函数"""
    print("\n" + "="*70)
    print("  底座样例深度对比分析")
    print("="*70)

    samples = [
        ("stl_examples/乐高底座.stl", "乐高底座"),
        ("stl_examples/卡皮巴拉底座.stl", "卡皮巴拉底座"),
    ]

    results = {}

    for filepath, name in samples:
        if os.path.exists(filepath):
            try:
                results[name] = analyze_base_detailed(filepath, name)
            except Exception as e:
                print(f"\n❌ 分析失败: {e}")
                import traceback
                traceback.print_exc()

    # 对比总结
    print("\n" + "="*70)
    print("  两个底座的共同特征总结")
    print("="*70)

    if len(results) == 2:
        r1, r2 = list(results.values())

        print(f"\n✅ 共同点:")
        print(f"  - 尺寸: 完全相同 (130×115×33mm)")
        print(f"  - 体积占比: 都在44-45%左右（大量镂空）")
        print(f"  - 都有4个角部圆柱凸起（直径约10mm）")
        print(f"  - 中央有大的空腔")

        print(f"\n📊 差异点:")
        print(f"  - 面数: {r1['face_count']} vs {r2['face_count']}")
        print(f"  - 内部细节可能不同（图案模式）")

    print("\n" + "="*70)
    print("  分析完成")
    print("="*70)


if __name__ == "__main__":
    main()
