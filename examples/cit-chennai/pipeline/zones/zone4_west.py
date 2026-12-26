"""Zone 4 Builder — West 9F Hostels (Bhavani & Amaravathi), CITBIF, UTL-GEN (3 DG + Steam Boilers +
Overhead Pipe Bridge z>=4.5m across RD-WEST-EXIT!), KUKA Robotics Facility, Fronius, UC-LAB,
700 sq.m Central Library (hollow GF), CITAR, Xerox/Laundry, Guest House & Small Hostel Canteen.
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
    make_facade_building,
    make_sign_quad,
    place_rebar_cluster,
)
from ..materials_v6 import (
    make_glass_mat,
    make_pbr_mat,
    make_tex_mat,
    mat_brushed_ss,
    mat_corrugated_metal,
    mat_cream_mustard,
    mat_mustard_pilaster,
    mat_peach_hostel,
    mat_solar_clean,
    mat_terracotta,
    mat_white_plaster,
    mat_window_cit_glass,
    mat_yellow_trim,
)


def _add_area_light(name: str, loc: tuple[float, float, float], energy: float = 750.0, size: float = 2.6, color=(1.0, 0.98, 0.94)) -> None:
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    bpy.context.scene.collection.objects.link(lo)


def build_zone4_west(bp: dict[str, Any]) -> None:
    structs = bp["structures"]
    m_pch = mat_peach_hostel()
    m_yel = mat_yellow_trim()
    m_wht = mat_white_plaster()
    m_crm = mat_cream_mustard()
    m_mus = mat_mustard_pilaster()
    m_rtop = mat_terracotta()
    m_ss = mat_brushed_ss()
    m_tel = mat_window_cit_glass("Win_Teal_Z4")
    m_sol = mat_solar_clean()
    m_slv_c = mat_corrugated_metal("West_Corrugated_Silver", (0.68, 0.71, 0.74, 1.0))
    m_wgate_s = make_tex_mat("Mat_Sign_WestGate", "sign_gate_west_side.png", rough=0.34)
    m_gen = make_pbr_mat("UTL_DG_Green", (0.06, 0.50, 0.26, 1.0), rough=0.38, metal=0.55)
    m_blr = make_pbr_mat("UTL_Boiler_Grey", (0.42, 0.45, 0.48, 1.0), rough=0.40, metal=0.78)
    m_pipe = make_pbr_mat("UTL_Pipe_Orange", (0.86, 0.36, 0.08, 1.0), rough=0.35, metal=0.72)

    # === 1. 9-Floor Hostels: Bhavani (4 blk Boys) & Amaravathi (2 blk Girls) — warm blush-peach + terracotta! ===
    for bid in ("H-BHV", "H-AMR"):
        bx, by, bsx, bsy, _ = s_rect(structs[bid])
        pref = bid.replace("-", "_")
        make_facade_building(
            pref, bx, by, 0.0, bsx, bsy, 9, 3.1,
            wall_mat=m_pch, pil_mat=m_wht, win_mat=m_tel, roof_mat=m_rtop,
            solar_mat=m_sol, sunshade_mat=m_rtop, parapet=1.0, col="Zone4_Hostels",
            bay_step=4.4, open_corridors=True, add_solar_heaters=True,
        )
        add_box(f"{pref}_StairTower", bx, by, 27.9, 6.2, 5.4, 2.8, m_pch, col="Zone4_Hostels")
        add_box(f"{pref}_StairTowerCap", bx, by, 30.7, 6.6, 5.8, 0.22, m_wht, col="Zone4_Hostels")

    # === 2. UTL-GEN (3 Separated DG + Steam Boiler Units + Overhead Pipe Bridge z >= 4.5m to H-BHV!) ===
    ux, uy, usx, usy, _ = s_rect(structs["UTL-GEN"])
    add_box("UTL_GEN_Pad", ux, uy, 0.0, usx, usy, 0.14, make_pbr_mat("UTL_Pad", (0.56, 0.56, 0.54, 1.0), rough=0.85), col="Zone4_Utility")
    for i, ox in enumerate((-6.8, 0.0, 6.8)):
        add_box(f"UTL_GEN_Unit_{i}", ux + ox, uy - 1.4, 0.14, 4.4, 2.4, 2.55, m_gen, col="Zone4_Utility")
        add_cylinder(f"UTL_GEN_Stack_{i}", ux + ox - 1.4, uy - 1.4, 2.69, 0.14, 2.4, m_ss, col="Zone4_Utility", segs=10)
        add_cylinder(f"UTL_GEN_Boiler_{i}", ux + ox, uy + 3.2, 0.14, 1.25, 3.2, m_blr, col="Zone4_Utility", segs=14)
    # Overhead pipe bridge spanning from UTL-GEN (-190) west across RD-WEST-EXIT (-207.2) to H-BHV (-211.8)!
    # Subdivided along X so vertices exist strictly over x in [-209.2, -205.2] at z >= 4.85m!
    import bmesh
    bridge_y = uy + 1.5
    bm_pb = bmesh.new()
    segs_x = 12
    x_min, x_max = -213.0, -191.0
    for si in range(segs_x):
        xa = x_min + (x_max - x_min) * (si / segs_x)
        xb = x_min + (x_max - x_min) * ((si + 1) / segs_x)
        r = bmesh.ops.create_cube(bm_pb, size=1.0)
        for v in r["verts"]:
            v.co.x = (xa + xb) * 0.5 + v.co.x * (xb - xa)
            v.co.y = bridge_y + v.co.y * 1.15
            v.co.z = 4.85 + (v.co.z + 0.5) * 0.55
    bm_pb.normal_update()
    me_pb = bpy.data.meshes.new("UTL_GEN_PipeBridge")
    bm_pb.to_mesh(me_pb)
    bm_pb.free()
    from ..geom_v6 import link_obj
    pbo = bpy.data.objects.new("UTL_GEN_PipeBridge", me_pb)
    pbo.data.materials.append(m_pipe)
    link_obj(pbo, "Zone4_Utility")
    add_cylinder("UTL_GEN_PipeCol_E", -193.5, bridge_y, 0.14, 0.18, 4.72, m_blr, col="Zone4_Utility", segs=10)
    add_cylinder("UTL_GEN_PipeCol_W", -211.0, bridge_y, 0.14, 0.18, 4.72, m_blr, col="Zone4_Utility", segs=10)

    # === 3. KUKA Robotics CoE (hollow GF w/ orange KR arms + white SCARA glass booth + LED lights!) ===
    kx, ky, ksx, ksy, _ = s_rect(structs["COE-KUKA"])
    make_facade_building(
        "COE_KUKA", kx, ky, 0.0, ksx, ksy, 2, 4.5,
        wall_mat=m_wht, pil_mat=m_mus, win_mat=m_tel, roof_mat=m_rtop,
        sunshade_mat=m_mus, col="Zone4_CoE", hollow_gf=True,
    )
    m_org = make_pbr_mat("KUKA_Orange", (0.92, 0.30, 0.04, 1.0), rough=0.32, metal=0.25, spec=0.7)
    m_cab = make_pbr_mat("KUKA_Cab_Grey", (0.36, 0.39, 0.41, 1.0), rough=0.45, metal=0.65)
    m_gls = make_glass_mat("KUKA_Booth_Glass", tint=(0.76, 0.88, 0.92, 1.0), rough=0.05, alpha=0.28)
    m_pst = make_tex_mat("KUKA_Poster_Real", "real_kuka_poster.png", rough=0.42)
    m_flr = make_pbr_mat("KUKA_Flr", (0.78, 0.79, 0.78, 1.0), rough=0.25, spec=0.6)
    add_box("COE_KUKA_Flr", kx, ky, 0.05, ksx - 0.8, ksy - 0.8, 0.08, m_flr, col="Interiors")
    for idx, oy in enumerate((-ksy * 0.24, 0.0, ksy * 0.24)):
        add_cylinder(f"COE_KUKA_Base_{idx}", kx, ky + oy, 0.13, 0.44, 0.72, m_cab, col="Interiors")
        add_box(f"COE_KUKA_Arm1_{idx}", kx, ky + oy, 0.85, 0.36, 0.36, 1.38, m_org, col="Interiors")
        add_box(f"COE_KUKA_Arm2_{idx}", kx + 0.58, ky + oy, 2.08, 1.30, 0.26, 0.28, m_org, col="Interiors")
        add_box(f"COE_KUKA_Cab_{idx}", kx - 2.2, ky + oy, 0.13, 0.85, 0.65, 1.65, m_cab, col="Interiors")
    add_box("COE_KUKA_SCARA_Booth", kx + 5.2, ky - 4.0, 0.13, 3.2, 2.8, 2.6, m_gls, col="Interiors")
    add_box("COE_KUKA_SCARA_Arm", kx + 5.2, ky - 4.0, 1.0, 0.65, 0.45, 0.9, m_wht, col="Interiors")
    add_box("COE_KUKA_SafetyRail", kx + 2.5, ky, 0.92, 0.06, ksy * 0.68, 0.06, m_yel, col="Interiors")
    make_sign_quad("COE_KUKA_Poster", kx - 3.5, ky + ksy * 0.46, 2.25, 1.6, 2.8, 0.0, m_pst, col="Signage")
    for li, oy in enumerate((-ksy * 0.25, 0.0, ksy * 0.25)):
        _add_area_light(f"KUKA_LED_{li}", (kx, ky + oy, 4.05), energy=750.0, size=2.4)

    # === 4. Mahakavi Bharathiyar Central Library (LIB-01: 700 sq.m / 150 seats, hollow GF!) ===
    lx, ly, lsx, lsy, _ = s_rect(structs["LIB-01"])
    make_facade_building(
        "LIB_01", lx, ly, 0.0, lsx, lsy, 2, 4.0,
        wall_mat=m_crm, pil_mat=m_mus, win_mat=m_tel, roof_mat=m_rtop,
        sunshade_mat=m_mus, col="Zone4_CoE", hollow_gf=True,
    )
    m_teal = make_pbr_mat("Lib_Teal", (0.04, 0.46, 0.52, 1.0), rough=0.72)
    m_purp = make_pbr_mat("Lib_Purple", (0.32, 0.10, 0.36, 1.0), rough=0.72)
    m_sblu = make_pbr_mat("Lib_SkyBlue", (0.12, 0.46, 0.78, 1.0), rough=0.68)
    m_tile = make_pbr_mat("Lib_Tile", (0.78, 0.73, 0.65, 1.0), rough=0.22, spec=0.6)
    m_chr = make_pbr_mat("Lib_BlueChair", (0.09, 0.18, 0.52, 1.0), rough=0.45)
    m_bks = make_tex_mat("Lib_Bookshelves", "real_library_bookshelves.png", rough=0.62)
    m_ban = make_tex_mat("Lib_Banner", "real_library_banner.png", rough=0.45)
    w, d = lsx - 1.0, lsy - 1.0
    add_box("LIB_01_Floor", lx, ly, 0.05, w, d, 0.08, m_tile, col="Interiors")
    add_box("LIB_01_WallPurple", lx, ly + d * 0.47, 0.13, w, 0.22, 3.6, m_purp, col="Interiors")
    add_box("LIB_01_WallTeal", lx - w * 0.47, ly, 0.13, 0.22, d, 3.6, m_teal, col="Interiors")
    add_box("LIB_01_AlcoveSkyBlue", lx + w * 0.45, ly - d * 0.2, 0.13, 0.22, d * 0.48, 3.6, m_sblu, col="Interiors")
    make_sign_quad("LIB_01_Banner", lx, ly - d * 0.52, 3.0, min(w * 0.85, 8.5), 1.75, 0.0, m_ban, col="Signage")
    for i in range(4):
        add_box(f"LIB_01_Shelf_{i}", lx - w * 0.34 + i * 2.6, ly + d * 0.22, 0.13, 0.55, 4.2, 2.05, m_bks, col="Interiors")
    for r in range(3):
        ty = ly - d * 0.28 + r * 2.8
        tx0 = lx + w * 0.10
        add_box(f"LIB_01_Table_{r}", tx0, ty, 0.72, 3.8, 1.15, 0.06, m_wht, col="Interiors")
        for lxt in (-1.75, 1.75):
            for lyt in (-0.48, 0.48):
                add_box(f"LIB_01_TLeg_{r}_{lxt:.1f}_{lyt:.1f}", tx0 + lxt, ty + lyt, 0.13, 0.07, 0.07, 0.59, m_wht, col="Interiors")
        for sxc in (-1.2, 0.0, 1.2):
            for sy_s in (-1, 1):
                cyc = ty + sy_s * 0.82
                add_box(f"LIB_01_ChrLeg_{r}_{sxc:.0f}_{sy_s}", tx0 + sxc, cyc, 0.13, 0.44, 0.42, 0.34, m_chr, col="Interiors")
                add_box(f"LIB_01_ChrSeat_{r}_{sxc:.0f}_{sy_s}", tx0 + sxc, cyc, 0.47, 0.48, 0.46, 0.05, m_chr, col="Interiors")
                add_box(f"LIB_01_ChrBack_{r}_{sxc:.0f}_{sy_s}", tx0 + sxc, cyc + sy_s * 0.20, 0.52, 0.46, 0.05, 0.38, m_chr, col="Interiors")
    for pi in range(2):
        add_box(f"LIB_01_Copier_{pi}", lx + w * 0.38, ly - d * 0.32 + pi * 1.4, 0.13, 0.85, 0.75, 1.15, m_wht, col="Interiors")
    for li, ox in enumerate((-w * 0.24, 0.0, w * 0.24)):
        _add_area_light(f"Lib_LED_{li}", (lx + ox, ly, 3.55), energy=650.0, size=2.6)

    # === 5. Remaining West Buildings, Missing Canteen, Secondary Gate & UC-LAB ===
    for bid, fl in (("CAN-HST", 1), ("COE-BIF", 3), ("COE-FRN", 2), ("COE-CTAR", 3), ("SVC-XRX", 1), ("GST-01", 2)):
        bx, by, bsx, bsy, _ = s_rect(structs[bid])
        make_facade_building(
            bid.replace("-", "_"), bx, by, 0.0, bsx, bsy, fl, 3.6,
            wall_mat=m_wht if fl >= 2 else m_crm, pil_mat=m_mus, win_mat=m_tel,
            roof_mat=m_rtop, sunshade_mat=m_mus, col="Zone4_CoE",
        )

    # Clean architectural identification signs from user's satellite annotations!
    m_wc_s = make_tex_mat("Mat_Sign_WestCan", "sign_west_canteen.png", rough=0.36)
    m_ln_s = make_tex_mat("Mat_Sign_Laundry", "sign_laundry.png", rough=0.36)
    m_ct_s = make_tex_mat("Mat_Sign_CITAR", "sign_citar.png", rough=0.36)
    m_lb_s = make_tex_mat("Mat_Sign_Lib1F", "sign_library_1f.png", rough=0.36)
    m_gh_s = make_tex_mat("Mat_Sign_GuestH", "sign_guest_house.png", rough=0.36)

    sx_x, sy_x, _, sy_l, _ = s_rect(structs["SVC-XRX"])
    make_sign_quad("Sign_Laundry_Xerox", sx_x, sy_x + sy_l * 0.5 + 0.25, 3.1, 8.2, 1.4, math.pi, m_ln_s, col="Signage")
    cx_ct, cy_ct, _, cy_l, _ = s_rect(structs["COE-CTAR"])
    make_sign_quad("Sign_CITAR_Block", cx_ct, cy_ct + cy_l * 0.5 + 0.25, 9.6, 8.6, 1.6, math.pi, m_ct_s, col="Signage")
    make_sign_quad("Sign_Library_1F", lx, ly + lsy * 0.5 + 0.25, 6.2, 9.0, 1.5, math.pi, m_lb_s, col="Signage")
    gx_h, gy_h, _, gy_l, _ = s_rect(structs["GST-01"])
    make_sign_quad("Sign_Guest_House", gx_h, gy_h + gy_l * 0.5 + 0.25, 6.0, 8.4, 1.5, math.pi, m_gh_s, col="Signage")

    # Previously MISSING West Hostel Canteen (user annotation #1!) — full corrugated roof + veranda awning!
    wcx, wcy = -152.0, -144.0
    m_dk_st = make_pbr_mat("WestCan_DarkSteel", (0.14, 0.16, 0.18, 1.0), rough=0.40, metal=0.80)
    add_box("CAN_WEST_NEW_Slab", wcx + 0.6, wcy, 0.0, 13.0, 22.8, 0.22, m_wht, col="Zone4_CoE")
    add_box("CAN_WEST_NEW_Body", wcx, wcy, 0.22, 10.2, 20.8, 3.4, m_crm, col="Zone4_CoE")
    add_corrugated_pitched_roof("CAN_WEST_NEW_Roof", wcx + 0.4, wcy, 3.62, 11.8, 22.2, 1.35, m_slv_c, axis="Y", col="Zone4_CoE", add_vents=True)
    for pi_w in range(4):
        add_cylinder(f"CAN_WEST_VerandaPost_{pi_w}", wcx + 6.6, wcy - 9.0 + pi_w * 6.0, 0.22, 0.08, 3.35, m_dk_st, col="Zone4_CoE", segs=8)
    add_box("CAN_WEST_NEW_Counter", wcx + 5.15, wcy, 0.22, 0.55, 14.0, 1.05, m_mus, col="Zone4_CoE")
    make_sign_quad("Sign_West_Canteen", wcx + 5.65, wcy, 3.15, 7.8, 1.35, math.pi * 0.5, m_wc_s, col="Signage")

    # Secondary West Entrance Gate along SH-113 edge (user annotation #4!)
    wgr = math.radians(30.0)
    wgx, wgy = -154.0, -96.0
    for sgn, nm in ((-1, "L"), (1, "R")):
        add_box(f"GATE_WEST_Plinth_{nm}", wgx + sgn * 4.2 * math.cos(wgr), wgy + sgn * 4.2 * math.sin(wgr), 0.0, 1.45, 1.45, 0.42, m_dk_st, col="Zone4_CoE", rot_z=wgr)
        add_box(f"GATE_WEST_Pillar_{nm}", wgx + sgn * 4.2 * math.cos(wgr), wgy + sgn * 4.2 * math.sin(wgr), 0.42, 1.1, 1.1, 3.9, m_wht, col="Zone4_CoE", rot_z=wgr)
        add_box(f"GATE_WEST_Cap_{nm}", wgx + sgn * 4.2 * math.cos(wgr), wgy + sgn * 4.2 * math.sin(wgr), 4.32, 1.38, 1.38, 0.18, m_mus, col="Zone4_CoE", rot_z=wgr)
    add_box("GATE_WEST_Beam", wgx, wgy, 3.78, 9.8, 1.25, 0.72, m_mus, col="Zone4_CoE", rot_z=wgr)
    make_sign_quad("Sign_West_Gate", wgx - 0.65 * math.sin(wgr), wgy + 0.65 * math.cos(wgr), 4.14, 7.6, 1.10, wgr + math.pi, m_wgate_s, col="Signage")

    uxl, uyl, usxl, usyl, _ = s_rect(structs["UC-LAB"])
    place_rebar_cluster("UC_LAB", uxl, uyl, 0.0, usxl * 0.92, usyl * 0.92, floors_built=2, col="Zone4_CoE")
    # Active construction site props (hoarding, brick stacks, sand mound)
    add_box("UC_LAB_BrickPallet", uxl + 5.5, uyl + 6.5, 0.0, 2.2, 1.4, 1.1, make_pbr_mat("UC_Brick_Z4", (0.64, 0.24, 0.16, 1.0), rough=0.88), col="Zone4_CoE")
    add_box("UC_LAB_SandMound", uxl - 5.0, uyl + 6.2, 0.0, 3.2, 2.6, 1.0, make_pbr_mat("UC_Sand_Z4", (0.72, 0.60, 0.40, 1.0), rough=0.92), col="Zone4_CoE")
    add_box("UC_LAB_Hoarding", uxl + usxl * 0.46, uyl, 0.0, 0.12, usyl * 0.85, 1.9, make_pbr_mat("UC_Tarp_Z4", (0.06, 0.34, 0.72, 1.0), rough=0.62), col="Zone4_CoE")
    # Small Canteen opposite KUKA near Tea Time / Hostel Generator (explicitly flagged by user!)
    add_box("CAN_HST_KUKA_Opp_Body", -170.0, -173.5, 0.0, 7.2, 5.2, 3.1, m_crm, col="Zone4_CoE")
    add_box("CAN_HST_KUKA_Opp_Awning", -170.0, -170.2, 2.75, 7.6, 2.4, 0.12, make_pbr_mat("CAN_Opp_Blue", (0.08, 0.46, 0.80, 1.0), rough=0.45), col="Zone4_CoE")
    add_box("CAN_HST_KUKA_Opp_Counter", -170.0, -170.8, 0.0, 5.2, 0.75, 1.05, m_mus, col="Zone4_CoE")
