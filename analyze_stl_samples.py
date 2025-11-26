#!/usr/bin/env python3
"""
分析STL样本文件，识别固定框架和图案区域
"""

import numpy as np
import trimesh
import os

def analyze_stl_structure(stl_path):
    """分析单个STL文件的结构"""
    mesh = trimesh.load(stl_path)

    # 基础信息
    bounds = mesh.bounds
    dims = bounds[1] - bounds[0]

    print(f"\n{'='*60}")
    print(f"文件: {os.path.basename(stl_path)}")
    print(f"{'='*60}")
    print(f"边界框:")
    print(f"  最小点: ({bounds[0][0]:.2f}, {bounds[0][1]:.2f}, {bounds[0][2]:.2f})")
    print(f"  最大点: ({bounds[1][0]:.2f}, {bounds[1][1]:.2f}, {bounds[1][2]:.2f})")
    print(f"  尺寸: {dims[0]:.2f} × {dims[1]:.2f} × {dims[2]:.2f} mm")
    print(f"\n三角形面数: {len(mesh.faces):,}")
    print(f"顶点数: {len(mesh.vertices):,}")

    # Z轴分层分析（识别框架层和图案层）
    z_coords = mesh.vertices[:, 2]
    z_min, z_max = z_coords.min(), z_coords.max()

    print(f"\nZ轴分层分析:")
    print(f"  Z范围: {z_min:.2f} ~ {z_max:.2f} mm")

    # 分析Z轴不同层的顶点分布
    z_layers = []
    for z_threshold in [z_min + 0.1, z_min + 1.0, z_min + 2.0, z_max - 1.0]:
        if z_min <= z_threshold <= z_max:
            count = np.sum(np.abs(z_coords - z_threshold) < 0.5)
            if count > 0:
                z_layers.append((z_threshold, count))

    print(f"  主要层级:")
    for z, count in z_layers:
        print(f"    Z≈{z:.2f}mm: {count:,} 顶点")

    # XY平面区域分析（识别中心图案区域）
    x_coords = mesh.vertices[:, 0]
    y_coords = mesh.vertices[:, 1]

    # 假设外围20%是框架，中间60%是图案区域
    x_range = dims[0]
    y_range = dims[1]

    x_center_min = bounds[0][0] + 0.2 * x_range
    x_center_max = bounds[1][0] - 0.2 * x_range
    y_center_min = bounds[0][1] + 0.2 * y_range
    y_center_max = bounds[1][1] - 0.2 * y_range

    # 统计中心区域的顶点
    center_mask = (x_coords >= x_center_min) & (x_coords <= x_center_max) & \
                  (y_coords >= y_center_min) & (y_coords <= y_center_max)

    center_vertices = np.sum(center_mask)
    center_ratio = center_vertices / len(mesh.vertices) * 100

    print(f"\n中心区域分析（估算图案区域）:")
    print(f"  假设图案区域: {x_center_max-x_center_min:.1f} × {y_center_max-y_center_min:.1f} mm")
    print(f"  中心顶点数: {center_vertices:,} ({center_ratio:.1f}%)")
    print(f"  边缘顶点数: {len(mesh.vertices)-center_vertices:,} ({100-center_ratio:.1f}%)")

    # 表面粗糙度分析（图案区域应该更复杂）
    print(f"\n几何复杂度:")
    print(f"  平均三角形面积: {mesh.area / len(mesh.faces):.3f} mm²")
    print(f"  总表面积: {mesh.area:.1f} mm²")
    print(f"  体积: {mesh.volume:.1f} mm³")

    return {
        'dims': dims,
        'bounds': bounds,
        'faces': len(mesh.faces),
        'vertices': len(mesh.vertices),
        'center_ratio': center_ratio
    }

def compare_samples():
    """比较两组样本，识别共同框架"""

    samples = [
        'stl_examples/乐高底座.stl',
        'stl_examples/乐高面板.stl',
        'stl_examples/卡皮巴拉底座.stl',
        'stl_examples/卡皮巴拉面板.stl'
    ]

    results = {}
    for stl_path in samples:
        if os.path.exists(stl_path):
            results[os.path.basename(stl_path)] = analyze_stl_structure(stl_path)

    # 对比分析
    print(f"\n{'='*60}")
    print("对比总结")
    print(f"{'='*60}")

    base_files = [k for k in results.keys() if '底座' in k]
    panel_files = [k for k in results.keys() if '面板' in k]

    if len(base_files) >= 2:
        print("\n底座尺寸对比:")
        for name in base_files:
            dims = results[name]['dims']
            print(f"  {name}: {dims[0]:.2f} × {dims[1]:.2f} × {dims[2]:.2f} mm")

    if len(panel_files) >= 2:
        print("\n面板尺寸对比:")
        for name in panel_files:
            dims = results[name]['dims']
            print(f"  {name}: {dims[0]:.2f} × {dims[1]:.2f} × {dims[2]:.2f} mm")

    print("\n图案复杂度对比（中心区域顶点占比）:")
    for name, data in results.items():
        print(f"  {name}: {data['center_ratio']:.1f}%")

    print("\n结论:")
    print("  ✓ 框架尺寸是否一致: ", end="")
    base_dims_same = len(set([tuple(results[k]['dims']) for k in base_files])) == 1 if base_files else False
    panel_dims_same = len(set([tuple(results[k]['dims']) for k in panel_files])) == 1 if panel_files else False

    if base_dims_same and panel_dims_same:
        print("是（底座和面板分别一致）")
        print("  ✓ 固定框架设计可行")
    else:
        print("否（需要进一步确认）")

if __name__ == "__main__":
    compare_samples()
