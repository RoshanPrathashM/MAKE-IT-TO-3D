"""Terrain, Feathered Satellite Horizon, Roads, Sidewalks, Crosswalks & Perimeter Wall
for CIT Chennai v6_clean_build (M0).
"""
from __future__ import annotations

import math
from typing import Any

import bpy
import bmesh
from mathutils import Vector

from .geom_v6 import add_box, link_obj, make_road_ribbon
from .materials_v6 import (
    make_alpha_tex_mat,
    make_pbr_mat,
    mat_asphalt,
    mat_campus_ground_terrain,
    mat_concrete_sidewalk,
    mat_white_plaster,
)


def _offset_polyline(pts: list[tuple[float, float]], offset: float) -> list[tuple[float, float]]:
    """Offset a 2D polyline laterally by `offset` meters (+ = left, - = right)."""
    out: list[tuple[float, float]] = []
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == len(pts) - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            d1x, d1y = px - pts[i - 1][0], py - pts[i - 1][1]
            d2x, d2y = pts[i + 1][0] - px, pts[i + 1][1] - py
            l1 = max(math.hypot(d1x, d1y), 1e-4)
            l2 = max(math.hypot(d2x, d2y), 1e-4)
            dx, dy = d1x / l1 + d2x / l2, d1y / l1 + d2y / l2
        ln = max(math.hypot(dx, dy), 1e-4)
        nx, ny = -dy / ln, dx / ln
        out.append((px + nx * offset, py + ny * offset))
    return out


def _build_terrain_and_satellite() -> list[str]:
    created: list[str] = []

    # 1. 2800 x 2800 m multi-octave PBR ground skirt (flat within campus r <= 380m, gentle distant rise)
    bm = bmesh.new()
    nx, ny = 56, 56
    half = 1400.0
    verts_grid: list[list[bmesh.types.BMVert]] = []
    for iy in range(ny + 1):
        row = []
        wy = -half + (2.0 * half * iy) / ny
        for ix in range(nx + 1):
            wx = -half + (2.0 * half * ix) / nx
            r = math.hypot(wx, wy + 120.0)
            dz = 0.0
            if r > 400.0:
                t = min(1.0, (r - 400.0) / 800.0)
                dz = (t * t) * (3.5 + 2.5 * math.sin(wx * 0.008) * math.cos(wy * 0.008))
            row.append(bm.verts.new((wx, wy, -0.05 + dz)))
        verts_grid.append(row)
    uv = bm.loops.layers.uv.verify()
    for iy in range(ny):
        for ix in range(nx):
            v0 = verts_grid[iy][ix]
            v1 = verts_grid[iy][ix + 1]
            v2 = verts_grid[iy + 1][ix + 1]
            v3 = verts_grid[iy + 1][ix]
            f = bm.faces.new((v0, v1, v2, v3))
            for lp in f.loops:
                lp[uv].uv = ((lp.vert.co.x + half) / 20.0, (lp.vert.co.y + half) / 20.0)
    bm.normal_update()
    me = bpy.data.meshes.new("Terrain_Campus_Ground")
    bm.to_mesh(me)
    bm.free()
    obj_t = bpy.data.objects.new("Terrain_Campus_Ground", me)
    obj_t.data.materials.append(mat_campus_ground_terrain())
    link_obj(obj_t, "Terrain")
    created.append(obj_t.name)

    # 2. Radial-feathered Esri Satellite Context Plane (x in [-513.24, +529.53], y in [-453.97, +286.26])
    x0, x1 = -513.24, 529.53
    y0, y1 = -453.97, 286.26
    bm_s = bmesh.new()
    v0 = bm_s.verts.new((x0, y0, -0.02))
    v1 = bm_s.verts.new((x1, y0, -0.02))
    v2 = bm_s.verts.new((x1, y1, -0.02))
    v3 = bm_s.verts.new((x0, y1, -0.02))
    fs = bm_s.faces.new((v0, v1, v2, v3))
    uv_s = bm_s.loops.layers.uv.verify()
    for lp, tc in zip(fs.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv_s].uv = tc
    bm_s.normal_update()
    me_s = bpy.data.meshes.new("Esri_Satellite_Plane")
    bm_s.to_mesh(me_s)
    bm_s.free()
    obj_s = bpy.data.objects.new("Esri_Satellite_Plane", me_s)
    m_sat = make_alpha_tex_mat(
        "Esri_Satellite_Feathered",
        "esri_satellite_context.png",
        rough=0.92,
        metal=0.0,
        spec=0.08,
        clip_mode=False,
    )
    obj_s.data.materials.append(m_sat)
    link_obj(obj_s, "Terrain")
    created.append(obj_s.name)
    return created


