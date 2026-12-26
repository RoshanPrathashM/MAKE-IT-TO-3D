"""Zone 2 Builder — Main Block M & C, M-C Central Courtyard Staircase + 2 Araucarias,
Reflection Pond/Bridge/Statue, NW Diesel Generator/STP & Verified Key Interiors.

Creates shared collection `Standard_CIT_Classroom` (66 sq.m) and places 30 instances inside ACA-C!
Also builds hollow GF interiors in ACA-M: Kavery Hall (312 sq.m), Pennai Hall (132 sq.m),
Bharani Hall (106 sq.m), and EEE Electrical Machines Lab (`CIT/EEE/EM/WT/007`).
"""
from __future__ import annotations

import math
from typing import Any

import bpy

from ..core_blueprint_v6 import s_rect
from ..geom_v6 import (
    add_box,
    add_corrugated_pitched_roof,
    add_cylinder,
    get_or_create_collection,
    link_obj,
    make_facade_building,
    make_sign_quad,
    place_tree,
)
from ..materials_v6 import (
    make_glass_mat,
    make_pbr_mat,
    make_tex_mat,
    make_water_mat,
    mat_brushed_ss,
    mat_corrugated_metal,
    mat_cream_mustard,
    mat_herringbone_paver,
    mat_mustard_pilaster,
    mat_sandstone,
    mat_solar_clean,
    mat_terracotta,
    mat_terracotta_accent,
    mat_white_plaster,
    mat_window_cit_glass,
)


def create_standard_classroom_collection() -> bpy.types.Collection:
    """Create one reusable 66 sq.m (8.0m x 7.6m) Standard_CIT_Classroom collection template."""
    existing = bpy.data.collections.get("Standard_CIT_Classroom")
    if existing is not None:
        return existing
    col = bpy.data.collections.new("Standard_CIT_Classroom")
    # Do NOT link template collection directly into scene (keep hidden template for pure instances!)
    m_flr = make_pbr_mat("Cls_Tile_Floor", (0.76, 0.74, 0.69, 1.0), rough=0.35)
    m_brd = make_pbr_mat("Cls_GreenBoard", (0.06, 0.24, 0.14, 1.0), rough=0.65)
    m_wud = make_pbr_mat("Cls_Desk_Wood", (0.48, 0.30, 0.16, 1.0), rough=0.55)
    m_met = make_pbr_mat("Cls_Frame_Dark", (0.14, 0.15, 0.16, 1.0), rough=0.45, metal=0.7)
    m_wal = make_pbr_mat("Cls_Dais_Cream", (0.90, 0.87, 0.80, 1.0), rough=0.70)

    def _add(nm, px, py, z0, sx, sy, sz, mat):
        me = bpy.data.meshes.new(nm)
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z = (v.co.z + 0.5) * sz
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        o.location = (px, py, z0)
        o.data.materials.append(mat)
        col.objects.link(o)

    _add("StdCls_Flr", 0.0, 0.0, 0.02, 7.6, 7.0, 0.05, m_flr)
    _add("StdCls_Board", 0.0, 3.3, 1.0, 3.8, 0.08, 1.25, m_brd)
    _add("StdCls_BoardTray", 0.0, 3.24, 0.94, 3.8, 0.10, 0.06, m_met)
    _add("StdCls_Dais", 0.0, 2.6, 0.07, 4.4, 1.2, 0.14, m_wal)
    _add("StdCls_Podium", -1.45, 2.45, 0.21, 0.72, 0.52, 0.98, m_wud)
    _add("StdCls_NoticeBoard", 3.65, 0.2, 1.25, 0.06, 1.8, 1.1, m_wud)
    # Ceiling fan + LED tube lights
    _add("StdCls_FanRod", 0.0, 0.0, 2.95, 0.05, 0.05, 0.55, m_met)
    _add("StdCls_FanHub", 0.0, 0.0, 2.90, 0.24, 0.24, 0.08, m_met)
    _add("StdCls_FanBlade1", 0.0, 0.0, 2.92, 1.25, 0.12, 0.03, m_wal)
    _add("StdCls_FanBlade2", 0.0, 0.0, 2.92, 0.12, 1.25, 0.03, m_wal)
    m_led = make_pbr_mat("Cls_LED_Tube", (0.98, 0.99, 1.0, 1.0), rough=0.2, emission=(0.98, 0.99, 1.0), em_strength=2.5)
    for lx_l in (-1.9, 1.9):
        _add(f"StdCls_LED_{lx_l:.1f}", lx_l, 0.0, 3.38, 0.10, 1.35, 0.05, m_led)
    for r in range(4):
        for c in (-1.9, 0.0, 1.9):
            dy = 1.15 - r * 1.38
            _add(f"StdCls_Desk_{r}_{c:.0f}", c, dy, 0.70, 1.52, 0.45, 0.05, m_wud)
            _add(f"StdCls_Leg_{r}_{c:.0f}", c, dy, 0.07, 1.38, 0.38, 0.63, m_met)
            _add(f"StdCls_Bench_{r}_{c:.0f}", c, dy - 0.48, 0.43, 1.52, 0.30, 0.05, m_wud)
    return col


