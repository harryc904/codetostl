#!/usr/bin/env python3
"""
详细分析STL样例文件的几何结构
特别关注：角部圆柱、镂空图案的结构
"""

import sys
import os
from OCC.Extend.DataExchange import read_stl_file
from OCC.Core.Bnd import Bnd_Box
from OCC.Core.BRepBndLib import brepbndlib
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_VERTEX
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps
from OCC.Core.BRep import BRep_Tool

def analyze_stl(filepath):
    """详细分析STL文件"""
    print(f"\n{'='*60}")
    print(f"分析文件: {os.path.basename(filepath)}")
    print('='*60)

    # 读取STL
    shape = read_stl_file(filepath)

    # 1. 边界框分析
    bbox = Bnd_Box()
    brepbndlib.Add(shape, bbox)
    xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()

    print(f"\n📐 边界框尺寸:")
    print(f"  X: {xmin:.2f} ~ {xmax:.2f} mm (长度: {xmax-xmin:.2f} mm)")
    print(f"  Y: {ymin:.2f} ~ {ymax:.2f} mm (宽度: {ymax-ymin:.2f} mm)")
    print(f"  Z: {zmin:.2f} ~ {zmax:.2f} mm (高度: {zmax-zmin:.2f} mm)")

    # 2. 拓扑统计
    exp_solid = TopExp_Explorer(shape, TopAbs_SOLID)
    solid_count = 0
    while exp_solid.More():
        solid_count += 1
        exp_solid.Next()

    exp_face = TopExp_Explorer(shape, TopAbs_FACE)
    face_count = 0
    while exp_face.More():
        face_count += 1
        exp_face.Next()

    print(f"\n🔢 拓扑统计:")
    print(f"  实体数: {solid_count}")
    print(f"  面数: {face_count}")

    # 3. 体积和质心
    props = GProp_GProps()
    brepgprop.VolumeProperties(shape, props)
    volume = props.Mass()
    center = props.CentreOfMass()

    print(f"\n📊 几何属性:")
    print(f"  体积: {volume:.2f} mm³")
    print(f"  质心: ({center.X():.2f}, {center.Y():.2f}, {center.Z():.2f})")

    # 4. 分析Z轴变化（检测是否有穿孔/镂空）
    print(f"\n🔍 结构分析:")

    # 检查是否是实心体
    bbox_volume = (xmax-xmin) * (ymax-ymin) * (zmax-zmin)
    volume_ratio = volume / bbox_volume if bbox_volume > 0 else 0

    print(f"  边界框体积: {bbox_volume:.2f} mm³")
    print(f"  实际体积占比: {volume_ratio*100:.1f}%")

    if volume_ratio < 0.7:
        print(f"  ✅ 检测到镂空结构（体积占比 < 70%）")
    else:
        print(f"  ⚠️  可能是实心或接近实心")

    # 5. 检测角部特征（通过顶点分布）
    print(f"\n🎯 角部特征检测:")

    # 收集所有顶点
    vertices_z = {}  # 按Z值分组顶点
    exp_vertex = TopExp_Explorer(shape, TopAbs_VERTEX)
    while exp_vertex.More():
        vertex = exp_vertex.Current()
        pnt = BRep_Tool.Pnt(vertex)
        z = round(pnt.Z(), 1)
        if z not in vertices_z:
            vertices_z[z] = []
        vertices_z[z].append((pnt.X(), pnt.Y()))
        exp_vertex.Next()

    # 分析顶部和底部的顶点分布
    z_levels = sorted(vertices_z.keys())
    if len(z_levels) >= 2:
        print(f"  Z层级数量: {len(z_levels)}")
        print(f"  底部Z: {z_levels[0]:.1f} mm")
        print(f"  顶部Z: {z_levels[-1]:.1f} mm")

        # 检查是否有角部圆柱特征
        # 查找接近4个角的顶点集群
        corners_expected = [
            (xmin, ymin), (xmax, ymin),
            (xmin, ymax), (xmax, ymax)
        ]

        for z in [z_levels[0], z_levels[-1]]:
            vertices_at_z = vertices_z[z]
            corner_matches = 0
            for corner in corners_expected:
                # 检查是否有顶点接近这个角
                for v in vertices_at_z:
                    dist = ((v[0]-corner[0])**2 + (v[1]-corner[1])**2)**0.5
                    if dist < 10:  # 10mm容差
                        corner_matches += 1
                        break

            if corner_matches >= 3:
                print(f"  Z={z:.1f}mm: 检测到{corner_matches}个角部特征")

    return shape


def main():
    """主函数"""
    samples = [
        "stl_examples/乐高底座.stl",
        "stl_examples/乐高面板.stl",
        "stl_examples/卡皮巴拉底座.stl",
        "stl_examples/卡皮巴拉面板.stl"
    ]

    print("\n" + "="*60)
    print("  STL样例文件详细结构分析")
    print("="*60)

    for sample in samples:
        if os.path.exists(sample):
            try:
                analyze_stl(sample)
            except Exception as e:
                print(f"\n❌ 分析失败: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"\n⚠️  文件不存在: {sample}")

    print("\n" + "="*60)
    print("  分析完成")
    print("="*60)


if __name__ == "__main__":
    main()