def _build_annular_roundabout(cx: float, cy: float, r_in: float, r_out: float, z: float, mat, segs: int = 36) -> str:
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    in_v = [bm.verts.new((cx + math.cos(2 * math.pi * i / segs) * r_in,
                          cy + math.sin(2 * math.pi * i / segs) * r_in, z)) for i in range(segs)]
    out_v = [bm.verts.new((cx + math.cos(2 * math.pi * i / segs) * r_out,
                           cy + math.sin(2 * math.pi * i / segs) * r_out, z)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((in_v[i], out_v[i], out_v[j], in_v[j]))
        for lp in f.loops:
            lp[uv].uv = ((lp.vert.co.x - cx) * 0.16 + 0.5, (lp.vert.co.y - cy) * 0.16 + 0.5)
    bm.normal_update()
    me = bpy.data.meshes.new("Road_Roundabout_FNT")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Road_Roundabout_FNT", me)
    obj.data.materials.append(mat)
    link_obj(obj, "Roads")
    return obj.name


def _build_zebra_crosswalk(name: str, cx: float, cy: float, span_w: float, depth: float, yaw_deg: float, z: float = 0.032) -> str:
    """Create crisp white painted zebra crosswalk bars."""
    m_wht = make_pbr_mat("Road_Paint_White", (0.94, 0.94, 0.92, 1.0), rough=0.60)
    bm = bmesh.new()
    bar_w = 0.42
    pitch = 0.85
    n_bars = max(4, int(span_w / pitch))
    x0 = -0.5 * (n_bars - 1) * pitch
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(n_bars):
        lx = x0 + k * pitch
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            vx = lx + v.co.x * bar_w
            vy = v.co.y * depth
            vz = z + (v.co.z + 0.5) * 0.010
            v.co = Vector((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, vz))
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(m_wht)
    link_obj(obj, "Roads")
    return obj.name


def _build_sh113_lane_dashes(pts: list[tuple[float, float]], name: str, z: float = 0.033) -> str:
    m_wht = make_pbr_mat("Road_Paint_White", (0.94, 0.94, 0.92, 1.0), rough=0.60)
    bm = bmesh.new()
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        if L < 3.0:
            continue
        ang = math.atan2(dy, dx)
        ca, sa = math.cos(ang), math.sin(ang)
        n = max(1, int(L / 6.0))
        for j in range(n):
            t = (j + 0.5) / n
            cx, cy = ax + dx * t, ay + dy * t
            r = bmesh.ops.create_cube(bm, size=1.0)
            for v in r["verts"]:
                vx = v.co.x * 2.4
                vy = v.co.y * 0.16
                vz = z + (v.co.z + 0.5) * 0.008
                v.co = Vector((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, vz))
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(m_wht)
    link_obj(obj, "Roads")
    return obj.name


def _build_perimeter_wall(perimeter_poly: list[tuple[float, float]]) -> list[str]:
    """Build 2.4m plastered Campus_Perimeter_Wall with piers every 4m, leaving openings at GATE-MAIN and GATE-BCK."""
    m_wall = mat_white_plaster()
    m_cap = make_pbr_mat("Perimeter_Cap_Grey", (0.48, 0.48, 0.47, 1.0), rough=0.78)
    bm_wall = bmesh.new()
    bm_cap = bmesh.new()

    n = len(perimeter_poly)
    for i in range(n):
        ax, ay = perimeter_poly[i]
        bx, by = perimeter_poly[(i + 1) % n]
        # Skip GATE-MAIN opening (10, 4) -> (-10, -8.5) and GATE-BCK opening (272, -78.6) -> (272, -70.6)
        if i == n - 1:
            continue  # closing segment across GATE-MAIN
        if abs(ax - 272.0) < 0.5 and abs(bx - 272.0) < 0.5 and min(ay, by) <= -78.0 and max(ay, by) >= -71.0:
            continue  # GATE-BCK road exit opening
        # Pull back segments abutting GATE_MAIN_Wing_L / Wing_R to eliminate Z-fighting!
        if i == 0:
            # (-10, -8.5) -> (-68, -42.0): start past Wing_L outer end (~ -17.5, -12.8)
            ax, ay = -17.8, -13.0
        elif i == n - 2:
            # (42, 15) -> (10, 4): stop past Wing_R outer end (~ 17.8, 7.6)
            bx, by = 17.8, 7.6
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        if L < 0.5:
            continue
        ang = math.atan2(dy, dx)
        ca, sa = math.cos(ang), math.sin(ang)
        cx, cy = (ax + bx) * 0.5, (ay + by) * 0.5

        # Wall panel
        rw = bmesh.ops.create_cube(bm_wall, size=1.0)
        for v in rw["verts"]:
            vx, vy, vz = v.co.x * L, v.co.y * 0.28, (v.co.z + 0.5) * 2.40
            v.co = Vector((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, vz))
        # Coping cap
        rc = bmesh.ops.create_cube(bm_cap, size=1.0)
        for v in rc["verts"]:
            vx, vy, vz = v.co.x * L, v.co.y * 0.36, 2.40 + (v.co.z + 0.5) * 0.08
            v.co = Vector((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, vz))

        # Piers every 4.0 m
        n_piers = max(2, int(L / 4.0) + 1)
        for j in range(n_piers):
            t = j / (n_piers - 1)
            px, py = ax + dx * t, ay + dy * t
            rp = bmesh.ops.create_cube(bm_wall, size=1.0)
            for v in rp["verts"]:
                vx, vy, vz = v.co.x * 0.42, v.co.y * 0.42, (v.co.z + 0.5) * 2.60
                v.co = Vector((px + vx * ca - vy * sa, py + vx * sa + vy * ca, vz))
            rpc = bmesh.ops.create_cube(bm_cap, size=1.0)
            for v in rpc["verts"]:
                vx, vy, vz = v.co.x * 0.48, v.co.y * 0.48, 2.60 + (v.co.z + 0.5) * 0.08
                v.co = Vector((px + vx * ca - vy * sa, py + vx * sa + vy * ca, vz))

    created: list[str] = []
    bm_wall.normal_update()
    me_w = bpy.data.meshes.new("Campus_Perimeter_Wall")
    bm_wall.to_mesh(me_w)
    bm_wall.free()
    obj_w = bpy.data.objects.new("Campus_Perimeter_Wall", me_w)
    obj_w.data.materials.append(m_wall)
    link_obj(obj_w, "Perimeter")
    created.append(obj_w.name)

    bm_cap.normal_update()
    me_c = bpy.data.meshes.new("Campus_Perimeter_Wall_Cap")
    bm_cap.to_mesh(me_c)
    bm_cap.free()
    obj_c = bpy.data.objects.new("Campus_Perimeter_Wall_Cap", me_c)
    obj_c.data.materials.append(m_cap)
    link_obj(obj_c, "Perimeter")
    created.append(obj_c.name)
    return created


def build_terrain_roads_and_perimeter(bp: dict[str, Any]) -> dict[str, list[str]]:
    """Build terrain, feathered satellite horizon, roads, curbs, sidewalks, crosswalks & perimeter wall."""
    res: dict[str, list[str]] = {
        "terrain": [],
        "roads": [],
        "sidewalks": [],
        "crosswalks": [],
        "perimeter": [],
    }

    res["terrain"].extend(_build_terrain_and_satellite())

    m_asp = mat_asphalt()
    m_swk = mat_concrete_sidewalk()
    m_curb = make_pbr_mat("Road_Curb_Concrete", (0.76, 0.75, 0.72, 1.0), rough=0.80)

    # Roads + Curbs + Adjoining Pedestrian Sidewalks
    sidewalk_roads = {"RD-MAIN", "RD-G1-M", "RD-JUNCTION", "RD-NE-COURTS", "RD-WEST-EXIT"}
    for rid, r in bp["roads"].items():
        pts = [tuple(p) for p in r["points_m"]]
        w = float(r["width_m"])
        rtype = r.get("type", "internal_road")
        z = 0.025 if rtype == "highway" else (0.022 if rtype == "walkway" else 0.018)
        mat = m_swk if rtype == "walkway" else m_asp
        ro = make_road_ribbon(f"Road_{rid}", pts, w, z, mat, col="Roads")
        if ro:
            res["roads"].append(ro.name)

        # Raised concrete edge curbs
        for side_lbl, sgn in (("L", 1.0), ("R", -1.0)):
            c_pts = _offset_polyline(pts, sgn * (w * 0.5 + 0.11))
            co = make_road_ribbon(f"Curb_{rid}_{side_lbl}", c_pts, 0.22, z + 0.04, m_curb, col="Roads")
            if co:
                res["sidewalks"].append(co.name)

        if rid in sidewalk_roads:
            for side_lbl, sgn in (("L", 1.0), ("R", -1.0)):
                s_pts = _offset_polyline(pts, sgn * (w * 0.5 + 0.95))
                so = make_road_ribbon(f"Sidewalk_{rid}_{side_lbl}", s_pts, 1.45, z + 0.02, m_swk, col="Roads")
                if so:
                    res["sidewalks"].append(so.name)

    # SH 113 lane dashes + raised vegetated median between RD-SH113 and RD-SH113-N
    sh_s = [tuple(p) for p in bp["roads"]["RD-SH113"]["points_m"]]
    sh_n = [tuple(p) for p in bp["roads"]["RD-SH113-N"]["points_m"]]
    res["roads"].append(_build_sh113_lane_dashes(sh_s, "LaneMark_SH113_S"))
    res["roads"].append(_build_sh113_lane_dashes(sh_n, "LaneMark_SH113_N"))
    # Crisp dashed center markings on major internal campus roads for clarity
    for rid_m in ("RD-MAIN", "RD-G1-M", "RD-JUNCTION", "RD-BUS-EXIT", "RD-NE-COURTS"):
        if rid_m in bp["roads"]:
            res["roads"].append(_build_sh113_lane_dashes([tuple(p) for p in bp["roads"][rid_m]["points_m"]], f"LaneMark_{rid_m}", z=0.029))
    med_pts = [((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5) for a, b in zip(sh_s, sh_n)]
    m_med = make_pbr_mat("SH113_Median_Turf", (0.18, 0.30, 0.14, 1.0), rough=0.86, noise_scale=2.0, noise_amt=0.16)
    mo = make_road_ribbon("Median_SH113", med_pts, 2.1, 0.06, m_med, col="Roads")
    if mo:
        res["sidewalks"].append(mo.name)

    # Fountain Roundabout continuous asphalt ring (inner r=2.40 m, outer r=7.60 m)
    res["roads"].append(_build_annular_roundabout(5.2, -70.0, 2.40, 7.60, 0.018, m_asp))

    # Zebra Crosswalks (>= 4 verified pedestrian crossings)
    crosswalk_specs = [
        ("Crosswalk_MainGate_Apron", 1.8, -5.2, 5.6, 2.2, -60.0),
        ("Crosswalk_Fountain_N", 5.2, -61.8, 5.6, 2.2, 0.0),
        ("Crosswalk_Fountain_E", 13.4, -70.5, 4.8, 2.2, 90.0),
        ("Crosswalk_Fountain_W", -1.8, -74.0, 4.8, 2.2, 30.0),
        ("Crosswalk_MainBlock_G1", 79.5, -73.3, 4.8, 2.2, 90.0),
        ("Crosswalk_TeaTime_Junction", -41.5, -159.8, 4.8, 2.2, 90.0),
    ]
    for cw_name, cx, cy, sw, cd, yaw in crosswalk_specs:
        res["crosswalks"].append(_build_zebra_crosswalk(cw_name, cx, cy, sw, cd, yaw))

    # Campus Perimeter Compound Wall
    res["perimeter"].extend(_build_perimeter_wall(bp["perimeter_poly"]))

    return res
