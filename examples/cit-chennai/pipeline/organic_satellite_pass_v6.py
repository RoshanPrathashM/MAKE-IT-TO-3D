"""Satellite-driven organic foliage, avenue streetlamps, hedges, and campus micro-props
for CIT Chennai v6_clean_build.

Uses actual Esri World Imagery zoom-18 vegetation greenness (ExG = 2G - R - B)
to place instanced branching shade trees & royal palms EXACTLY where real trees exist,
strictly clear of all 51 building OBBs, all 11 road ribbons, SPT-GND turf, and the walkthrough spline!
"""
from __future__ import annotations

import math
import os
import random
from typing import Any

import numpy as np
import bpy

from .core_blueprint_v6 import s_rect, _obb_corners, _pt_seg_dist
from .geom_v6 import add_box, add_cylinder, place_tree
from .materials_v6 import make_pbr_mat

ESRI_JPG = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\05_blueprint\esri_satellite_cit.jpg"
# Same bounds as terrain_roads_v6.py Esri_Satellite_Plane
X0, X1 = -513.24, 529.53
Y0, Y1 = -453.97, 286.26


def _pt_in_obb(px: float, py: float, cx: float, cy: float, sx: float, sy: float, yaw_deg: float, pad: float = 0.0) -> bool:
    ang = math.radians(-yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    dx, dy = px - cx, py - cy
    lx = dx * ca - dy * sa
    ly = dx * sa + dy * ca
    return abs(lx) <= (sx * 0.5 + pad) and abs(ly) <= (sy * 0.5 + pad)


def _is_clear(px: float, py: float, bp: dict[str, Any], bld_pad: float = 3.5, road_pad: float = 2.8) -> bool:
    # Keep clear of all structures (keep Ground turf wide open!)
    for sid, st in bp["structures"].items():
        cx, cy, sx, sy, yaw = s_rect(st)
        pad = 2.0 if sid == "SPT-GND" else bld_pad
        if _pt_in_obb(px, py, cx, cy, sx, sy, yaw, pad=pad):
            return False
    # Keep clear of all roads
    for r in bp["roads"].values():
        pts = r["points_m"]
        hw = float(r["width_m"]) * 0.5 + road_pad
        for i in range(len(pts) - 1):
            if _pt_seg_dist(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) < hw:
                return False
    # Keep clear of walkthrough spline
    wps = bp["walkthrough_waypoints"]
    for i in range(len(wps) - 1):
        if _pt_seg_dist(px, py, wps[i][0], wps[i][1], wps[i + 1][0], wps[i + 1][1]) < 2.2:
            return False
    return True


def _add_streetlamp(name: str, x: float, y: float, m_pole, m_lamp) -> None:
    add_cylinder(f"{name}_Pole", x, y, 0.0, 0.06, 5.2, m_pole, col="Organic_Props", segs=8, r_top=0.04)
    add_box(f"{name}_Arm", x + 0.35, y, 5.15, 0.72, 0.08, 0.08, m_pole, col="Organic_Props")
    add_box(f"{name}_Lamp", x + 0.68, y, 5.06, 0.32, 0.18, 0.10, m_lamp, col="Organic_Props")


def apply_organic_satellite_pass(bp: dict[str, Any]) -> dict[str, int]:
    """Populate real satellite-detected tree groves, avenue streetlamps, hedges & benches."""
    stats = {"sat_trees": 0, "streetlamps": 0, "hedges": 0, "benches": 0}
    rng = random.Random(20261226)

    # 1. Sample Esri World Imagery greenness mask for real-world tree placement!
    if os.path.exists(ESRI_JPG):
        img = bpy.data.images.load(ESRI_JPG, check_existing=False)
        w, h = img.size[0], img.size[1]
        px_flat = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px_flat)
        bpy.data.images.remove(img)
        # Blender images are bottom-to-top (row 0 = Y0 south, row h-1 = Y1 north) and RGBA in [0..1]
        arr = px_flat.reshape((h, w, 4))[:, :, :3] * 255.0
        placed: list[tuple[float, float]] = []

        # Sample dense grid across campus & surrounding neighborhood
        step_m = 13.0
        for wy in np.arange(-390.0, 180.0, step_m):
            for wx in np.arange(-360.0, 380.0, step_m):
                jx = float(wx + rng.uniform(-4.0, 4.0))
                jy = float(wy + rng.uniform(-4.0, 4.0))
                # Map world (x,y) -> image pixel (px, py) with Blender bottom-up rows
                u = (jx - X0) / (X1 - X0)
                v = (jy - Y0) / (Y1 - Y0)
                if not (0.02 < u < 0.98 and 0.02 < v < 0.98):
                    continue
                px_i = int(u * (w - 1))
                py_i = int(v * (h - 1))
                patch = arr[max(0, py_i - 3):min(h, py_i + 4), max(0, px_i - 3):min(w, px_i + 4)]
                r, g, b = patch[:, :, 0].mean(), patch[:, :, 1].mean(), patch[:, :, 2].mean()
                exg = 2.0 * g - r - b
                # Real dark tropical foliage signature on Esri World Imagery (skip bright bare soil/roads)
                if exg < 14.0 or g < 45.0 or g > 185.0:
                    continue
                if not _is_clear(jx, jy, bp, bld_pad=3.8, road_pad=3.0):
                    continue
                # Enforce minimum spacing between organic trees so canopies read naturally
                if any(math.hypot(jx - ox, jy - oy) < 9.5 for ox, oy in placed):
                    continue
                kind = "palm" if rng.random() < 0.22 else "shade"
                scale = rng.uniform(0.82, 1.38)
                place_tree(kind, jx, jy, 0.0, scale=scale, rot_z=rng.uniform(0.0, 6.283), col="Foliage_Organic")
                placed.append((jx, jy))
                stats["sat_trees"] += 1
                if stats["sat_trees"] >= 210:
                    break
            if stats["sat_trees"] >= 210:
                break

    # 1b. Subtle Kundrathur outer neighborhood context blocks (strictly outside campus perimeter!)
    # (Ported idea from cit_campus_super.blend — grounds drone horizon vistas naturally!)
    ctx_mats = [
        make_pbr_mat("Ctx_WarmSand", (0.76, 0.68, 0.56, 1.0), rough=0.88),
        make_pbr_mat("Ctx_OffWhite", (0.82, 0.80, 0.76, 1.0), rough=0.86),
        make_pbr_mat("Ctx_DustyRose", (0.72, 0.56, 0.50, 1.0), rough=0.88),
        make_pbr_mat("Ctx_CoolGrey", (0.62, 0.64, 0.66, 1.0), rough=0.86),
    ]
    ctx_cnt = 0
    for wy in np.arange(-420.0, 230.0, 32.0):
        for wx in np.arange(-410.0, 420.0, 32.0):
            jx = float(wx + rng.uniform(-9.0, 9.0))
            jy = float(wy + rng.uniform(-9.0, 9.0))
            # Keep strictly OUTSIDE campus core bounding box & away from SH-113 highway corridor
            if (-256.0 < jx < 284.0) and (-362.0 < jy < 46.0):
                continue
            # Keep clear of the green lake NW of campus (approximate polygon)
            if jx < -120.0 and jy > -35.0:
                continue
            if not _is_clear(jx, jy, bp, bld_pad=14.0, road_pad=16.0):
                continue
            if rng.random() > 0.58:
                continue
            bw = rng.uniform(9.0, 18.0)
            bd = rng.uniform(8.0, 16.0)
            bh = rng.choice((3.4, 6.2, 6.8, 9.5))
            add_box(f"Ctx_House_{ctx_cnt}", jx, jy, 0.0, bw, bd, bh, ctx_mats[ctx_cnt % len(ctx_mats)], col="Outer_Context", rot_z=rng.uniform(-0.25, 0.25))
            ctx_cnt += 1
            if ctx_cnt >= 65:
                break
        if ctx_cnt >= 65:
            break
    stats["context_houses"] = ctx_cnt

    # 2. Avenue Street Lamps along main campus boulevards (offset cleanly outside road edges!)
    m_pole = make_pbr_mat("Lamp_Pole_Dark", (0.14, 0.16, 0.18, 1.0), rough=0.42, metal=0.82)
    m_lamp = make_pbr_mat("Lamp_Head_Glow", (1.0, 0.96, 0.84, 1.0), rough=0.25, emission=(1.0, 0.95, 0.80), em_strength=1.4)
    for rid in ("RD-MAIN", "RD-G1-M", "RD-NE-COURTS", "RD-WEST-EXIT"):
        r = bp["roads"].get(rid)
        if not r:
            continue
        pts = r["points_m"]
        off = float(r["width_m"]) * 0.5 + 1.85
        li = 0
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy)
            if L < 12.0:
                continue
            nx, ny = -dy / L, dx / L
            n_lamps = max(1, int(L / 22.0))
            for k in range(n_lamps):
                t = (k + 0.5) / n_lamps
                lx = ax + dx * t + nx * off
                ly = ay + dy * t + ny * off
                if _is_clear(lx, ly, bp, bld_pad=1.6, road_pad=1.0):
                    _add_streetlamp(f"Lamp_{rid}_{li}", lx, ly, m_pole, m_lamp)
                    stats["streetlamps"] += 1
                    li += 1

    # 3. Trimmed Boulevard Shrub Hedges flanking Main Gate -> Fountain avenue
    m_hdg = make_pbr_mat("Boulevard_Hedge_Green", (0.10, 0.30, 0.08, 1.0), rough=0.82, noise_scale=8.0, noise_amt=0.20)
    for idx_h, hy in enumerate((-18.0, -28.0, -38.0, -48.0, -56.0)):
        add_box(f"Blvd_Hedge_E_{idx_h}", 9.6, hy, 0.0, 0.85, 6.2, 0.72, m_hdg, col="Organic_Props")
        stats["hedges"] += 1

    # 4. Walkway Benches & Trash Bins along Fountain Plaza & Ground Avenue
    m_wood = make_pbr_mat("Campus_Bench_Wood", (0.46, 0.28, 0.14, 1.0), rough=0.58)
    m_bin = make_pbr_mat("Campus_Bin_Green", (0.08, 0.52, 0.22, 1.0), rough=0.42)
    bench_locs = [
        (16.0, -64.5, 0.0), (26.0, -67.5, 0.0), (42.0, -67.8, 0.0),
        (60.0, -68.2, 0.0), (96.0, -68.0, 0.0), (118.0, -68.2, 0.0),
    ]
    for bi, (bx, by, rot) in enumerate(bench_locs):
        add_box(f"Walk_Bench_Top_{bi}", bx, by, 0.44, 1.8, 0.52, 0.08, m_wood, col="Organic_Props", rot_z=rot)
        add_box(f"Walk_Bench_Leg_{bi}", bx, by, 0.0, 1.45, 0.40, 0.44, m_pole, col="Organic_Props", rot_z=rot)
        add_cylinder(f"Walk_Bin_{bi}", bx + 1.35, by, 0.0, 0.20, 0.74, m_bin, col="Organic_Props", segs=10)
        stats["benches"] += 1

    print("ORGANIC SATELLITE PASS:", stats)
    return stats
