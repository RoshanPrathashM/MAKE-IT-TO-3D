"""Clean Architectural Geometry, Realistic Foliage, Vehicles & Fence Builders for CIT Chennai v6_clean_build.

Blender 5.3.1.0 compliant:
- Uses bmesh and shared mesh data-blocks for instanced assets (trees, buses, motorcycles, cars)
  so export_apply=False produces a <25 MB web GLB.
- ZERO smooth icosphere cupcake tree blobs.
- Full rot_z support on make_facade_building() with deep sunshades (chajjas), recessed frames,
  parapet coping, and optional rooftop solar water heaters / tilted solar panels.
"""
from __future__ import annotations

import math
import random
from typing import Any

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

from .materials_v6 import (
    make_alpha_tex_mat,
    make_glass_mat,
    make_pbr_mat,
    make_tex_mat,
    mat_brushed_ss,
    mat_concrete_sidewalk,
    mat_leaf_bright,
    mat_leaf_deep,
    mat_terracotta,
    mat_tree_bark,
)

_COL_CACHE: dict[str, bpy.types.Collection] = {}
_TREE_MESHES: dict[str, bpy.types.Mesh] = {}
_VEHICLE_MESHES: dict[str, bpy.types.Mesh] = {}


def reset_geom_caches() -> None:
    _COL_CACHE.clear()
    _TREE_MESHES.clear()
    _VEHICLE_MESHES.clear()


def get_or_create_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    if name in _COL_CACHE and _COL_CACHE[name].name in bpy.data.collections:
        return _COL_CACHE[name]
    existing = bpy.data.collections.get(name)
    if existing is not None:
        _COL_CACHE[name] = existing
        return existing
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    _COL_CACHE[name] = col
    return col


def link_obj(obj: bpy.types.Object, col_name: str = "Campus") -> bpy.types.Object:
    col = get_or_create_collection(col_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def _apply_box_uvs(bm: bmesh.types.BMesh, sx: float, sy: float, sz: float, uv_tile=None) -> None:
    """Assign clean real-world meter UVs (default 4.0m per tile repeat) so PBR textures stay razor-sharp!"""
    uv_layer = bm.loops.layers.uv.verify()
    tw, th = uv_tile if uv_tile else (4.0, 4.0)
    tw = max(tw, 0.05)
    th = max(th, 0.05)
    for f in bm.faces:
        n = f.normal
        for loop in f.loops:
            co = loop.vert.co
            if abs(n.z) > 0.7:
                u, w = co.x / tw, co.y / th
            elif abs(n.x) > 0.7:
                u, w = co.y / tw, co.z / th
            else:
                u, w = co.x / tw, co.z / th
            loop[uv_layer].uv = (u, w)


def add_box(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    sz: float,
    mat: bpy.types.Material | None,
    col: str = "Campus",
    rot_z: float = 0.0,
    uv_tile: tuple[float, float] | None = None,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z = (v.co.z + 0.5) * sz
    bm.normal_update()
    _apply_box_uvs(bm, sx, sy, sz, uv_tile=uv_tile)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, z0)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_cylinder(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    r: float,
    h: float,
    mat: bpy.types.Material | None,
    col: str = "Campus",
    segs: int = 16,
    r_top: float | None = None,
    rot_z: float = 0.0,
) -> bpy.types.Object:
    if r_top is None:
        r_top = r
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r_top, depth=h)
    for v in bm.verts:
        v.co.z += h * 0.5
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for lp in f.loops:
            ang = math.atan2(lp.vert.co.y, lp.vert.co.x)
            u = (ang + math.pi) / (2.0 * math.pi)
            w = lp.vert.co.z / max(h, 0.01)
            lp[uv].uv = (u, w)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, z0)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_prism(
    name: str,
    poly_xy: list[tuple[float, float]],
    z0: float,
    h: float,
    mat: bpy.types.Material | None,
    col: str = "Campus",
    rot_z: float = 0.0,
    uv_scale: float = 0.25,
) -> bpy.types.Object:
    """Extrude a 2D polygon [(x, y), ...] vertically by h from z0 with clean planar/side UVs."""
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in poly_xy]
    top = [bm.verts.new((x, y, z0 + h)) for x, y in poly_xy]
    n = len(poly_xy)
    if n >= 3:
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        nz = abs(f.normal.z)
        for lp in f.loops:
            co = lp.vert.co
            if nz > 0.7:
                lp[uv].uv = (co.x * uv_scale, co.y * uv_scale)
            else:
                lp[uv].uv = ((co.x + co.y) * uv_scale, (co.z - z0) * uv_scale)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_pitched_roof(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    ridge_h: float,
    mat: bpy.types.Material | None,
    axis: str = "Y",
    col: str = "Buildings",
    rot_z: float = 0.0,
    overhang: float = 0.35,
) -> bpy.types.Object:
    bm = bmesh.new()
    hx = sx * 0.5 + overhang
    hy = sy * 0.5 + overhang
    if axis.upper() == "Y":
        v = [
            bm.verts.new((-hx, -hy, 0.0)), bm.verts.new((hx, -hy, 0.0)),
            bm.verts.new((hx, hy, 0.0)), bm.verts.new((-hx, hy, 0.0)),
            bm.verts.new((0.0, -hy, ridge_h)), bm.verts.new((0.0, hy, ridge_h)),
        ]
        bm.faces.new((v[0], v[4], v[5], v[3]))
        bm.faces.new((v[4], v[1], v[2], v[5]))
        bm.faces.new((v[0], v[1], v[4]))
        bm.faces.new((v[2], v[3], v[5]))
        bm.faces.new((v[0], v[3], v[2], v[1]))
    else:
        v = [
            bm.verts.new((-hx, -hy, 0.0)), bm.verts.new((hx, -hy, 0.0)),
            bm.verts.new((hx, hy, 0.0)), bm.verts.new((-hx, hy, 0.0)),
            bm.verts.new((-hx, 0.0, ridge_h)), bm.verts.new((hx, 0.0, ridge_h)),
        ]
        bm.faces.new((v[0], v[1], v[5], v[4]))
        bm.faces.new((v[4], v[5], v[2], v[3]))
        bm.faces.new((v[0], v[4], v[3]))
        bm.faces.new((v[1], v[2], v[5]))
        bm.faces.new((v[0], v[3], v[2], v[1]))
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 0.35 + 0.5, lp.vert.co.y * 0.35 + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, z0)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_corrugated_pitched_roof(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    ridge_h: float,
    mat: bpy.types.Material | None,
    trim_mat: bpy.types.Material | None = None,
    axis: str = "Y",
    col: str = "Buildings",
    rot_z: float = 0.0,
    overhang: float = 0.48,
    add_vents: bool = False,
) -> bpy.types.Object:
    """High-detail corrugated metal gable roof with proper rib UV alignment, ridge cap & optional turbine vents."""
    bm = bmesh.new()
    hx = sx * 0.5 + overhang
    hy = sy * 0.5 + overhang
    if axis.upper() == "Y":
        v = [
            bm.verts.new((-hx, -hy, 0.0)), bm.verts.new((hx, -hy, 0.0)),
            bm.verts.new((hx, hy, 0.0)), bm.verts.new((-hx, hy, 0.0)),
            bm.verts.new((0.0, -hy, ridge_h)), bm.verts.new((0.0, hy, ridge_h)),
        ]
        f_l = bm.faces.new((v[0], v[4], v[5], v[3]))
        f_r = bm.faces.new((v[4], v[1], v[2], v[5]))
        f_g1 = bm.faces.new((v[0], v[1], v[4]))
        f_g2 = bm.faces.new((v[2], v[3], v[5]))
        f_b = bm.faces.new((v[0], v[3], v[2], v[1]))
        uv = bm.loops.layers.uv.verify()
        # Orient ribs perpendicular to ridge (running down slope)
        for f in (f_l, f_r):
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.y * 0.45, abs(lp.vert.co.x) * 0.35)
        for f in (f_g1, f_g2, f_b):
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x * 0.35, lp.vert.co.z * 0.35)
    else:
        v = [
            bm.verts.new((-hx, -hy, 0.0)), bm.verts.new((hx, -hy, 0.0)),
            bm.verts.new((hx, hy, 0.0)), bm.verts.new((-hx, hy, 0.0)),
            bm.verts.new((-hx, 0.0, ridge_h)), bm.verts.new((hx, 0.0, ridge_h)),
        ]
        f_l = bm.faces.new((v[0], v[1], v[5], v[4]))
        f_r = bm.faces.new((v[4], v[5], v[2], v[3]))
        f_g1 = bm.faces.new((v[0], v[4], v[3]))
        f_g2 = bm.faces.new((v[1], v[2], v[5]))
        f_b = bm.faces.new((v[0], v[3], v[2], v[1]))
        uv = bm.loops.layers.uv.verify()
        for f in (f_l, f_r):
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x * 0.45, abs(lp.vert.co.y) * 0.35)
        for f in (f_g1, f_g2, f_b):
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.y * 0.35, lp.vert.co.z * 0.35)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, z0)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)

    # Ridge cap beam & optional spinning stainless turbine ventilators along ridge
    m_trm = trim_mat or make_pbr_mat("Roof_Ridge_Trim", (0.24, 0.27, 0.30, 1.0), rough=0.40, metal=0.80)
    if axis.upper() == "Y":
        add_box(f"{name}_RidgeCap", cx, cy, z0 + ridge_h - 0.02, 0.36, sy + overhang * 2.0 + 0.08, 0.14, m_trm, col=col, rot_z=rot_z)
        if add_vents:
            n_v = max(2, min(6, int(sy / 6.5)))
            ca, sa = math.cos(rot_z), math.sin(rot_z)
            for vi in range(n_v):
                ly = -sy * 0.38 + (vi / max(1, n_v - 1)) * sy * 0.76
                add_cylinder(f"{name}_Vent_{vi}", cx - ly * sa, cy + ly * ca, z0 + ridge_h + 0.08, 0.32, 0.48, mat_brushed_ss(), col=col, segs=12)
    else:
        add_box(f"{name}_RidgeCap", cx, cy, z0 + ridge_h - 0.02, sx + overhang * 2.0 + 0.08, 0.36, 0.14, m_trm, col=col, rot_z=rot_z)
        if add_vents:
            n_v = max(2, min(6, int(sx / 6.5)))
            ca, sa = math.cos(rot_z), math.sin(rot_z)
            for vi in range(n_v):
                lx = -sx * 0.38 + (vi / max(1, n_v - 1)) * sx * 0.76
                add_cylinder(f"{name}_Vent_{vi}", cx + lx * ca, cy + lx * sa, z0 + ridge_h + 0.08, 0.32, 0.48, mat_brushed_ss(), col=col, segs=12)
    return obj