def instance_classroom(name: str, cx: float, cy: float, z0: float, rot_z: float = 0.0, col: str = "Interiors") -> bpy.types.Object:
    tpl = create_standard_classroom_collection()
    empty = bpy.data.objects.new(name, None)
    empty.instance_type = "COLLECTION"
    empty.instance_collection = tpl
    empty.location = (cx, cy, z0)
    empty.rotation_euler = (0.0, 0.0, rot_z)
    return link_obj(empty, col)


def _add_area_light(name: str, loc: tuple[float, float, float], energy: float = 650.0, size: float = 2.6, color=(1.0, 0.98, 0.93)) -> None:
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    bpy.context.scene.collection.objects.link(lo)


def build_zone2_mainblock(bp: dict[str, Any]) -> None:
    structs = bp["structures"]
    m_wht = mat_white_plaster()
    m_crm = mat_cream_mustard()
    m_mus = mat_mustard_pilaster()
    m_rtop = mat_terracotta()
    m_snd = mat_sandstone()
    m_pvr = mat_herringbone_paver()
    m_ss = mat_brushed_ss()
    m_tel = mat_window_cit_glass("Win_Teal_CIT_v6")
    m_sky = make_glass_mat("Atrium_BlueGlass_v6", tint=(0.10, 0.44, 0.80, 1.0), rough=0.06, alpha=0.52)
    m_sol = mat_solar_clean()
    m_tera_acc = mat_terracotta_accent()
    m_grn_s = make_tex_mat("MainM_Rooftop_GreenSign", "real_rooftop_green_cit_sign.png", rough=0.38)
    m_hdr = make_tex_mat("MainM_Header_Sign", "sign_main_m_header_clean.png", rough=0.34)
    m_plq = make_tex_mat("Statue_Tamil_Plaque", "sign_statue_plaque_clean.png", rough=0.22, spec=0.75)
    m_mos = make_pbr_mat("Pond_Blue_Mosaic", (0.04, 0.34, 0.48, 1.0), rough=0.20, spec=0.78, noise_scale=18.0, noise_amt=0.16)
    m_wat = make_water_mat("Pond_Water_Turq", (0.03, 0.40, 0.50, 1.0), rough=0.03, alpha=0.46)
    m_gld = make_pbr_mat("Statue_Gold", (0.90, 0.68, 0.22, 1.0), rough=0.34, metal=0.78)
    m_gld_dark = make_pbr_mat("Statue_Bronze_Dark", (0.38, 0.26, 0.12, 1.0), rough=0.36, metal=0.88)
    m_gran_blk = make_pbr_mat("Statue_BlackGranite", (0.08, 0.085, 0.095, 1.0), rough=0.22, spec=0.72)
    m_garland = make_pbr_mat("Statue_Garland", (0.94, 0.48, 0.10, 1.0), rough=0.75)
    m_gen = make_pbr_mat("Diesel_Gen_Green", (0.06, 0.52, 0.28, 1.0), rough=0.38, metal=0.55)
    m_blu_sh = make_pbr_mat("Utility_Blue_Shed", (0.08, 0.48, 0.82, 1.0), rough=0.45, metal=0.45)

    # === 1. ACA-M (White 3F w/ hollow GF for Kavery, Pennai, Bharani, EEE Lab!) ===
    mx, my, msx, msy, _ = s_rect(structs["ACA-M"])
    m_h = 3 * 3.8  # 11.4m
    make_facade_building(
        "ACA_M", mx, my, 0.0, msx, msy, 3, 3.8,
        wall_mat=m_wht, pil_mat=m_wht, win_mat=m_tel, roof_mat=m_rtop,
        solar_mat=m_sol, sunshade_mat=m_wht, parapet=0.95, col="Zone2_MainBlock",
        add_ac=True, bay_step=4.5, hollow_gf=True,
    )
    # Clean unclipped green rooftop box sign on WEST parapet of ACA-M (web_0019!)
    add_box("ACA_M_RoofSign_Frame", mx - msx * 0.42, my + msy * 0.46, m_h + 0.95, 5.4, 0.48, 3.3, m_wht, col="Signage")
    make_sign_quad("ACA_M_RoofSign_Panel", mx - msx * 0.42, my + msy * 0.46 + 0.26, m_h + 2.60, 5.2, 3.1, math.pi, m_grn_s, col="Signage")

    # Entrance Portico on NORTH face of ACA-M + Recessed Wood Double Doors + Plinth/Capital Columns!
    px0, py0 = mx + 2.0, my + msy * 0.5 + 2.2
    m_door = make_pbr_mat("M_Lobby_WoodDoor", (0.34, 0.18, 0.09, 1.0), rough=0.48)
    m_lobby = make_pbr_mat("M_Lobby_Recess", (0.10, 0.11, 0.13, 1.0), rough=0.72)
    m_hge = make_pbr_mat("MiniGarden_Hedge", (0.10, 0.32, 0.08, 1.0), rough=0.80)
    m_flw_m = make_pbr_mat("MiniGarden_Bloom", (0.88, 0.36, 0.14, 1.0), rough=0.70)
    add_box("ACA_M_Portico_Deck", px0, py0, 0.0, 15.6, 4.4, 0.42, m_snd, col="Zone2_MainBlock")
    add_box("ACA_M_Lobby_DarkWall", px0, my + msy * 0.5 + 0.08, 0.42, 10.6, 0.18, 3.8, m_lobby, col="Zone2_MainBlock")
    add_box("ACA_M_Lobby_DoubleDoor", px0, my + msy * 0.5 + 0.19, 0.42, 3.2, 0.10, 2.55, m_door, col="Zone2_MainBlock")
    add_box("ACA_M_Portico_Fascia", px0, py0 + 1.85, 4.35, 16.2, 0.72, 1.35, m_wht, col="Zone2_MainBlock")
    add_box("ACA_M_Portico_Roof", px0, py0, 4.25, 16.2, 4.5, 0.32, m_wht, col="Zone2_MainBlock")
    make_sign_quad("ACA_M_Portico_Header", px0, py0 + 2.24, 5.02, 14.2, 1.15, math.pi, m_hdr, col="Signage")
    for ci, ox in enumerate((-6.8, -4.4, -2.1, 2.1, 4.4, 6.8)):
        add_box(f"ACA_M_ColPlinth_{ci}", px0 + ox, py0 + 1.65, 0.42, 0.74, 0.74, 0.38, m_snd, col="Zone2_MainBlock")
        add_cylinder(f"ACA_M_Portico_Col_{ci}", px0 + ox, py0 + 1.65, 0.80, 0.28, 3.20, m_wht, col="Zone2_MainBlock", segs=16)
        add_box(f"ACA_M_ColCap_{ci}", px0 + ox, py0 + 1.65, 4.00, 0.72, 0.72, 0.28, m_wht, col="Zone2_MainBlock")
    # Signature CIT Main Block burnt-orange/terracotta parapet band & central 3-bay vertical accent!
    add_box("ACA_M_TerracottaBand_N", mx, my + msy * 0.5 + 0.14, m_h - 0.18, msx + 0.25, 0.38, 0.42, m_tera_acc, col="Zone2_MainBlock")
    add_box("ACA_M_TerracottaAccent_L", mx + 2.0 - 6.8, my + msy * 0.5 + 0.12, 4.3, 0.65, 0.34, m_h - 4.3, m_tera_acc, col="Zone2_MainBlock")
    add_box("ACA_M_TerracottaAccent_R", mx + 2.0 + 6.8, my + msy * 0.5 + 0.12, 4.3, 0.65, 0.34, m_h - 4.3, m_tera_acc, col="Zone2_MainBlock")
    # Crenellated cornice cap over entrance portico
    for c_i in range(9):
        add_box(f"ACA_M_PorticoDentil_{c_i}", px0 - 6.4 + c_i * 1.6, py0 + 2.05, 5.70, 0.72, 0.38, 0.26, m_tera_acc, col="Zone2_MainBlock")
    # Mini Garden flanking beds directly in front of Main Block M portico (#17 Left & #18 Right!)
    for sgn, nm in ((-1, "W"), (1, "E")):
        gbx = px0 + sgn * 10.6
        add_box(f"ACA_M_MiniGarden_Border_{nm}", gbx, py0 + 6.4, 0.0, 5.8, 7.6, 0.36, m_pvr, col="Zone2_MainBlock", uv_tile=(1.6, 1.6))
        add_box(f"ACA_M_MiniGarden_Cap_{nm}", gbx, py0 + 6.4, 0.36, 6.0, 7.8, 0.08, m_wht, col="Zone2_MainBlock")
        add_box(f"ACA_M_MiniGarden_Hedge_{nm}", gbx, py0 + 6.4, 0.44, 4.8, 6.6, 0.48, m_hge, col="Zone2_MainBlock")
        for bi_m, by_m in enumerate((-1.8, 0.0, 1.8)):
            add_cylinder(f"ACA_M_GardenShrub_{nm}_{bi_m}", gbx + sgn * 0.9, py0 + 6.4 + by_m, 0.85, 0.62, 0.52, m_flw_m if bi_m % 2 == 0 else m_hge, col="Zone2_MainBlock", segs=12)
        place_tree("palm", gbx - sgn * 0.8, py0 + 8.6, 0.44, scale=0.88, col="Foliage")
        add_cylinder(f"ACA_M_GardenBollard_{nm}", gbx - sgn * 2.5, py0 + 3.0, 0.36, 0.10, 0.72, m_gran_blk, col="Zone2_MainBlock", segs=10)

    # Turquoise Reflection Pond + HOLLOW 4-Wall Stepped Granite Coping + Arched Bridge + Sculpted Bust!
    pond_y = py0 + 6.8  # ~ -88.8m matching blueprint note!
    add_box("ACA_M_Pond_BaseFloor", px0, pond_y, 0.0, 15.6, 7.6, 0.14, m_snd, col="Zone2_MainBlock")
    add_box("ACA_M_Pond_Mosaic", px0, pond_y, 0.14, 14.1, 6.1, 0.06, m_mos, col="Zone2_MainBlock")
    # 4 hollow perimeter rim walls + coping caps (so the turquoise water & mosaic shine clearly inside!)
    for rnm, rx_o, ry_o, rsx, rsy in (
        ("N", 0.0, 3.40, 15.6, 0.80), ("S", 0.0, -3.40, 15.6, 0.80),
        ("W", -7.40, 0.0, 0.80, 6.00), ("E", 7.40, 0.0, 0.80, 6.00),
    ):
        add_box(f"ACA_M_Pond_Rim_{rnm}", px0 + rx_o, pond_y + ry_o, 0.14, rsx, rsy, 0.34, m_snd, col="Zone2_MainBlock")
        add_box(f"ACA_M_Pond_CopingCap_{rnm}", px0 + rx_o, pond_y + ry_o, 0.48, rsx + 0.14, rsy + 0.14, 0.10, m_wht, col="Zone2_MainBlock")
    add_box("ACA_M_Pond_Water", px0, pond_y, 0.38, 14.0, 6.0, 0.06, m_wat, col="Zone2_MainBlock")

    # Stepped granite statue island + pedestal + CLEAN unobstructed plaque (bollards pushed strictly to outer corners!)
    st_x, st_y = px0 + 1.5, pond_y
    add_box("ACA_M_Statue_Island", st_x, st_y, 0.12, 3.6, 3.6, 0.48, m_gran_blk, col="Zone2_MainBlock")
    add_box("ACA_M_Statue_Step", st_x, st_y, 0.60, 2.2, 2.2, 0.22, m_wht, col="Zone2_MainBlock")
    add_box("ACA_M_Statue_PlinthBase", st_x, st_y, 0.82, 1.38, 1.38, 0.18, m_gran_blk, col="Zone2_MainBlock")
    add_box("ACA_M_Statue_Plinth", st_x, st_y, 1.00, 1.12, 1.12, 1.28, m_wht, col="Zone2_MainBlock")
    add_box("ACA_M_Statue_PlinthCap", st_x, st_y, 2.28, 1.28, 1.28, 0.14, m_gran_blk, col="Zone2_MainBlock")
    make_sign_quad("ACA_M_Statue_Plaque", st_x, st_y + 0.58, 1.64, 0.82, 1.12, math.pi, m_plq, col="Signage")

    # Sculpted Bronze/Gold Bust of Thiru. R.V. Parthasarathy (shoulders, shawl, lapel, collar, neck, head, hair, glasses, garland!)
    add_box("ACA_M_Statue_BustBase", st_x, st_y, 2.42, 0.72, 0.42, 0.14, m_gld_dark, col="Zone2_MainBlock")
    add_box("ACA_M_Statue_Torso", st_x, st_y, 2.56, 0.68, 0.34, 0.48, m_gld, col="Zone2_MainBlock")
    add_cylinder("ACA_M_Statue_Shoulder_L", st_x - 0.30, st_y, 2.72, 0.17, 0.32, m_gld, col="Zone2_MainBlock", segs=16, r_top=0.14)
    add_cylinder("ACA_M_Statue_Shoulder_R", st_x + 0.30, st_y, 2.72, 0.17, 0.32, m_gld, col="Zone2_MainBlock", segs=16, r_top=0.14)
    add_box("ACA_M_Statue_Shawl", st_x, st_y + 0.04, 2.60, 0.74, 0.38, 0.16, m_gld_dark, col="Zone2_MainBlock")
    add_cylinder("ACA_M_Statue_Garland", st_x, st_y + 0.09, 2.86, 0.24, 0.08, m_garland, col="Zone2_MainBlock", segs=18, r_top=0.22)
    add_cylinder("ACA_M_Statue_Neck", st_x, st_y, 3.04, 0.11, 0.14, m_gld, col="Zone2_MainBlock", segs=16, r_top=0.10)
    # Sculpted head (smooth UV sphere via bpy/bmesh)
    import bpy, bmesh
    bm_hd = bmesh.new()
    bmesh.ops.create_uvsphere(bm_hd, u_segments=20, v_segments=14, radius=0.19)
    for v in bm_hd.verts:
        v.co.z *= 1.18
        v.co.x *= 0.90
        if v.co.y > 0.05 and v.co.z > -0.02 and v.co.z < 0.08:
            v.co.y += 0.022  # subtle nose/brow relief
    bmesh.ops.recalc_face_normals(bm_hd, faces=bm_hd.faces)
    for f in bm_hd.faces:
        f.smooth = True
    me_hd = bpy.data.meshes.new("ACA_M_Statue_Head_Mesh")
    bm_hd.to_mesh(me_hd)
    bm_hd.free()
    me_hd.materials.append(m_gld)
    obj_hd = bpy.data.objects.new("ACA_M_Statue_Head", me_hd)
    obj_hd.location = (st_x, st_y, 3.36)
    link_obj(obj_hd, "Zone2_MainBlock")
    # Hair cap
    add_cylinder("ACA_M_Statue_Hair", st_x, st_y - 0.02, 3.48, 0.17, 0.11, m_gld_dark, col="Zone2_MainBlock", segs=16, r_top=0.11)

    for bx in (-1.62, 1.62):
        for by in (-1.62, 1.62):
            add_cylinder(f"ACA_M_StBollard_{bx:.1f}_{by:.1f}", st_x + bx, st_y + by, 0.60, 0.045, 0.80, m_ss, col="Zone2_MainBlock", segs=10)
            add_cylinder(f"ACA_M_StBollardCap_{bx:.1f}_{by:.1f}", st_x + bx, st_y + by, 1.40, 0.06, 0.08, m_gld, col="Zone2_MainBlock", segs=10)

    # Upgraded Arched Footbridge with curved red-sandstone stringers & smooth twin handrails
    br_x = px0 - 2.6
    for s_i in range(13):
        t = s_i / 12.0
        by = pond_y - 3.8 + t * 7.6
        arch_z = 0.48 + 0.62 * math.sin(t * math.pi)
        add_box(f"ACA_M_Bridge_Deck_{s_i}", br_x, by, arch_z, 2.35, 0.68, 0.14, m_pvr, col="Zone2_MainBlock")
        for rx in (-1.16, 1.16):
            add_box(f"ACA_M_Bridge_Stringer_{s_i}_{rx:.1f}", br_x + rx, by, arch_z - 0.10, 0.14, 0.72, 0.30, m_snd, col="Zone2_MainBlock")
            add_cylinder(f"ACA_M_Bridge_Post_{s_i}_{rx:.1f}", br_x + rx, by, arch_z + 0.14, 0.032, 0.90, m_ss, col="Zone2_MainBlock", segs=10)
            add_box(f"ACA_M_Bridge_Rail_{s_i}_{rx:.1f}", br_x + rx, by, arch_z + 1.00, 0.06, 0.70, 0.055, m_ss, col="Zone2_MainBlock")
            add_box(f"ACA_M_Bridge_MidRail_{s_i}_{rx:.1f}", br_x + rx, by, arch_z + 0.56, 0.04, 0.70, 0.04, m_ss, col="Zone2_MainBlock")

    # Curved blue-glass skylight atrium connecting M & C
    add_box("ACA_M_Atrium_Glass", mx - 1.5, -116.55, 0.0, 12.0, 8.7, m_h + 1.4, m_sky, col="Zone2_MainBlock")
    add_box("ACA_M_Atrium_Roof", mx - 1.5, -116.55, m_h + 1.4, 12.6, 9.0, 0.35, m_blu_sh, col="Zone2_MainBlock")

    # === Open Veranda / Covered Corridors on Main Block M (South courtyard face + North portico wings) ===
    for f_i in (0, 1, 2):
        fz_c = f_i * 3.8
        # South courtyard-facing continuous balcony corridor along ACA-M
        add_box(f"ACA_M_CorridorSlab_S_{f_i}", mx, my - msy * 0.5 - 1.05, fz_c, msx, 2.1, 0.20, m_wht, col="Zone2_MainBlock")
        if f_i > 0:
            add_box(f"ACA_M_CorridorRail_S_{f_i}", mx, my - msy * 0.5 - 2.02, fz_c + 0.20, msx, 0.14, 1.05, m_wht, col="Zone2_MainBlock")
    for ci_c in range(11):
        cx_p = mx - msx * 0.46 + ci_c * (msx * 0.092)
        add_box(f"ACA_M_CorridorCol_S_{ci_c}", cx_p, my - msy * 0.5 - 1.98, 0.0, 0.32, 0.32, m_h, m_wht, col="Zone2_MainBlock")

    # Sheltered Covered Walkway Corridor linking Main Block C <-> Podhigai D / Old Mess E / Podhigai F (y=-167.5)
    m_cov_r = make_pbr_mat("CoveredWalk_Metal", (0.28, 0.42, 0.48, 1.0), rough=0.45, metal=0.65)
    add_box("ACA_C_CoveredCorridor_Floor", 30.84, -167.5, 0.02, 72.0, 3.2, 0.10, m_snd, col="Zone2_MainBlock")
    add_box("ACA_C_CoveredCorridor_Roof", 30.84, -167.5, 3.15, 72.4, 3.6, 0.14, m_cov_r, col="Zone2_MainBlock")
    for wp_i in range(13):
        wx_p = -3.0 + wp_i * 5.6
        for wy_s in (-1.45, 1.45):
            add_cylinder(f"ACA_C_CovPost_{wp_i}_{wy_s:.1f}", wx_p, -167.5 + wy_s, 0.12, 0.09, 3.05, m_wht, col="Zone2_MainBlock", segs=10)

    # === Key Verified Interiors inside ACA-M ===
    # Kavery Hall (GF, 312 sq.m)
    m_red = make_pbr_mat("Hall_Stage_Red", (0.48, 0.06, 0.08, 1.0), rough=0.72)
    m_org = make_pbr_mat("Hall_Chair_Orange", (0.90, 0.36, 0.07, 1.0), rough=0.45)
    m_blu = make_pbr_mat("Hall_Chair_Blue", (0.10, 0.32, 0.76, 1.0), rough=0.45)
    m_tile = make_pbr_mat("Hall_Tile_Floor", (0.80, 0.76, 0.70, 1.0), rough=0.30)
    m_scr = make_pbr_mat("Hall_Screen", (0.94, 0.95, 0.96, 1.0), rough=0.35, emission=(0.8, 0.85, 0.95), em_strength=0.35)
    add_box("Kavery_Floor", mx - 24.0, my, 0.06, 19.5, 13.0, 0.08, m_tile, col="Interiors")
    add_box("Kavery_Stage", mx - 31.0, my, 0.14, 3.2, 11.0, 0.42, m_red, col="Interiors")
    for r in range(5):
        for c in range(4):
            add_box(f"Kavery_Seat_{r}_{c}", mx - 27.0 + r * 2.2, my - 4.2 + c * 2.8, 0.14, 0.9, 2.0, 0.62, m_blu, col="Interiors")
    _add_area_light("Kavery_LED", (mx - 24.0, my, 3.5), energy=650.0, size=3.0)

    # Pennai Hall (1F, 132 sq.m — iconic orange chairs + red stage backdrop!)
    add_box("Pennai_Floor", mx - 6.0, my, 3.85, 12.0, 11.0, 0.08, m_tile, col="Interiors")
    add_box("Pennai_Stage", mx - 6.0, my + 4.3, 3.93, 10.6, 1.9, 0.36, m_red, col="Interiors")
    add_box("Pennai_Backdrop", mx - 6.0, my + 5.15, 4.29, 10.4, 0.12, 2.8, m_red, col="Interiors")
    add_box("Pennai_Screen", mx - 6.0, my + 5.05, 4.80, 3.6, 0.06, 2.1, m_scr, col="Interiors")
    for r in range(5):
        for c in range(6):
            ox = mx - 6.0 - 3.6 + c * 1.44
            oy = my + 1.9 - r * 1.15
            add_box(f"Pennai_Seat_{r}_{c}", ox, oy, 3.93, 0.48, 0.46, 0.46, m_org, col="Interiors")
            add_box(f"Pennai_Back_{r}_{c}", ox, oy - 0.21, 4.39, 0.46, 0.06, 0.42, m_org, col="Interiors")
    _add_area_light("Pennai_LED", (mx - 6.0, my, 7.2), energy=650.0, size=2.6)

    # Bharani Hall (1F, 106 sq.m)
    add_box("Bharani_Floor", mx + 12.0, my, 3.85, 11.0, 9.6, 0.08, m_tile, col="Interiors")
    add_box("Bharani_Stage", mx + 12.0, my + 3.8, 3.93, 8.8, 1.6, 0.32, m_red, col="Interiors")
    for r in range(4):
        for c in range(4):
            add_box(f"Bharani_Seat_{r}_{c}", mx + 9.0 + c * 2.0, my + 1.5 - r * 1.4, 3.93, 0.55, 0.55, 0.72, m_org, col="Interiors")

    # EEE Electrical Machines Lab (`CIT/EEE/EM/WT/007` — mustard-yellow sides + emerald-green back wall!)
    m_em = make_pbr_mat("EEE_Emerald_Wall", (0.04, 0.74, 0.14, 1.0), rough=0.62)
    m_yl = make_pbr_mat("EEE_Yellow_Wall", (0.94, 0.76, 0.04, 1.0), rough=0.62)
    m_mt = make_pbr_mat("EEE_Motor_Teal", (0.28, 0.56, 0.50, 1.0), rough=0.38, metal=0.65)
    ex0, ey0 = mx + 22.0, my
    add_box("EEE_Lab_Floor", ex0, ey0, 0.06, 16.0, 11.5, 0.08, m_tile, col="Interiors")
    add_box("EEE_Lab_BackEmerald", ex0 + 7.7, ey0, 0.14, 0.22, 11.2, 3.4, m_em, col="Interiors")
    add_box("EEE_Lab_SideYellow", ex0, ey0 + 5.6, 0.14, 15.6, 0.22, 3.4, m_yl, col="Interiors")
    for r in range(2):
        for c in range(3):
            add_box(f"EEE_Lab_Plinth_{r}_{c}", ex0 - 4.5 + c * 4.2, ey0 - 2.6 + r * 4.6, 0.14, 2.2, 1.2, 0.85, m_wht, col="Interiors")
            add_cylinder(f"EEE_Lab_Motor_{r}_{c}", ex0 - 4.5 + c * 4.2, ey0 - 2.6 + r * 4.6, 0.99, 0.34, 1.2, m_mt, col="Interiors")
    _add_area_light("EEE_Lab_LED", (ex0, ey0, 3.45), energy=650.0, size=3.0)

    # === 2. ACA-C (4F Warm Cream + Bold Mustard-Yellow Pilasters, 2 Tennis Voids + 30 Classrooms!) ===
    cx_c, cy_c, csx, csy, _ = s_rect(structs["ACA-C"])
    wt = 9.2
    for part, px_c, py_c, psx, psy in (
        ("ACA_C_North", cx_c, cy_c + csy * 0.5 - wt * 0.5, csx, wt),
        ("ACA_C_South", cx_c, cy_c - csy * 0.5 + wt * 0.5, csx, wt),
        ("ACA_C_West", cx_c - csx * 0.5 + wt * 0.5, cy_c, wt, csy - 2 * wt),
        ("ACA_C_CenterSpine", cx_c, cy_c, wt * 0.9, csy - 2 * wt),
        ("ACA_C_East", cx_c + csx * 0.5 - wt * 0.5, cy_c, wt, csy - 2 * wt),
    ):
        make_facade_building(
            part, px_c, py_c, 0.0, psx, psy, 4, 3.6,
            wall_mat=m_crm, pil_mat=m_mus, win_mat=m_tel, roof_mat=m_rtop,
            solar_mat=m_sol, sunshade_mat=m_mus, parapet=0.9, col="Zone2_MainBlock",
            bay_step=4.2, open_corridors=True,
        )
    # Rooftop stair/lift penthouses on ACA-C matching aerial courtyard photo
    for p_nm, px_t, py_t in (("W", cx_c - csx * 0.42, cy_c - 6.0), ("E", cx_c + csx * 0.42, cy_c + 6.0)):
        add_box(f"ACA_C_StairTower_{p_nm}", px_t, py_t, 14.4, 5.6, 4.8, 3.0, m_crm, col="Zone2_MainBlock")
        add_box(f"ACA_C_StairTowerCap_{p_nm}", px_t, py_t, 17.4, 6.0, 5.2, 0.22, m_mus, col="Zone2_MainBlock")
    # 2 inner courtyard tennis courts
    m_crt = make_pbr_mat("Court_Tennis_Concrete", (0.24, 0.38, 0.44, 1.0), rough=0.72)
    for vi, vx in enumerate((cx_c - csx * 0.24, cx_c + csx * 0.24)):
        add_box(f"ACA_C_Tennis_{vi}", vx, cy_c, 0.04, csx * 0.32, csy - 2 * wt - 1.5, 0.08, m_crt, col="Zone2_MainBlock")

    # 30 Standard_CIT_Classroom instances inside ACA-C (10 per floor across 3 floors!)
    idx = 0
    for f in (0, 1, 2):
        fz = f * 3.6
        for i in range(5):
            rx = cx_c - 28.0 + i * 14.0
            instance_classroom(f"Standard_CIT_Classroom_C_N_{idx}", rx, cy_c + csy * 0.5 - wt * 0.5, fz)
            idx += 1
            instance_classroom(f"Standard_CIT_Classroom_C_S_{idx}", rx, cy_c - csy * 0.5 + wt * 0.5, fz)
            idx += 1

    # === 3. MC-STAIR (Central Courtyard Granite Staircase + Twin Flanking Araucarias — 002610.png!) ===
    # Exact blueprint slot: center (44.5, -116.55), sx=13.0, sy=4.6 -> x in [38.0, 51.0], y in [-118.85, -114.25]
    m_step = make_pbr_mat("MC_Stair_Granite", (0.24, 0.25, 0.27, 1.0), rough=0.45)
    m_can = make_pbr_mat("MC_Stair_Canopy", (0.12, 0.14, 0.16, 1.0), rough=0.4, metal=0.75)
    # 16 wide granite steps ascending West (-X) from x=50.5 up to landing x=41.5
    for si in range(16):
        st_x = 50.2 - si * 0.54
        st_z = (si + 1) * 0.22
        add_box(f"MC_Central_Stair_Step_{si}", st_x, -116.55, 0.0, 0.56, 4.4, st_z, m_step, col="Zone2_Stair")
    add_box("MC_Central_Stair_Landing", 40.1, -116.55, 3.30, 3.8, 4.5, 0.28, m_step, col="Zone2_Stair")
    add_box("MC_Central_Stair_CanopyRoof", 40.1, -116.55, 6.00, 4.2, 4.5, 0.18, m_can, col="Zone2_Stair")
    # Structural support columns under MC_Central_Stair_CanopyRoof (no floating slab!)
    for cx_col in (38.3, 41.9):
        for cy_col in (-118.6, -114.5):
            add_cylinder(f"MC_Stair_CanopyCol_{cx_col:.1f}_{cy_col:.1f}", cx_col, cy_col, 3.58, 0.08, 2.42, m_ss, col="Zone2_Stair", segs=10)
    # Stainless-steel stair side handrails ascending with steps
    for si in range(0, 16, 3):
        st_x = 50.2 - si * 0.54
        st_z = (si + 1) * 0.22
        for ry in (-118.65, -114.45):
            add_cylinder(f"MC_Stair_Post_{si}_{ry:.1f}", st_x, ry, st_z, 0.03, 0.92, m_ss, col="Zone2_Stair", segs=8)
    for ry in (-118.65, -114.45):
        rail_len = math.hypot(15 * 0.54, 15 * 0.22)
        pitch = math.atan2(15 * 0.22, 15 * 0.54)
        obj_r = add_box(f"MC_Stair_Handrail_{ry:.1f}", 46.15, ry, 2.86, rail_len, 0.06, 0.055, m_ss, col="Zone2_Stair")
        obj_r.rotation_euler = (0.0, pitch, 0.0)
    # Tiny Cement House / Hut sideways (East flank) to Main Block M / Main Campus! (#21)
    m_hut_cmt = make_pbr_mat("M_Hut_Cement", (0.72, 0.70, 0.66, 1.0), rough=0.82, noise_scale=7.0, noise_amt=0.14)
    m_hut_rf = mat_corrugated_metal("M_Hut_CorrRoof", (0.58, 0.34, 0.24, 1.0), rough=0.58, metal=0.25)
    hx_m, hy_m = 75.8, -104.5
    add_box("MC_Side_CementHut_Plinth", hx_m, hy_m, 0.0, 4.6, 5.0, 0.26, m_step, col="Zone2_Stair")
    add_box("MC_Side_CementHut_Body", hx_m, hy_m, 0.26, 4.2, 4.6, 2.75, m_hut_cmt, col="Zone2_Stair")
    add_corrugated_pitched_roof("MC_Side_CementHut_Roof", hx_m, hy_m, 3.01, 4.6, 5.0, 0.85, m_hut_rf, axis="Y", col="Zone2_Stair", overhang=0.45)
    add_box("MC_Side_CementHut_Door", hx_m - 2.12, hy_m, 0.26, 0.08, 1.05, 2.10, m_door, col="Zone2_Stair")
    add_box("MC_Side_CementHut_Step", hx_m - 2.48, hy_m, 0.0, 0.62, 1.45, 0.16, m_snd, col="Zone2_Stair")
    add_box("MC_Side_CementHut_Win", hx_m + 2.12, hy_m, 1.18, 0.08, 1.10, 0.95, m_tel, col="Zone2_Stair")
    add_box("MC_Side_CementHut_Walk", 72.5, hy_m, 0.02, 4.2, 2.4, 0.06, m_pvr, col="Zone2_Stair", uv_tile=(1.6, 1.6))
    # Flanking Araucaria conifers in raised planters — strictly OUTSIDE stair tread X/Y bounds!
    for suf, ay in (("North", -113.15), ("South", -119.95)):
        add_box(f"MC_Araucaria_Planter_{suf}", 51.9, ay, 0.0, 1.5, 1.5, 0.52, m_wht, col="Zone2_Stair")
        place_tree("araucaria", 51.9, ay, 0.52, scale=0.92, col="Foliage", name=f"MC_Araucaria_{suf}")

    # === 4. M-DG-STP (NW Diesel Generator at (-11.0, -94.5), STP Tanks & NW Blue Shed!) ===
    m_stp = make_pbr_mat("STP_Concrete", (0.58, 0.58, 0.56, 1.0), rough=0.88)
    add_box("M_Diesel_Generator", -11.0, -94.5, 0.0, 4.6, 2.2, 2.4, m_gen, col="Zone2_Utility")
    add_cylinder("M_DG_Exhaust", -12.6, -94.5, 2.4, 0.14, 1.8, m_ss, col="Zone2_Utility", segs=12)
    for ti, ty_o in enumerate((-100.2, -104.2)):
        add_cylinder(f"M_STP_Tank_{ti}", -13.2, ty_o, 0.0, 1.9, 2.6, m_stp, col="Zone2_Utility", segs=18)
    add_box("M_NW_BlueShed", -13.8, -108.0, 0.0, 5.4, 3.6, 3.0, m_blu_sh, col="Zone2_Utility")
    # Royal palm row along north facade of ACA-M
    for pi in range(6):
        place_tree("palm", -5.0 + pi * 5.2, -93.8, 0.0, scale=1.0, col="Foliage")