def add_barrel_vault_roof(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    arch_h: float,
    mat: bpy.types.Material | None,
    trim_mat: bpy.types.Material | None = None,
    axis: str = "Y",
    col: str = "Buildings",
    segs: int = 20,
    overhang: float = 0.65,
) -> bpy.types.Object:
    """Smoothly curved silver barrel-vault metal roof (ported from CIT super blend & aerial photo!)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    hx = sx * 0.5 + overhang
    hy = sy * 0.5 + overhang
    thick = 0.16

    if axis.upper() == "Y":
        outer_f, outer_b, inner_f, inner_b = [], [], [], []
        for i in range(segs + 1):
            t = i / segs
            ang = math.pi * t
            lx = -math.cos(ang) * hx
            lz = math.sin(ang) * arch_h
            outer_f.append(bm.verts.new((lx, -hy, lz + thick)))
            outer_b.append(bm.verts.new((lx, hy, lz + thick)))
            inner_f.append(bm.verts.new((lx, -hy, lz)))
            inner_b.append(bm.verts.new((lx, hy, lz)))
        for i in range(segs):
            fo = bm.faces.new((outer_f[i], outer_f[i + 1], outer_b[i + 1], outer_b[i]))
            fo.smooth = True
            for lp in fo.loops:
                lp[uv].uv = (lp.vert.co.y * 0.40, lp.vert.co.x * 0.35)
            fi = bm.faces.new((inner_f[i + 1], inner_f[i], inner_b[i], inner_b[i + 1]))
            fi.smooth = True
            bm.faces.new((outer_f[i], inner_f[i], inner_f[i + 1], outer_f[i + 1]))
            bm.faces.new((outer_b[i + 1], inner_b[i + 1], inner_b[i], outer_b[i]))
        # Solid end-gable wall caps closing the vault cleanly
        bm.faces.new(inner_f)
        bm.faces.new(list(reversed(inner_b)))
    else:
        outer_l, outer_r, inner_l, inner_r = [], [], [], []
        for i in range(segs + 1):
            t = i / segs
            ang = math.pi * t
            ly = -math.cos(ang) * hy
            lz = math.sin(ang) * arch_h
            outer_l.append(bm.verts.new((-hx, ly, lz + thick)))
            outer_r.append(bm.verts.new((hx, ly, lz + thick)))
            inner_l.append(bm.verts.new((-hx, ly, lz)))
            inner_r.append(bm.verts.new((hx, ly, lz)))
        for i in range(segs):
            fo = bm.faces.new((outer_l[i + 1], outer_l[i], outer_r[i], outer_r[i + 1]))
            fo.smooth = True
            for lp in fo.loops:
                lp[uv].uv = (lp.vert.co.x * 0.40, lp.vert.co.y * 0.35)
            fi = bm.faces.new((inner_l[i], inner_l[i + 1], inner_r[i + 1], inner_r[i]))
            fi.smooth = True
        bm.faces.new(list(reversed(inner_l)))
        bm.faces.new(inner_r)

    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, z0)
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)

    # Subtle steel eaves gutter trim along both longitudinal sides
    m_trm = trim_mat or make_pbr_mat("Barrel_Eave_Trim", (0.28, 0.31, 0.35, 1.0), rough=0.38, metal=0.82)
    if axis.upper() == "Y":
        for sgn in (-1, 1):
            add_box(f"{name}_Eave_{sgn}", cx + sgn * hx, cy, z0 - 0.08, 0.22, hy * 2.0 + 0.08, 0.24, m_trm, col=col)
    return obj


def make_sign_quad(
    name: str,
    cx: float,
    cy: float,
    cz: float,
    width: float,
    height: float,
    rot_z: float,
    mat: bpy.types.Material | None,
    col: str = "Signage",
    double_sided: bool = True,
) -> bpy.types.Object:
    """Vertical UV-mapped quad facing local -Y (non-mirrored UVs)."""
    bm = bmesh.new()
    hw, hh = width * 0.5, height * 0.5
    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new((hw, 0.0, -hh))
    v2 = bm.verts.new((hw, 0.0, hh))
    v3 = bm.verts.new((-hw, 0.0, hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv = bm.loops.layers.uv.verify()
    for lp, tc in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv].uv = tc
    if double_sided:
        b0 = bm.verts.new((hw, 0.03, -hh))
        b1 = bm.verts.new((-hw, 0.03, -hh))
        b2 = bm.verts.new((-hw, 0.03, hh))
        b3 = bm.verts.new((hw, 0.03, hh))
        fb = bm.faces.new((b0, b1, b2, b3))
        for lp, tc in zip(fb.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            lp[uv].uv = tc
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, cz)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def make_road_ribbon(
    name: str,
    pts: list[tuple[float, float]],
    width: float,
    z: float,
    mat: bpy.types.Material | None,
    col: str = "Roads",
) -> bpy.types.Object | None:
    if len(pts) < 2:
        return None
    bm = bmesh.new()
    hw = width * 0.5
    lefts, rights = [], []
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == len(pts) - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            # Smooth miter tangent
            d1x, d1y = px - pts[i - 1][0], py - pts[i - 1][1]
            d2x, d2y = pts[i + 1][0] - px, pts[i + 1][1] - py
            l1 = max(math.hypot(d1x, d1y), 1e-4)
            l2 = max(math.hypot(d2x, d2y), 1e-4)
            dx, dy = d1x / l1 + d2x / l2, d1y / l1 + d2y / l2
        ln = max(math.hypot(dx, dy), 1e-4)
        nx, ny = -dy / ln, dx / ln
        lefts.append(bm.verts.new((px + nx * hw, py + ny * hw, z)))
        rights.append(bm.verts.new((px - nx * hw, py - ny * hw, z)))
    uv = bm.loops.layers.uv.verify()
    dist = 0.0
    for i in range(len(pts) - 1):
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        f = bm.faces.new((lefts[i], rights[i], rights[i + 1], lefts[i + 1]))
        for lp, tc in zip(f.loops, ((0.0, dist / 6.0), (1.0, dist / 6.0), (1.0, (dist + seg) / 6.0), (0.0, (dist + seg) / 6.0))):
            lp[uv].uv = tc
        dist += seg
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, col)


def make_striped_curb_line(
    name: str,
    pts: list[tuple[float, float]],
    z0: float = 0.0,
    h: float = 0.20,
    w: float = 0.26,
    col: str = "Grounds",
) -> bpy.types.Object:
    m_y = make_pbr_mat("Curb_Yellow", (0.94, 0.72, 0.06, 1.0), rough=0.72)
    m_b = make_pbr_mat("Curb_Black", (0.06, 0.06, 0.07, 1.0), rough=0.78)
    bm = bmesh.new()
    seg_len = 0.75
    mat_idx = 0
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        if L < 0.1:
            continue
        ang = math.atan2(dy, dx)
        n = max(1, int(L / seg_len))
        sl = L / n
        for j in range(n):
            t = (j + 0.5) / n
            cx, cy = ax + dx * t, ay + dy * t
            ret = bmesh.ops.create_cube(bm, size=1.0)
            verts = ret["verts"]
            for v in verts:
                vx, vy, vz = v.co.x * sl, v.co.y * w, (v.co.z + 0.5) * h
                rx = vx * math.cos(ang) - vy * math.sin(ang) + cx
                ry = vx * math.sin(ang) + vy * math.cos(ang) + cy
                v.co = Vector((rx, ry, z0 + vz))
            for f in bm.faces:
                if all(v in verts for v in f.verts):
                    f.material_index = mat_idx % 2
            mat_idx += 1
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(m_y)
    obj.data.materials.append(m_b)
    return link_obj(obj, col)


def add_chainlink_fence_segment(
    name: str,
    pts: list[tuple[float, float]],
    z0: float = 0.0,
    parapet_h: float = 0.55,
    fence_h: float = 2.7,
    col: str = "Grounds",
) -> list[bpy.types.Object]:
    """Granite-capped concrete parapet + tubular steel posts + mid/top rails + RGBA diamond chainlink mesh."""
    m_para = make_pbr_mat("Fence_Parapet_Conc", (0.58, 0.58, 0.56, 1.0), rough=0.82,
                          normal_tex="pbr_stucco_nrm.png", uv_scale=(0.5, 0.5), normal_strength=0.3)
    m_cap = make_pbr_mat("Fence_Granite_Cap", (0.26, 0.28, 0.30, 1.0), rough=0.25, spec=0.6)
    m_post = make_pbr_mat("Fence_Steel_Post", (0.18, 0.21, 0.22, 1.0), rough=0.45, metal=0.8)
    m_mesh = make_alpha_tex_mat("Fence_Chainlink_RGBA", "chainlink_fence_alpha.png", rough=0.45, metal=0.75, clip_mode=True)

    bm_wall = bmesh.new()
    bm_cap = bmesh.new()
    bm_post = bmesh.new()
    bm_mesh = bmesh.new()
    uv_m = bm_mesh.loops.layers.uv.verify()

    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        if L < 0.2:
            continue
        ang = math.atan2(dy, dx)
        cx, cy = (ax + bx) * 0.5, (ay + by) * 0.5
        if parapet_h > 0.01:
            r = bmesh.ops.create_cube(bm_wall, size=1.0)
            for v in r["verts"]:
                vx, vy, vz = v.co.x * L, v.co.y * 0.28, (v.co.z + 0.5) * parapet_h
                v.co = Vector((vx * math.cos(ang) - vy * math.sin(ang) + cx,
                               vx * math.sin(ang) + vy * math.cos(ang) + cy, z0 + vz))
            rc = bmesh.ops.create_cube(bm_cap, size=1.0)
            for v in rc["verts"]:
                vx, vy, vz = v.co.x * L, v.co.y * 0.36, (v.co.z + 0.5) * 0.08
                v.co = Vector((vx * math.cos(ang) - vy * math.sin(ang) + cx,
                               vx * math.sin(ang) + vy * math.cos(ang) + cy, z0 + parapet_h + vz))
        base_z = z0 + parapet_h + (0.08 if parapet_h > 0.01 else 0.0)
        for rz in (base_z + fence_h * 0.5, base_z + fence_h):
            rr = bmesh.ops.create_cube(bm_post, size=1.0)
            for v in rr["verts"]:
                vx, vy, vz = v.co.x * L, v.co.y * 0.05, v.co.z * 0.05
                v.co = Vector((vx * math.cos(ang) - vy * math.sin(ang) + cx,
                               vx * math.sin(ang) + vy * math.cos(ang) + cy, rz + vz))
        np_ = max(2, int(L / 3.5) + 1)
        for j in range(np_):
            t = j / (np_ - 1)
            px, py = ax + dx * t, ay + dy * t
            rp = bmesh.ops.create_cone(bm_post, cap_ends=True, segments=8,
                                       radius1=0.045, radius2=0.045, depth=fence_h + 0.1)
            for v in rp["verts"]:
                v.co += Vector((px, py, base_z + fence_h * 0.5))
        v0 = bm_mesh.verts.new((ax, ay, base_z))
        v1 = bm_mesh.verts.new((bx, by, base_z))
        v2 = bm_mesh.verts.new((bx, by, base_z + fence_h))
        v3 = bm_mesh.verts.new((ax, ay, base_z + fence_h))
        f = bm_mesh.faces.new((v0, v1, v2, v3))
        for lp, tc in zip(f.loops, ((0.0, 0.0), (L / 1.4, 0.0), (L / 1.4, fence_h / 1.4), (0.0, fence_h / 1.4))):
            lp[uv_m].uv = tc

    created: list[bpy.types.Object] = []
    for suf, bm, mat in (("Parapet", bm_wall, m_para), ("Cap", bm_cap, m_cap), ("Posts", bm_post, m_post), ("Mesh", bm_mesh, m_mesh)):
        if len(bm.verts) > 0:
            bm.normal_update()
            me = bpy.data.meshes.new(f"{name}_{suf}")
            bm.to_mesh(me)
            obj = bpy.data.objects.new(f"{name}_{suf}", me)
            obj.data.materials.append(mat)
            created.append(link_obj(obj, col))
        bm.free()
    return created


def make_facade_building(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    floors: int,
    floor_h: float,
    wall_mat: bpy.types.Material,
    pil_mat: bpy.types.Material | None = None,
    win_mat: bpy.types.Material | None = None,
    roof_mat: bpy.types.Material | None = None,
    solar_mat: bpy.types.Material | None = None,
    sunshade_mat: bpy.types.Material | None = None,
    parapet: float = 0.9,
    col: str = "Buildings",
    add_ac: bool = False,
    bay_step: float = 4.2,
    hollow_gf: bool = False,
    rot_z: float = 0.0,
    open_corridors: bool = False,
    add_solar_heaters: bool = False,
    entrance_canopy: bool = False,
) -> list[bpy.types.Object]:
    """Build multi-story architectural block in local space and rotate cleanly around (cx, cy, z0)."""
    H = floors * floor_h
    created: list[bpy.types.Object] = []

    def _to_world(lx: float, ly: float) -> tuple[float, float]:
        ca, sa = math.cos(rot_z), math.sin(rot_z)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Core massing
    if hollow_gf:
        wt = 0.35
        for suf, lx, ly, bx, by in (
            ("WallS", 0.0, -sy * 0.5 + wt * 0.5, sx, wt),
            ("WallN", 0.0, sy * 0.5 - wt * 0.5, sx, wt),
            ("WallW", -sx * 0.5 + wt * 0.5, 0.0, wt, sy),
            ("WallE", sx * 0.5 - wt * 0.5, 0.0, wt, sy),
        ):
            wx, wy = _to_world(lx, ly)
            created.append(add_box(f"{name}_{suf}", wx, wy, z0, bx, by, floor_h, wall_mat, col=col, rot_z=rot_z))
        created.append(add_box(f"{name}_CeilGF", cx, cy, z0 + floor_h - 0.18, sx, sy, 0.22, wall_mat, col=col, rot_z=rot_z))
        if floors > 1:
            created.append(add_box(f"{name}_CoreUp", cx, cy, z0 + floor_h, sx, sy, H - floor_h, wall_mat, col=col, rot_z=rot_z))
    else:
        created.append(add_box(f"{name}_Core", cx, cy, z0, sx, sy, H, wall_mat, col=col, rot_z=rot_z))

    # Parapet + Coping Cap
    if parapet > 0.05:
        bm_par = bmesh.new()
        def _pb(lx, ly, lz, bx, by, bz):
            r = bmesh.ops.create_cube(bm_par, size=1.0)
            for v in r["verts"]:
                v.co = Vector((lx + v.co.x * bx, ly + v.co.y * by, lz + (v.co.z + 0.5) * bz))
        for lx, ly, psx, psy in (
            (0.0, -sy * 0.5 + 0.18, sx, 0.36),
            (0.0, sy * 0.5 - 0.18, sx, 0.36),
            (-sx * 0.5 + 0.18, 0.0, 0.36, sy - 0.72),
            (sx * 0.5 - 0.18, 0.0, 0.36, sy - 0.72),
        ):
            _pb(lx, ly, H, psx, psy, parapet)
            _pb(lx, ly, H + parapet, psx + 0.10, psy + 0.10, 0.08)
        bm_par.normal_update()
        _apply_box_uvs(bm_par, sx, sy, parapet)
        me_p = bpy.data.meshes.new(f"{name}_Parapet")
        bm_par.to_mesh(me_p)
        bm_par.free()
        po = bpy.data.objects.new(f"{name}_Parapet", me_p)
        po.location = (cx, cy, z0)
        po.rotation_euler = (0.0, 0.0, rot_z)
        po.data.materials.append(pil_mat or wall_mat)
        created.append(link_obj(po, col))

    bm_pil = bmesh.new()
    bm_win = bmesh.new()
    bm_frm = bmesh.new()
    bm_shd = bmesh.new()
    bm_ac = bmesh.new()

    def add_b(bm, px, py, pz, bx, by, bz):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector((px + v.co.x * bx, py + v.co.y * by, pz + (v.co.z + 0.5) * bz))

    # Horizontal floor bands & open-corridor balcony ledges
    for f in range(1, floors + 1):
        fz = z0 + f * floor_h - 0.16
        band_d = 0.55 if (open_corridors and f < floors) else 0.22
        add_b(bm_pil, 0.0, -sy * 0.5 - band_d * 0.35, fz, sx + 0.28, band_d, 0.26)
        add_b(bm_pil, 0.0, sy * 0.5 + band_d * 0.35, fz, sx + 0.28, band_d, 0.26)
        add_b(bm_pil, -sx * 0.5 - 0.08, 0.0, fz, 0.22, sy + 0.24, 0.26)
        add_b(bm_pil, sx * 0.5 + 0.08, 0.0, fz, 0.22, sy + 0.24, 0.26)
        if open_corridors and f < floors:
            # Balcony parapet railing strip
            add_b(bm_frm, 0.0, -sy * 0.5 - 0.36, fz + 0.26, sx + 0.18, 0.08, 0.85)
            add_b(bm_frm, 0.0, sy * 0.5 + 0.36, fz + 0.26, sx + 0.18, 0.08, 0.85)

    # N & S facades
    uv_win = bm_win.loops.layers.uv.verify()
    nx = max(2, int(sx / bay_step))
    dx = sx / nx
    for i in range(nx + 1):
        px = -sx * 0.5 + i * dx
        add_b(bm_pil, px, -sy * 0.5 - 0.14, z0, 0.48, 0.32, H + parapet)
        add_b(bm_pil, px, sy * 0.5 + 0.14, z0, 0.48, 0.32, H + parapet)
    for i in range(nx):
        wx = -sx * 0.5 + (i + 0.5) * dx
        ww = min(2.2, dx * 0.56)
        for f in range(floors):
            wz = z0 + f * floor_h + floor_h * 0.30
            wh = floor_h * 0.46
            for sy_sgn in (-1, 1):
                wy = sy_sgn * (sy * 0.5 + 0.03)
                # Dedicated [0..1] window UV quad so crisp 2x2 glass texture maps perfectly on every pane!
                v0 = bm_win.verts.new((wx - ww * 0.5, wy + sy_sgn * 0.025, wz))
                v1 = bm_win.verts.new((wx + ww * 0.5, wy + sy_sgn * 0.025, wz))
                v2 = bm_win.verts.new((wx + ww * 0.5, wy + sy_sgn * 0.025, wz + wh))
                v3 = bm_win.verts.new((wx - ww * 0.5, wy + sy_sgn * 0.025, wz + wh))
                wf = bm_win.faces.new((v0, v1, v2, v3) if sy_sgn < 0 else (v1, v0, v3, v2))
                for lp, tc in zip(wf.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                    lp[uv_win].uv = tc
                add_b(bm_frm, wx, wy + sy_sgn * 0.04, wz + wh - 0.04, ww + 0.10, 0.09, 0.07)
                add_b(bm_frm, wx, wy + sy_sgn * 0.04, wz - 0.03, ww + 0.14, 0.12, 0.07)
                add_b(bm_frm, wx, wy + sy_sgn * 0.04, wz, 0.06, 0.09, wh)
                add_b(bm_shd, wx, wy + sy_sgn * 0.24, wz + wh + 0.03, ww + 0.32, 0.48, 0.10)
                if add_ac and f >= 1 and (i % 2 == 0):
                    add_b(bm_ac, wx + ww * 0.62, wy + sy_sgn * 0.22, wz - 0.52, 0.72, 0.28, 0.52)

    # W & E facades
    ny = max(2, int(sy / bay_step))
    dy = sy / ny
    for j in range(ny + 1):
        py = -sy * 0.5 + j * dy
        add_b(bm_pil, -sx * 0.5 - 0.14, py, z0, 0.32, 0.48, H + parapet)
        add_b(bm_pil, sx * 0.5 + 0.14, py, z0, 0.32, 0.48, H + parapet)
    for j in range(ny):
        wy = -sy * 0.5 + (j + 0.5) * dy
        ww = min(2.2, dy * 0.56)
        for f in range(floors):
            wz = z0 + f * floor_h + floor_h * 0.30
            wh = floor_h * 0.46
            for sx_sgn in (-1, 1):
                wx = sx_sgn * (sx * 0.5 + 0.03)
                v0 = bm_win.verts.new((wx + sx_sgn * 0.025, wy - ww * 0.5, wz))
                v1 = bm_win.verts.new((wx + sx_sgn * 0.025, wy + ww * 0.5, wz))
                v2 = bm_win.verts.new((wx + sx_sgn * 0.025, wy + ww * 0.5, wz + wh))
                v3 = bm_win.verts.new((wx + sx_sgn * 0.025, wy - ww * 0.5, wz + wh))
                wf = bm_win.faces.new((v0, v1, v2, v3) if sx_sgn > 0 else (v1, v0, v3, v2))
                for lp, tc in zip(wf.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                    lp[uv_win].uv = tc
                add_b(bm_frm, wx + sx_sgn * 0.04, wy, wz + wh - 0.04, 0.09, ww + 0.10, 0.07)
                add_b(bm_frm, wx + sx_sgn * 0.04, wy, wz - 0.03, 0.12, ww + 0.14, 0.07)
                add_b(bm_frm, wx + sx_sgn * 0.04, wy, wz, 0.09, 0.06, wh)
                add_b(bm_shd, wx + sx_sgn * 0.24, wy, wz + wh + 0.03, 0.48, ww + 0.32, 0.10)

    if entrance_canopy:
        add_b(bm_frm, 0.0, sy * 0.5 + 1.2, z0 + floor_h - 0.15, min(6.5, sx * 0.35), 2.4, 0.16)
        add_b(bm_frm, -min(2.6, sx * 0.14), sy * 0.5 + 2.1, z0, 0.24, 0.24, floor_h - 0.15)
        add_b(bm_frm, min(2.6, sx * 0.14), sy * 0.5 + 2.1, z0, 0.24, 0.24, floor_h - 0.15)

    m_frm = make_pbr_mat("Alum_Dark_Frame", (0.14, 0.15, 0.17, 1.0), rough=0.35, metal=0.75)
    m_ac = make_pbr_mat("AC_Unit_OffWhite", (0.86, 0.87, 0.85, 1.0), rough=0.45)
    m_win_def = win_mat or make_glass_mat("Win_Teal_Arch", tint=(0.12, 0.38, 0.40, 1.0), rough=0.10, alpha=0.88)
    m_shd = sunshade_mat or mat_terracotta()

    for suf, bm, mat in (
        ("Pilasters", bm_pil, pil_mat or wall_mat),
        ("Windows", bm_win, m_win_def),
        ("Mullions", bm_frm, m_frm),
        ("Sunshades", bm_shd, m_shd),
        ("ACs", bm_ac, m_ac),
    ):
        if len(bm.verts) > 0:
            bm.normal_update()
            if suf != "Windows":
                _apply_box_uvs(bm, sx, sy, H)
            me = bpy.data.meshes.new(f"{name}_{suf}")
            bm.to_mesh(me)
            obj = bpy.data.objects.new(f"{name}_{suf}", me)
            obj.location = (cx, cy, 0.0)
            obj.rotation_euler = (0.0, 0.0, rot_z)
            obj.data.materials.append(mat)
            created.append(link_obj(obj, col))
        bm.free()

    if roof_mat:
        created.append(add_box(f"{name}_RoofDeck", cx, cy, z0 + H, sx - 0.4, sy - 0.4, 0.16, roof_mat, col=col, rot_z=rot_z))

    if solar_mat and sx > 6.5 and sy > 6.5:
        # TRUE 3D individual angled monocrystalline PV modules on raised aluminum racks!
        # (Ported concept from cit_campus_super.blend — casts crisp rooftop shadows from drone height!)
        from .materials_v6 import mat_solar_rack
        m_rack = mat_solar_rack()
        bm_sol = bmesh.new()
        uv_s = bm_sol.loops.layers.uv.verify()

        margin_x, margin_y = 1.6, 1.6
        span_x = max(1.0, sx - margin_x * 2.0)
        span_y = max(1.0, sy - margin_y * 2.0)

        # Panel module dimensions (landscape 2.3m x 1.3m pitched 18 deg south!)
        pw, pd = 2.25, 1.35
        gx, gy = 0.55, 1.45
        nx = max(1, int((span_x + gx) / (pw + gx)))
        ny = max(1, int((span_y + gy) / (pd + gy)))
        # Keep vertex count reasonable while looking dense & architectural
        if nx * ny > 110:
            step_scale = math.sqrt((nx * ny) / 96.0)
            pw *= step_scale
            nx = max(1, int((span_x + gx) / (pw + gx)))
            ny = max(1, int((span_y + gy) / (pd + gy)))

        tot_w = nx * pw + (nx - 1) * gx
        tot_d = ny * pd + (ny - 1) * gy
        x_start = -tot_w * 0.5
        y_start = -tot_d * 0.5
        z_low = z0 + H + 0.28
        z_high = z_low + pd * 0.32  # ~18 deg tilt

        for r in range(ny):
            ly0 = y_start + r * (pd + gy)
            ly1 = ly0 + pd
            for c in range(nx):
                lx0 = x_start + c * (pw + gx)
                lx1 = lx0 + pw
                # Angled PV panel slab (top face mat 0 = PV glass, sides/bottom mat 1 = aluminum frame)
                v0 = bm_sol.verts.new((lx0, ly0, z_low))
                v1 = bm_sol.verts.new((lx1, ly0, z_low))
                v2 = bm_sol.verts.new((lx1, ly1, z_high))
                v3 = bm_sol.verts.new((lx0, ly1, z_high))
                ftop = bm_sol.faces.new((v0, v1, v2, v3))
                ftop.material_index = 0
                for lp, tc in zip(ftop.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                    lp[uv_s].uv = tc
                # Thin raised rack edge + 2 angled rear aluminum legs
                vb0 = bm_sol.verts.new((lx0, ly0, z_low - 0.05))
                vb1 = bm_sol.verts.new((lx1, ly0, z_low - 0.05))
                vb2 = bm_sol.verts.new((lx1, ly1, z_high - 0.05))
                vb3 = bm_sol.verts.new((lx0, ly1, z_high - 0.05))
                for fe in (
                    bm_sol.faces.new((vb0, vb1, v1, v0)),
                    bm_sol.faces.new((vb2, vb3, v3, v2)),
                    bm_sol.faces.new((vb1, vb2, v2, v1)),
                    bm_sol.faces.new((vb3, vb0, v0, v3)),
                ):
                    fe.material_index = 1
                # Rear strut supports down to roof deck
                for lx_leg in (lx0 + 0.18, lx1 - 0.18):
                    rl = bmesh.ops.create_cube(bm_sol, size=1.0)
                    for lv in rl["verts"]:
                        lv.co = Vector((lx_leg + lv.co.x * 0.08, ly1 - 0.14 + lv.co.y * 0.08, z0 + H + (lv.co.z + 0.5) * (z_high - z0 - H - 0.02)))
                    for lf in bm_sol.faces:
                        if all(v in rl["verts"] for v in lf.verts):
                            lf.material_index = 1

        bm_sol.normal_update()
        me_s = bpy.data.meshes.new(f"{name}_Solar")
        bm_sol.to_mesh(me_s)
        bm_sol.free()
        so = bpy.data.objects.new(f"{name}_Solar", me_s)
        so.location = (cx, cy, 0.0)
        so.rotation_euler = (0.0, 0.0, rot_z)
        so.data.materials.append(solar_mat)
        so.data.materials.append(m_rack)
        created.append(link_obj(so, col))

    if add_solar_heaters and sx > 6.0 and sy > 6.0:
        # Rooftop solar water heater drums + inclined collector racks (matches hostel photos)
        m_tank = mat_brushed_ss()
        m_coll = make_pbr_mat("Solar_Heater_Collector", (0.06, 0.11, 0.22, 1.0), rough=0.22, metal=0.4)
        count = max(2, min(6, int(max(sx, sy) / 9.0)))
        bm_h = bmesh.new()
        for k in range(count):
            t = (k + 0.5) / count - 0.5
            lx, ly = (0.0, t * (sy - 5.0)) if sy >= sx else (t * (sx - 5.0), 0.0)
            rc = bmesh.ops.create_cone(bm_h, cap_ends=True, segments=10, radius1=0.28, radius2=0.28, depth=2.2)
            bmesh.ops.transform(bm_h, matrix=Matrix.Translation((lx, ly + 0.5, z0 + H + 1.15)) @ Euler((0.0, math.pi * 0.5, 0.0)).to_matrix().to_4x4(), verts=rc["verts"])
            for f in bm_h.faces:
                if all(v in rc["verts"] for v in f.verts):
                    f.material_index = 0
            rp = bmesh.ops.create_cube(bm_h, size=1.0)
            for v in rp["verts"]:
                v.co = Vector((lx + v.co.x * 2.1, ly - 0.35 + v.co.y * 1.4, z0 + H + 0.58 + v.co.y * 0.45 + v.co.z * 0.06))
            for f in bm_h.faces:
                if all(v in rp["verts"] for v in f.verts):
                    f.material_index = 1
        bm_h.normal_update()
        me_h = bpy.data.meshes.new(f"{name}_SolarHeaters")
        bm_h.to_mesh(me_h)
        bm_h.free()
        ho = bpy.data.objects.new(f"{name}_SolarHeaters", me_h)
        ho.location = (cx, cy, 0.0)
        ho.rotation_euler = (0.0, 0.0, rot_z)
        ho.data.materials.append(m_tank)
        ho.data.materials.append(m_coll)
        created.append(link_obj(ho, col))

    return created


# === REALISTIC NON-CARTOONISH FOLIAGE (ZERO ICOSPHERE BLOBS) ===

def _get_royal_palm_mesh() -> bpy.types.Mesh:
    if "palm" in _TREE_MESHES and _TREE_MESHES["palm"].name in bpy.data.meshes:
        return _TREE_MESHES["palm"]
    m_trunk = make_pbr_mat("Palm_Trunk_PBR", (0.44, 0.40, 0.34, 1.0), rough=0.88,
                           albedo_tex="pbr_bark_albedo.png", normal_tex="pbr_bark_nrm.png", uv_scale=(1.2, 2.5))
    m_crown = make_pbr_mat("Palm_CrownShaft", (0.14, 0.32, 0.12, 1.0), rough=0.55)
    m_frond = make_pbr_mat("Palm_Frond", (0.10, 0.29, 0.075, 1.0), rough=0.58, noise_scale=6.0, noise_amt=0.18)

    bm = bmesh.new()
    rings, segs = 10, 8
    prev_ring = None
    for i in range(rings + 1):
        t = i / rings
        z = t * 7.8
        ox = math.sin(t * 1.4) * 0.18
        rad = 0.24 * (1.0 - 0.38 * t) + (0.04 if i == 0 else 0.0)
        cur = [bm.verts.new((ox + math.cos(2 * math.pi * k / segs) * rad,
                             math.sin(2 * math.pi * k / segs) * rad, z)) for k in range(segs)]
        if prev_ring:
            for k in range(segs):
                f = bm.faces.new((prev_ring[k], prev_ring[(k + 1) % segs], cur[(k + 1) % segs], cur[k]))
                f.material_index = 0
        prev_ring = cur
    rc = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.18, radius2=0.15, depth=1.35)
    for v in rc["verts"]:
        v.co += Vector((math.sin(1.4) * 0.18, 0.0, 8.35))
    for f in bm.faces:
        if all(v in rc["verts"] for v in f.verts):
            f.material_index = 1

    cx0 = math.sin(1.4) * 0.18
    top_z = 8.95
    # 16 smooth arched palm blade fronds (matches Proto_Tree_Palm_Tall from super blend — zero floating diamond shards!)
    for k in range(16):
        ang = k * (2.0 * math.pi / 16.0) + (0.12 if k % 2 else 0.0)
        tier = k % 3
        up_lift = 1.65 if tier == 0 else (0.95 if tier == 1 else 0.35)
        f_len = 3.85 if tier != 0 else 3.20
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        n_seg = 9
        ring_l, ring_m, ring_r = [], [], []
        for s in range(n_seg + 1):
            t = s / n_seg
            dist = t * f_len
            # Graceful parabolic coconut/royal palm arch
            z_cur = top_z + up_lift * t - 2.35 * (t ** 2.15)
            w_cur = 0.56 * math.sin(t * math.pi * 0.94 + 0.06) * (1.0 - 0.18 * t)
            bx = cx0 + ca * dist
            by = sa * dist
            ring_m.append(bm.verts.new((bx, by, z_cur + 0.09)))
            ring_l.append(bm.verts.new((bx + nx * w_cur, by + ny * w_cur, z_cur - 0.14 * w_cur)))
            ring_r.append(bm.verts.new((bx - nx * w_cur, by - ny * w_cur, z_cur - 0.14 * w_cur)))
        for s in range(n_seg):
            fl = bm.faces.new((ring_l[s], ring_m[s], ring_m[s + 1], ring_l[s + 1]))
            fr = bm.faces.new((ring_m[s], ring_r[s], ring_r[s + 1], ring_m[s + 1]))
            fl.material_index = 2
            fr.material_index = 2
            fl.smooth = True
            fr.smooth = True
    bm.normal_update()
    me = bpy.data.meshes.new("Mesh_RoyalPalm_v6")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m_trunk)
    me.materials.append(m_crown)
    me.materials.append(m_frond)
    _TREE_MESHES["palm"] = me
    return me


def _get_shade_tree_mesh() -> bpy.types.Mesh:
    """Lush multi-branch tropical rain/neem shade tree with overlapping rounded-organic foliage puffs.
    Uses perturbed multi-lobe volumetric sub-crowns + smooth shading (zero spiky shards, zero single blobs!).
    """
    if "shade" in _TREE_MESHES and _TREE_MESHES["shade"].name in bpy.data.meshes:
        return _TREE_MESHES["shade"]
    m_bark = mat_tree_bark()
    m_leaf1 = mat_leaf_deep()
    m_leaf2 = mat_leaf_bright()

    bm = bmesh.new()
    rng = random.Random(2026)

    # Multi-segment curved trunk
    segs = 8
    rings = [
        (0.0, 0.0, 0.0, 0.38), (0.04, -0.02, 1.0, 0.30),
        (-0.03, 0.04, 2.1, 0.25), (0.02, 0.02, 3.0, 0.20),
    ]
    prev_r = None
    for rx, ry, rz, rad in rings:
        cur_r = [bm.verts.new((rx + math.cos(2 * math.pi * k / segs) * rad,
                               ry + math.sin(2 * math.pi * k / segs) * rad, rz)) for k in range(segs)]
        if prev_r:
            for k in range(segs):
                f = bm.faces.new((prev_r[k], prev_r[(k + 1) % segs], cur_r[(k + 1) % segs], cur_r[k]))
                f.material_index = 0
                f.smooth = True
        prev_r = cur_r

    # 7 spreading primary branches + secondary forks
    branch_tips: list[tuple[Vector, float]] = [(Vector((0.0, 0.0, 5.8)), 1.75), (Vector((0.2, -0.1, 6.4)), 1.45)]
    for b in range(7):
        ang = b * (2 * math.pi / 7) + rng.uniform(-0.18, 0.18)
        tilt = rng.uniform(0.55, 0.88)
        blen = rng.uniform(2.1, 2.8)
        rb = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.14, radius2=0.06, depth=blen)
        m_rot = Euler((tilt, 0.0, ang)).to_matrix().to_4x4()
        mat_b = Matrix.Translation((0.02, 0.02, 2.75)) @ m_rot @ Matrix.Translation((0.0, 0.0, blen * 0.5))
        bmesh.ops.transform(bm, matrix=mat_b, verts=rb["verts"])
        for f in bm.faces:
            if all(v in rb["verts"] for v in f.verts):
                f.material_index = 0
                f.smooth = True
        tip = (Matrix.Translation((0.02, 0.02, 2.75)) @ m_rot @ Vector((0.0, 0.0, blen)))
        branch_tips.append((tip + Vector((0.0, 0.0, 0.35)), rng.uniform(1.30, 1.65)))
        ang2 = ang + rng.choice([-0.55, 0.55])
        rb2 = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.07, radius2=0.025, depth=1.5)
        m_rot2 = Euler((tilt + 0.22, 0.0, ang2)).to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation(tip * 0.82) @ m_rot2 @ Matrix.Translation((0.0, 0.0, 0.75)), verts=rb2["verts"])
        for f in bm.faces:
            if all(v in rb2["verts"] for v in f.verts):
                f.material_index = 0
        branch_tips.append((tip * 0.82 + (m_rot2 @ Vector((0.0, 0.0, 1.45))), rng.uniform(1.05, 1.38)))

    # Volumetric organic foliage clusters (displaced subdiv-2 puffs flattened into soft natural umbrella tufts!)
    # Shared instanced mesh -> richer silhouette adds virtually ZERO bytes to cit_campus_v6_web.glb!
    def _add_leaf_puff(center: Vector, rad: float, mi: int) -> None:
        r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad)
        ph_x = rng.uniform(0.0, 6.28)
        ph_y = rng.uniform(0.0, 6.28)
        for v in r["verts"]:
            p = v.co
            lobe = (
                1.0
                + 0.16 * math.sin(p.x * 2.8 + ph_x) * math.cos(p.y * 2.8 + ph_y)
                + 0.08 * math.cos(p.z * 3.4 + ph_x)
                + rng.uniform(-0.04, 0.04)
            )
            v.co = center + Vector((p.x * lobe * 1.18, p.y * lobe * 1.18, p.z * lobe * 0.72))
        for f in bm.faces:
            if all(v in r["verts"] for v in f.verts):
                f.material_index = mi
                f.smooth = True

    for idx, (tip, rad) in enumerate(branch_tips):
        _add_leaf_puff(tip, rad, 1 if idx % 2 == 0 else 2)
        for s in range(2):
            off = Vector((rng.uniform(-0.95, 0.95), rng.uniform(-0.95, 0.95), rng.uniform(-0.28, 0.52)))
            _add_leaf_puff(tip + off, rad * rng.uniform(0.58, 0.78), 2 if (idx + s) % 2 == 0 else 1)

    bm.normal_update()
    me = bpy.data.meshes.new("Mesh_ShadeTree_v6")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m_bark)
    me.materials.append(m_leaf1)
    me.materials.append(m_leaf2)
    _TREE_MESHES["shade"] = me
    return me


def _get_araucaria_mesh() -> bpy.types.Mesh:
    """Cook Pine / Araucaria conifer with 13 tiered whorls of upturned feathery branchlets (002610.png)."""
    if "araucaria" in _TREE_MESHES and _TREE_MESHES["araucaria"].name in bpy.data.meshes:
        return _TREE_MESHES["araucaria"]
    m_bark = mat_tree_bark()
    m_needle = make_pbr_mat("Araucaria_Needle", (0.09, 0.23, 0.10, 1.0), rough=0.68, noise_scale=8.0, noise_amt=0.18)
    bm = bmesh.new()
    H = 9.2
    rt = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.20, radius2=0.05, depth=H)
    for v in rt["verts"]:
        v.co.z += H * 0.5
    for f in bm.faces:
        f.material_index = 0
    tiers = 13
    for t_i in range(tiers):
        tf = t_i / (tiers - 1)
        tz = 1.65 + tf * (H - 2.0)
        b_len = 2.65 * (1.0 - 0.80 * (tf ** 1.15)) + 0.35
        n_br = 7 if tf < 0.7 else 5
        for b in range(n_br):
            ang = b * (2 * math.pi / n_br) + t_i * 0.55
            p0 = Vector((0.0, 0.0, tz))
            p1 = Vector((math.cos(ang) * b_len * 0.55, math.sin(ang) * b_len * 0.55, tz - 0.18))
            p2 = Vector((math.cos(ang) * b_len, math.sin(ang) * b_len, tz + 0.24))
            nx, ny = -math.sin(ang), math.cos(ang)
            w1 = 0.28 * (1.0 - 0.45 * tf)
            v0l = bm.verts.new(p0 + Vector((nx * w1 * 0.4, ny * w1 * 0.4, 0.0)))
            v0r = bm.verts.new(p0 - Vector((nx * w1 * 0.4, ny * w1 * 0.4, 0.0)))
            v1l = bm.verts.new(p1 + Vector((nx * w1, ny * w1, 0.0)))
            v1r = bm.verts.new(p1 - Vector((nx * w1, ny * w1, 0.0)))
            v2t = bm.verts.new(p2)
            v1u = bm.verts.new(p1 + Vector((0.0, 0.0, w1 * 0.72)))
            p0_v = bm.verts.new(p0)
            for f in (bm.faces.new((v0l, v0r, v1r, v1l)), bm.faces.new((v1l, v1r, v2t)), bm.faces.new((p0_v, v1u, v2t))):
                f.material_index = 1
    bm.normal_update()
    me = bpy.data.meshes.new("Mesh_Araucaria_v6")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m_bark)
    me.materials.append(m_needle)
    _TREE_MESHES["araucaria"] = me
    return me


def place_tree(
    kind: str,
    x: float,
    y: float,
    z0: float = 0.0,
    scale: float = 1.0,
    rot_z: float = 0.0,
    col: str = "Foliage",
    name: str | None = None,
) -> bpy.types.Object:
    mesh = {"palm": _get_royal_palm_mesh, "shade": _get_shade_tree_mesh, "araucaria": _get_araucaria_mesh}[kind]()
    obj = bpy.data.objects.new(name or f"Tree_{kind}_{x:.0f}_{y:.0f}", mesh)
    obj.location = (x, y, z0)
    obj.scale = (scale, scale, scale)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    return link_obj(obj, col)


# === SHARED-MESH VEHICLES (BUS, CAR, MOTORCYCLE) ===

def _get_bus_mesh() -> bpy.types.Mesh:
    if "bus" in _VEHICLE_MESHES and _VEHICLE_MESHES["bus"].name in bpy.data.meshes:
        return _VEHICLE_MESHES["bus"]
    m_yel = make_pbr_mat("Bus_CIT_Yellow", (0.94, 0.72, 0.05, 1.0), rough=0.30, metal=0.15, spec=0.72)
    m_blk = make_pbr_mat("Bus_DarkTrim", (0.08, 0.085, 0.095, 1.0), rough=0.52)
    m_gls = make_pbr_mat("Bus_Glass", (0.06, 0.11, 0.16, 1.0), rough=0.06, spec=0.95, metal=0.30)
    m_wht = make_pbr_mat("Bus_Roof_White", (0.86, 0.87, 0.85, 1.0), rough=0.45)
    m_sil = make_pbr_mat("Bus_Silver_Rim", (0.74, 0.76, 0.78, 1.0), rough=0.28, metal=0.88)
    m_hl = make_pbr_mat("Bus_Headlight", (0.96, 0.96, 0.84, 1.0), rough=0.15, emission=(1.0, 0.96, 0.82), em_strength=0.6)
    m_tl = make_pbr_mat("Bus_Taillight", (0.82, 0.08, 0.08, 1.0), rough=0.22)
    m_blu = make_pbr_mat("Bus_CIT_Stripe", (0.08, 0.24, 0.56, 1.0), rough=0.35)

    bm = bmesh.new()
    def ab(px, py, pz, bx, by, bz, mi):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector((px + v.co.x * bx, py + v.co.y * by, pz + (v.co.z + 0.5) * bz))
        for f in bm.faces:
            if all(v in r["verts"] for v in f.verts):
                f.material_index = mi

    # Lower skirt + main coach body + roof cap + AC pods
    ab(0.0, 0.0, 0.44, 10.45, 2.48, 0.86, 0)
    ab(0.0, 0.0, 1.30, 10.40, 2.46, 1.62, 0)
    ab(0.0, 0.0, 2.92, 10.18, 2.34, 0.16, 3)
    ab(1.2, 0.0, 3.08, 2.1, 1.45, 0.22, 3)
    ab(-2.4, 0.0, 3.08, 1.6, 1.35, 0.18, 3)
    # Navy CIT stripe & black lower bumpers
    ab(0.0, 0.0, 1.24, 10.48, 2.52, 0.14, 7)
    ab(5.26, 0.0, 0.44, 0.18, 2.50, 0.28, 1)
    ab(-5.26, 0.0, 0.44, 0.18, 2.50, 0.28, 1)
    ab(5.24, 0.0, 0.92, 0.08, 1.55, 0.36, 1)  # grille
    # Divided side windows (6 crisp bays each side!)
    for bay in range(6):
        wx_b = -3.85 + bay * 1.54
        ab(wx_b, 1.24, 1.64, 1.32, 0.06, 0.90, 2)
        ab(wx_b, -1.24, 1.64, 1.32, 0.06, 0.90, 2)
    # Front windshield + destination board + rear window + mirrors
    ab(5.21, 0.0, 1.54, 0.09, 2.26, 1.02, 2)
    ab(5.22, 0.0, 2.60, 0.08, 1.75, 0.24, 1)
    ab(-5.21, 0.0, 1.66, 0.09, 1.98, 0.78, 2)
    for my_s in (-1.34, 1.34):
        ab(4.98, my_s, 1.88, 0.16, 0.18, 0.42, 1)
    # Headlights & taillights
    for ly_s in (-0.86, 0.86):
        ab(5.27, ly_s, 0.82, 0.06, 0.36, 0.18, 5)
        ab(-5.27, ly_s, 0.82, 0.06, 0.34, 0.20, 6)
    # Wheels with bright silver rim hubs
    for wx in (-3.15, 3.15):
        for wy in (-1.20, 1.20):
            rw = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.50, radius2=0.50, depth=0.30)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((wx, wy, 0.50)) @ Euler((math.pi * 0.5, 0.0, 0.0)).to_matrix().to_4x4(), verts=rw["verts"])
            for f in bm.faces:
                if all(v in rw["verts"] for v in f.verts):
                    f.material_index = 1
            rh = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.25, radius2=0.25, depth=0.33)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((wx, wy, 0.50)) @ Euler((math.pi * 0.5, 0.0, 0.0)).to_matrix().to_4x4(), verts=rh["verts"])
            for f in bm.faces:
                if all(v in rh["verts"] for v in f.verts):
                    f.material_index = 4
    bm.normal_update()
    me = bpy.data.meshes.new("Mesh_CIT_Bus_v6")
    bm.to_mesh(me)
    bm.free()
    for m in (m_yel, m_blk, m_gls, m_wht, m_sil, m_hl, m_tl, m_blu):
        me.materials.append(m)
    _VEHICLE_MESHES["bus"] = me
    return me


def _get_car_mesh(color=(0.75, 0.77, 0.80, 1.0)) -> bpy.types.Mesh:
    key = f"car_{color[0]:.2f}_{color[1]:.2f}_{color[2]:.2f}"
    if key in _VEHICLE_MESHES and _VEHICLE_MESHES[key].name in bpy.data.meshes:
        return _VEHICLE_MESHES[key]
    m_body = make_pbr_mat(f"Car_Paint_{key}", color, rough=0.22, metal=0.52, spec=0.88)
    m_gls = make_pbr_mat("Car_Glass", (0.05, 0.08, 0.11, 1.0), rough=0.06, spec=0.95)
    m_tir = make_pbr_mat("Car_Tire", (0.06, 0.06, 0.07, 1.0), rough=0.85)
    m_sil = make_pbr_mat("Car_Rim_Silver", (0.76, 0.78, 0.80, 1.0), rough=0.25, metal=0.90)
    m_hl = make_pbr_mat("Car_Headlight", (0.98, 0.96, 0.86, 1.0), rough=0.14)
    m_tl = make_pbr_mat("Car_Taillight", (0.84, 0.08, 0.08, 1.0), rough=0.20)
    bm = bmesh.new()

    def ab(px, py, pz, bx, by, bz, mi):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector((px + v.co.x * bx, py + v.co.y * by, pz + (v.co.z + 0.5) * bz))
        for f in bm.faces:
            if all(v in r["verts"] for v in f.verts):
                f.material_index = mi

    ab(0.0, 0.0, 0.22, 4.22, 1.74, 0.54, 0)  # lower chassis
    ab(-0.22, 0.0, 0.76, 2.28, 1.54, 0.54, 1)  # greenhouse glass
    ab(-0.24, 0.0, 1.28, 1.74, 1.48, 0.09, 0)  # roof cap
    ab(2.12, 0.0, 0.24, 0.10, 1.66, 0.20, 2)  # front bumper
    ab(-2.12, 0.0, 0.24, 0.10, 1.66, 0.20, 2)  # rear bumper
    for ly_s in (-0.60, 0.60):
        ab(2.13, ly_s, 0.54, 0.06, 0.34, 0.14, 4)
        ab(-2.13, ly_s, 0.56, 0.06, 0.34, 0.14, 5)
    for my_s in (-0.88, 0.88):
        ab(0.55, my_s, 0.78, 0.18, 0.14, 0.12, 0)
    for wx in (-1.30, 1.30):
        for wy in (-0.82, 0.82):
            rw = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.31, radius2=0.31, depth=0.20)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((wx, wy, 0.31)) @ Euler((math.pi * 0.5, 0.0, 0.0)).to_matrix().to_4x4(), verts=rw["verts"])
            for f in bm.faces:
                if all(v in rw["verts"] for v in f.verts):
                    f.material_index = 2
            rh = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.17, radius2=0.17, depth=0.23)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((wx, wy, 0.31)) @ Euler((math.pi * 0.5, 0.0, 0.0)).to_matrix().to_4x4(), verts=rh["verts"])
            for f in bm.faces:
                if all(v in rh["verts"] for v in f.verts):
                    f.material_index = 3
    bm.normal_update()
    me = bpy.data.meshes.new(f"Mesh_{key}_v6")
    bm.to_mesh(me)
    bm.free()
    for m in (m_body, m_gls, m_tir, m_sil, m_hl, m_tl):
        me.materials.append(m)
    _VEHICLE_MESHES[key] = me
    return me


def _get_motorcycle_mesh() -> bpy.types.Mesh:
    if "moto" in _VEHICLE_MESHES and _VEHICLE_MESHES["moto"].name in bpy.data.meshes:
        return _VEHICLE_MESHES["moto"]
    m_frm = make_pbr_mat("Moto_Paint", (0.12, 0.14, 0.18, 1.0), rough=0.30, metal=0.55)
    m_tir = make_pbr_mat("Moto_Tire", (0.06, 0.06, 0.07, 1.0), rough=0.85)
    m_chr = make_pbr_mat("Moto_Chrome", (0.80, 0.82, 0.84, 1.0), rough=0.18, metal=0.95)
    bm = bmesh.new()
    for wx in (-0.65, 0.65):
        rw = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.30, radius2=0.30, depth=0.11)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((wx, 0.0, 0.30)) @ Euler((math.pi * 0.5, 0.0, 0.0)).to_matrix().to_4x4(), verts=rw["verts"])
        for f in bm.faces:
            if all(v in rw["verts"] for v in f.verts):
                f.material_index = 1
    for px, py, pz, bx, by, bz, mi in (
        (0.0, 0.0, 0.35, 1.15, 0.24, 0.35, 2),
        (0.18, 0.0, 0.72, 0.52, 0.28, 0.24, 0),
        (-0.32, 0.0, 0.68, 0.62, 0.24, 0.12, 1),
        (0.54, 0.0, 0.92, 0.08, 0.66, 0.08, 2),
    ):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector((px + v.co.x * bx, py + v.co.y * by, pz + (v.co.z + 0.5) * bz))
        for f in bm.faces:
            if all(v in r["verts"] for v in f.verts):
                f.material_index = mi
    bm.normal_update()
    me = bpy.data.meshes.new("Mesh_Motorcycle_v6")
    bm.to_mesh(me)
    bm.free()
    for m in (m_frm, m_tir, m_chr):
        me.materials.append(m)
    _VEHICLE_MESHES["moto"] = me
    return me


def add_vehicle(
    kind: str,
    name: str,
    cx: float,
    cy: float,
    z0: float = 0.0,
    rot_z: float = 0.0,
    color=(0.75, 0.77, 0.80, 1.0),
    col: str = "Vehicles",
) -> bpy.types.Object:
    """Place an instanced bus, car, or motorcycle."""
    if kind == "bus":
        mesh = _get_bus_mesh()
    elif kind == "motorcycle":
        mesh = _get_motorcycle_mesh()
    else:
        mesh = _get_car_mesh(color)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (cx, cy, z0)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    return link_obj(obj, col)


def place_rebar_cluster(
    name: str,
    cx: float,
    cy: float,
    z0: float,
    sx: float,
    sy: float,
    floors_built: int = 2,
    col: str = "Buildings",
) -> list[bpy.types.Object]:
    m_con = make_pbr_mat("UC_Raw_Concrete", (0.56, 0.54, 0.50, 1.0), rough=0.92, noise_scale=3.0, noise_amt=0.14)
    m_reb = make_pbr_mat("UC_Rust_Rebar", (0.34, 0.19, 0.11, 1.0), rough=0.72, metal=0.6)
    fh = 3.4
    out: list[bpy.types.Object] = []
    for f in range(floors_built):
        fz = z0 + f * fh
        out.append(add_box(f"{name}_Slab_{f}", cx, cy, fz + fh - 0.22, sx, sy, 0.22, m_con, col=col))
        for ix in (cx - sx * 0.45, cx, cx + sx * 0.45):
            for iy in (cy - sy * 0.42, cy + sy * 0.42):
                out.append(add_box(f"{name}_Col_{f}_{ix:.0f}_{iy:.0f}", ix, iy, fz, 0.42, 0.42, fh, m_con, col=col))
    top_z = z0 + floors_built * fh
    bm = bmesh.new()
    for ix in (cx - sx * 0.45, cx, cx + sx * 0.45):
        for iy in (cy - sy * 0.42, cy + sy * 0.42):
            for dx, dy in ((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12)):
                r = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.025, radius2=0.02, depth=2.3)
                for v in r["verts"]:
                    v.co += Vector((ix + dx, iy + dy, top_z + 1.15))
    me = bpy.data.meshes.new(f"{name}_Rebar")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(f"{name}_Rebar", me)
    obj.data.materials.append(m_reb)
    out.append(link_obj(obj, col))
    return out


def place_hv_pylon(name: str, cx: float, cy: float, z0: float = 0.0, h: float = 28.0, col: str = "Landmarks") -> bpy.types.Object:
    m_st = make_pbr_mat("HV_Pylon_Steel", (0.52, 0.54, 0.56, 1.0), rough=0.45, metal=0.85)
    bm = bmesh.new()

    def strut(p1, p2, r=0.11):
        v = Vector(p2) - Vector(p1)
        ln = v.length
        if ln < 0.05:
            return
        mid = (Vector(p1) + Vector(p2)) * 0.5
        q = Vector((0, 0, 1)).rotation_difference(v.normalized())
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=r, radius2=r, depth=ln)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4(), verts=ret["verts"])

    levels = [(0.0, 3.8), (6.5, 2.7), (13.0, 1.8), (19.5, 1.2), (24.5, 0.85), (h, 0.35)]
    for i in range(len(levels) - 1):
        z1, w1 = levels[i]
        z2, w2 = levels[i + 1]
        c1 = [(cx - w1, cy - w1, z0 + z1), (cx + w1, cy - w1, z0 + z1), (cx + w1, cy + w1, z0 + z1), (cx - w1, cy + w1, z0 + z1)]
        c2 = [(cx - w2, cy - w2, z0 + z2), (cx + w2, cy - w2, z0 + z2), (cx + w2, cy + w2, z0 + z2), (cx - w2, cy + w2, z0 + z2)]
        for k in range(4):
            strut(c1[k], c2[k], 0.14)
            strut(c2[k], c2[(k + 1) % 4], 0.09)
            strut(c1[k], c2[(k + 1) % 4], 0.07)
            strut(c1[(k + 1) % 4], c2[k], 0.07)
    for az, span in ((18.5, 6.2), (23.2, 5.2)):
        strut((cx - span, cy, z0 + az), (cx + span, cy, z0 + az), 0.12)
        strut((cx - span, cy, z0 + az), (cx, cy, z0 + az + 1.4), 0.08)
        strut((cx + span, cy, z0 + az), (cx, cy, z0 + az + 1.4), 0.08)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(m_st)
    return link_obj(obj, col)
