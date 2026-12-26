"""Zone 3 Builder — South Strip: Podhigai Boys/Girls (G+3 Peach/Yellow Hostels),
Old Mess (E, 4F + 2025 APJ Kalam ILP banner), Apoorva Canteen, Car Parking, Bus Yard,
Tea Time Shed, Zone A-D (20 Standard Classrooms + 2026 CoEs + Pickleball), Operational New Mess & UC-MESS.
"""
from __future__ import annotations

import math
from typing import Any

from ..core_blueprint_v6 import s_rect
from ..geom_v6 import (
    add_barrel_vault_roof,
    add_box,
    add_corrugated_pitched_roof,
    add_cylinder,
    add_vehicle,
    make_facade_building,
    make_sign_quad,
    place_rebar_cluster,
)
from ..materials_v6 import (
    make_pbr_mat,
    make_tex_mat,
    mat_barrel_vault_metal,
    mat_concrete_sidewalk,
    mat_corrugated_metal,
    mat_cream_mustard,
    mat_herringbone_paver,
    mat_mustard_pilaster,
    mat_parking_asphalt,
    mat_peach_hostel,
    mat_solar_clean,
    mat_terracotta,
    mat_white_plaster,
    mat_window_cit_glass,
    mat_yellow_trim,
)
from .zone2_mainblock import instance_classroom


def build_zone3_south(bp: dict[str, Any]) -> None:
    structs = bp["structures"]
    m_pch = mat_peach_hostel()
    m_yel = mat_yellow_trim()
    m_wht = mat_white_plaster()
    m_crm = mat_cream_mustard()
    m_mus = mat_mustard_pilaster()
    m_rtop = mat_terracotta()
    m_tel = mat_window_cit_glass("Win_Teal_Z3")
    m_sol = mat_solar_clean()
    m_slv = mat_corrugated_metal("Silver_Metal_Roof", (0.72, 0.75, 0.78, 1.0))
    m_blu = make_pbr_mat("TeaTime_Blue_v6", (0.08, 0.44, 0.82, 1.0), rough=0.45, metal=0.45)
    m_swk = mat_concrete_sidewalk()
    m_pvr = mat_herringbone_paver()
    m_prk_asp = mat_parking_asphalt()
    m_paint = make_pbr_mat("Park_Line_White", (0.94, 0.94, 0.92, 1.0), rough=0.65)
    m_paint_y = make_pbr_mat("Park_Line_Yellow", (0.94, 0.74, 0.08, 1.0), rough=0.60)
    m_apoorva_s = make_tex_mat("Mat_Sign_Apoorva", "sign_canteen_apoorva.png", rough=0.36)

    # 2025-2026 Inauguration Signs!
    m_ilp = make_tex_mat("Mat_Sign_ILP_Kalam", "sign_ilp_kalam.png", rough=0.38)
    m_hcl = make_tex_mat("Mat_Sign_HCL_CoE", "sign_hcl_coe.png", rough=0.38)
    m_ai = make_tex_mat("Mat_Sign_AI_Centre", "sign_ai_centre.png", rough=0.38)
    m_tecc = make_tex_mat("Mat_Sign_TECC_Taiwan", "sign_tecc_taiwan.png", rough=0.38)
    m_kay = make_tex_mat("Mat_Sign_Kaynes_Semicon", "sign_kaynes_semicon.png", rough=0.38)
    m_nm = make_tex_mat("Mat_Sign_NewMess", "sign_new_mess.png", rough=0.38)
    m_blk_ab = make_tex_mat("Mat_Sign_BlkAB", "sign_block_ab.png", rough=0.36)
    m_blk_c = make_tex_mat("Mat_Sign_BlkC", "sign_block_c.png", rough=0.36)
    m_blk_d = make_tex_mat("Mat_Sign_BlkD", "sign_block_d.png", rough=0.36)
    m_tea_s = make_tex_mat("Mat_Sign_TeaTime", "sign_tea_time.png", rough=0.36)
    m_bmech_s = make_tex_mat("Mat_Sign_BusMech", "sign_bus_mech.png", rough=0.32, em_strength=0.22)
    m_bentry_s = make_tex_mat("Mat_Sign_BusEntry", "sign_bus_entry.png", rough=0.36)

    # === 1. Podhigai Boys (D) & Podhigai Girls (F) — G+3 peach/salmon-pink w/ yellow trim, 3D solar racks & heaters! ===
    for bid in ("H-POD-B", "H-POD-G"):
        bx, by, bsx, bsy, _ = s_rect(structs[bid])
        pref = bid.replace("-", "_")
        make_facade_building(
            pref, bx, by, 0.0, bsx, bsy, 4, 3.2,
            wall_mat=m_pch, pil_mat=m_yel, win_mat=m_tel, roof_mat=m_rtop,
            solar_mat=m_sol, sunshade_mat=m_rtop, parapet=0.85, col="Zone3_Podhigai",
            open_corridors=True, add_solar_heaters=True,
        )

    # === 2. Old Mess (E) — cream/mustard 4F + CURVED SILVER BARREL-VAULT ROOF (ported from super blend!) ===
    ex, ey, esx, esy, _ = s_rect(structs["MESS-OLD"])
    m_bvault = mat_barrel_vault_metal()
    make_facade_building(
        "MESS_OLD", ex, ey, 0.0, esx, esy, 4, 3.8,
        wall_mat=m_crm, pil_mat=m_mus, win_mat=m_tel, roof_mat=None,
        parapet=0.4, col="Zone3_MessOld", hollow_gf=True,
    )
    add_barrel_vault_roof("MESS_OLD_BarrelVault", ex, ey, 15.2, esx, esy, 3.6, m_bvault, axis="Y", col="Zone3_MessOld", segs=22)
    make_sign_quad("Sign_ILP_Kalam", ex, ey + esy * 0.5 + 0.36, 13.0, 9.6, 1.85, math.pi, m_ilp, col="Signage")
    # Colorful ground-floor Old Mess pillars & SS dining tables
    m_cols = [
        make_pbr_mat("OM_Purple", (0.38, 0.16, 0.42, 1.0), rough=0.62),
        make_pbr_mat("OM_Lime", (0.38, 0.78, 0.08, 1.0), rough=0.62),
        make_pbr_mat("OM_Yellow", (0.94, 0.78, 0.06, 1.0), rough=0.62),
        make_pbr_mat("OM_Orange", (0.90, 0.32, 0.12, 1.0), rough=0.62),
    ]
    m_ss = make_pbr_mat("OM_SS_Table", (0.76, 0.78, 0.80, 1.0), rough=0.22, metal=0.92)
    k = 0
    for px in (-esx * 0.25, 0.0, esx * 0.25):
        for py in (-esy * 0.28, 0.0, esy * 0.28):
            add_box(f"MESS_OLD_Pillar_{k}", ex + px, ey + py, 0.08, 0.62, 0.62, 3.6, m_cols[k % 4], col="Interiors")
            k += 1
    for r in range(5):
        add_box(f"MESS_OLD_Tbl_{r}", ex, ey - esy * 0.32 + r * 6.5, 0.74, 4.2, 1.1, 0.06, m_ss, col="Interiors")

    # === 3. Apoorva & C2C Small Canteen ===
    ax, ay, asx, asy, _ = s_rect(structs["CAN-APR"])
    add_box("CAN_APR_Body", ax, ay, 0.0, asx, asy, 3.4, m_crm, col="Zone3_Apoorva")
    add_corrugated_pitched_roof("CAN_APR_Roof", ax, ay, 3.4, asx + 0.5, asy + 0.5, 1.25, m_slv, axis="X", col="Zone3_Apoorva", add_vents=True)
    make_sign_quad("CAN_APR_Sign", ax, ay + asy * 0.5 + 0.14, 2.85, 7.6, 1.25, math.pi, m_apoorva_s, col="Signage")

    # === 4. Zone A-D (4-Wing Courtyard enclosing Ground-Level Pickleball Court + 20 Classrooms + 4x 2026 CoE Signs!) ===
    abx, aby, absx, absy, _ = s_rect(structs["ACA-ABCD"])
    # Outer wings (North/South depth 8.2m, West/East width 9.2m) enclosing open 35.1m x 12.6m courtyard!
    wt_ns, wt_ew = 8.2, 9.2
    for part, px_a, py_a, psx_a, psy_a in (
        ("ACA_ABCD_North", abx, aby + absy * 0.5 - wt_ns * 0.5, absx, wt_ns),
        ("ACA_ABCD_South", abx, aby - absy * 0.5 + wt_ns * 0.5, absx, wt_ns),
        ("ACA_ABCD_West", abx - absx * 0.5 + wt_ew * 0.5, aby, wt_ew, absy - 2 * wt_ns),
        ("ACA_ABCD_East", abx + absx * 0.5 - wt_ew * 0.5, aby, wt_ew, absy - 2 * wt_ns),
    ):
        make_facade_building(
            part, px_a, py_a, 0.0, psx_a, psy_a, 4, 3.6,
            wall_mat=m_crm, pil_mat=m_wht, win_mat=m_tel, roof_mat=m_rtop,
            solar_mat=m_sol, sunshade_mat=m_wht, col="Zone3_ZoneAB",
        )
    # Ground-level courtyard floor + crisp green/blue Pickleball court inside Blocks A-B-C-D!
    m_pb_ln = make_pbr_mat("PB_Line_White", (0.95, 0.95, 0.94, 1.0), rough=0.5)
    m_pb_gr = make_pbr_mat("PB_Surround_Green", (0.12, 0.42, 0.24, 1.0), rough=0.72)
    m_pb_bl = make_pbr_mat("PB_Blue", (0.14, 0.42, 0.68, 1.0), rough=0.58)
    m_pb_post = make_pbr_mat("PB_NetPost_Dark", (0.12, 0.14, 0.16, 1.0), rough=0.4, metal=0.8)
    add_box("ACA_ABCD_CourtyardSlab", abx, aby, 0.01, absx - 2 * wt_ew + 0.4, absy - 2 * wt_ns + 0.4, 0.04, m_pvr, col="Zone3_ZoneAB", uv_tile=(2.0, 2.0))
    # Rooftop stair/lift penthouses on ACA-ABCD corners
    for p_nm, px_p, py_p in (("NW", abx - 19.0, aby + 10.4), ("SE", abx + 19.0, aby - 10.4)):
        add_box(f"ACA_ABCD_StairTower_{p_nm}", px_p, py_p, 14.4, 4.6, 4.2, 2.8, m_crm, col="Zone3_ZoneAB")
        add_box(f"ACA_ABCD_StairTowerCap_{p_nm}", px_p, py_p, 17.2, 5.0, 4.6, 0.20, m_wht, col="Zone3_ZoneAB")
    add_box("ACA_ABCD_PB_Surround", abx, aby, 0.05, 18.0, 10.2, 0.04, m_pb_gr, col="Zone3_ZoneAB")
    add_box("ACA_ABCD_Pickleball", abx, aby, 0.09, 13.4, 6.1, 0.03, m_pb_bl, col="Zone3_ZoneAB")
    for oy_l in (-3.0, 3.0):
        add_box(f"ACA_ABCD_PB_Side_{oy_l:.0f}", abx, aby + oy_l, 0.125, 13.4, 0.09, 0.015, m_pb_ln, col="Zone3_ZoneAB")
    for ox_l in (-6.7, -2.13, 2.13, 6.7):
        add_box(f"ACA_ABCD_PB_Line_{ox_l:.1f}", abx + ox_l, aby, 0.125, 0.09, 6.1, 0.015, m_pb_ln, col="Zone3_ZoneAB")
    add_box("ACA_ABCD_PB_MidLine", abx + 4.415, aby, 0.125, 4.57, 0.08, 0.015, m_pb_ln, col="Zone3_ZoneAB")
    add_box("ACA_ABCD_PB_MidLineL", abx - 4.415, aby, 0.125, 4.57, 0.08, 0.015, m_pb_ln, col="Zone3_ZoneAB")
    add_box("ACA_ABCD_PB_Net", abx, aby, 0.16, 0.06, 6.7, 0.86, m_pb_ln, col="Zone3_ZoneAB")
    for py_post in (-3.42, 3.42):
        add_box(f"ACA_ABCD_PB_Post_{py_post:.1f}", abx, aby + py_post, 0.10, 0.12, 0.12, 0.96, m_pb_post, col="Zone3_ZoneAB")
    # Sideline benches inside Blocks A-B-C-D courtyard facing the Pickleball court
    m_pb_wood = make_pbr_mat("PB_Bench_Wood", (0.46, 0.28, 0.14, 1.0), rough=0.58)
    for bx_s in (-11.8, 11.8):
        add_box(f"ACA_ABCD_PB_BenchTop_{bx_s:.1f}", abx + bx_s, aby, 0.46, 0.55, 2.2, 0.08, m_pb_wood, col="Zone3_ZoneAB")
        add_box(f"ACA_ABCD_PB_BenchLeg_{bx_s:.1f}", abx + bx_s, aby, 0.05, 0.42, 1.8, 0.41, m_pb_post, col="Zone3_ZoneAB")
    # 20 Standard_CIT_Classroom instances inside ACA-ABCD wings (North & South wings, total 30 + 20 = 50 >= 49!)
    cidx = 0
    for f in (0, 1):
        for r, ry in ((0, aby - absy * 0.5 + wt_ns * 0.5), (1, aby + absy * 0.5 - wt_ns * 0.5)):
            for c in range(5):
                rx = abx - 19.0 + c * 9.5
                instance_classroom(f"Standard_CIT_Classroom_ABCD_{cidx}", rx, ry, f * 3.6)
                cidx += 1
    # 4 Inauguration signage banners + Block A/B/C/D wing signs on ACA-ABCD
    for nm, off_x, mat_s in (
        ("Sign_HCL_CoE", -17.5, m_hcl),
        ("Sign_AI_Centre", -5.8, m_ai),
        ("Sign_TECC_Taiwan", 5.8, m_tecc),
        ("Sign_Kaynes_Semicon", 17.5, m_kay),
    ):
        make_sign_quad(nm, abx + off_x, aby + absy * 0.5 + 0.36, 12.2, 9.2, 1.85, math.pi, mat_s, col="Signage")
    make_sign_quad("Sign_Block_AB", abx, aby + absy * 0.5 + 0.38, 8.6, 8.4, 1.5, math.pi, m_blk_ab, col="Signage")
    make_sign_quad("Sign_Block_C", abx, aby - absy * 0.5 - 0.38, 12.0, 7.6, 1.4, 0.0, m_blk_c, col="Signage")
    make_sign_quad("Sign_Block_D", abx + absx * 0.5 + 0.38, aby, 12.0, 7.6, 1.4, math.pi * 0.5, m_blk_d, col="Signage")

    # === 5. Operational New Mess (MESS-NEW, Zone B 3F) & UC-MESS ===
    mnx, mny, mnsx, mnsy, _ = s_rect(structs["MESS-NEW"])
    make_facade_building(
        "MESS_NEW", mnx, mny, 0.0, mnsx, mnsy, 3, 4.0,
        wall_mat=m_crm, pil_mat=m_mus, win_mat=m_tel, roof_mat=None,
        parapet=0.4, col="Zone3_ZoneAB", entrance_canopy=True,
    )
    add_corrugated_pitched_roof("MESS_NEW_SilverRoof", mnx, mny, 12.0, mnsx + 0.6, mnsy + 0.6, 2.5, m_slv, axis="X", col="Zone3_ZoneAB", add_vents=True)
    make_sign_quad("Sign_NewMess_Operational", mnx, mny + mnsy * 0.5 + 0.36, 10.2, 11.0, 2.0, math.pi, m_nm, col="Signage")

    ux, uy, usx, usy, _ = s_rect(structs["UC-MESS"])
    place_rebar_cluster("UC_MESS", ux, uy, 0.0, usx * 0.92, usy * 0.92, floors_built=1, col="Zone3_ZoneAB")
    # Active construction site props: blue safety hoarding, stacked brick pallets, yellow scaffolding & sand mound!
    m_brk = make_pbr_mat("UC_Brick_Stack", (0.64, 0.24, 0.16, 1.0), rough=0.88)
    m_snd_m = make_pbr_mat("UC_Sand_Mound", (0.72, 0.60, 0.40, 1.0), rough=0.92)
    m_tarp = make_pbr_mat("UC_Blue_Tarp", (0.06, 0.34, 0.72, 1.0), rough=0.62)
    add_box("UC_MESS_BrickPallet", ux - usx * 0.32, uy + usy * 0.28, 0.0, 2.2, 1.4, 1.15, m_brk, col="Zone3_ZoneAB")
    add_box("UC_MESS_SandMound", ux + usx * 0.30, uy + usy * 0.24, 0.0, 3.6, 2.8, 1.10, m_snd_m, col="Zone3_ZoneAB")
    add_box("UC_MESS_Hoarding_N", ux, uy + usy * 0.46, 0.0, usx * 0.85, 0.12, 1.9, m_tarp, col="Zone3_ZoneAB")

    # === 6. Tea Time Cafeteria, Car Parking, Bus Yard, Bus Mechanic Shed & Bus Entrance ===
    ttx, tty, ttsx, ttsy, _ = s_rect(structs["JNC-TEA"])
    m_cafe_dk = make_pbr_mat("Cafe_DarkSteel", (0.14, 0.16, 0.18, 1.0), rough=0.40, metal=0.80)
    add_box("JNC_TEA_Slab", ttx, tty + 0.8, 0.0, ttsx + 1.4, ttsy + 3.2, 0.14, m_pvr, col="Zone3_ZoneAB", uv_tile=(1.6, 1.6))
    add_box("JNC_TEA_Shed", ttx, tty, 0.14, ttsx, ttsy, 3.05, m_blu, col="Zone3_ZoneAB")
    add_corrugated_pitched_roof("JNC_TEA_Roof", ttx, tty + 0.6, 3.19, ttsx + 0.8, ttsy + 2.8, 0.72, m_slv, axis="X", col="Zone3_ZoneAB")
    for sgn_t in (-1, 1):
        add_cylinder(f"JNC_TEA_Post_{sgn_t}", ttx + sgn_t * (ttsx * 0.44), tty + ttsy * 0.5 + 1.65, 0.14, 0.06, 2.95, m_cafe_dk, col="Zone3_ZoneAB", segs=8)
    add_box("JNC_TEA_Counter", ttx, tty + ttsy * 0.5 + 0.12, 0.14, ttsx * 0.78, 0.55, 1.02, m_yel, col="Zone3_ZoneAB")
    make_sign_quad("Sign_TeaTime_Cafeteria", ttx, tty + ttsy * 0.5 + 0.22, 2.65, 5.4, 0.98, math.pi, m_tea_s, col="Signage")

    pcx, pcy, pcsx, pcsy, _ = s_rect(structs["PRK-CAR"])
    add_box("PRK_CAR_Pad", pcx, pcy, 0.01, pcsx, pcsy, 0.05, m_prk_asp, col="Zone3_Parking", uv_tile=(6.0, 6.0))
    for i_l in range(7):
        lx_p = pcx - 16.8 + i_l * 5.6
        add_box(f"PRK_CAR_LineN_{i_l}", lx_p, pcy + 5.0, 0.062, 0.14, 5.6, 0.008, m_paint, col="Zone3_Parking")
        add_box(f"PRK_CAR_LineS_{i_l}", lx_p, pcy - 6.0, 0.062, 0.14, 5.6, 0.008, m_paint, col="Zone3_Parking")
    car_cols = [(0.88, 0.88, 0.86, 1.0), (0.16, 0.18, 0.22, 1.0), (0.68, 0.12, 0.12, 1.0), (0.34, 0.44, 0.56, 1.0)]
    for i in range(12):
        add_vehicle("car", f"PRK_Car_{i}", pcx - 14.0 + (i % 6) * 5.6, pcy - 6.0 + (i // 6) * 11.0, 0.06, rot_z=math.pi * 0.5, color=car_cols[i % 4])

    pbx, pby, pbsx, pbsy, _ = s_rect(structs["PRK-BUS"])
    add_box("PRK_BUS_Pad", pbx, pby, 0.01, pbsx, pbsy, 0.05, m_prk_asp, col="Zone3_Parking", uv_tile=(8.0, 8.0))
    for c_l in range(4):
        add_box(f"PRK_BUS_Lane_{c_l}", pbx - 23.8 + c_l * 15.5, pby, 0.062, 0.18, pbsy * 0.82, 0.008, m_paint_y, col="Zone3_Parking")
    bc = 0
    for c in range(3):
        for r in range(9):
            add_vehicle("bus", f"Yard_Bus_{bc}", pbx - 16.0 + c * 15.5, pby - 32.0 + r * 7.8, 0.06, rot_z=0.0)
            bc += 1

    # Dedicated CIT Bus Mechanic Shed right beside the Bus Yard (user annotation #22!)
    m_mech_wall = make_pbr_mat("BusMech_GreyWall", (0.62, 0.64, 0.66, 1.0), rough=0.70, normal_tex="pbr_stucco_nrm.png", uv_scale=(1.0, 1.0))
    m_mech_roof = mat_corrugated_metal("BusMech_BlueRoof", (0.14, 0.38, 0.64, 1.0), rough=0.42, metal=0.60)
    m_mech_sh = mat_corrugated_metal("BusMech_Shutter", (0.30, 0.32, 0.36, 1.0), rough=0.48, metal=0.76)
    m_tire = make_pbr_mat("Mech_Tire_Black", (0.06, 0.06, 0.07, 1.0), rough=0.88)
    m_tool = make_pbr_mat("Mech_Tool_Red", (0.76, 0.12, 0.10, 1.0), rough=0.38, metal=0.45)
    bmx, bmy = -154.0, -252.0
    add_box("BUS_MECH_SHED_Slab", bmx, bmy, 0.0, 11.2, 26.8, 0.16, m_swk, col="Zone3_Parking")
    add_box("BUS_MECH_SHED_BackWall", bmx - 5.1, bmy, 0.16, 0.35, 25.6, 5.2, m_mech_wall, col="Zone3_Parking")
    add_box("BUS_MECH_SHED_WallN", bmx, bmy + 12.6, 0.16, 10.4, 0.35, 5.2, m_mech_wall, col="Zone3_Parking")
    add_box("BUS_MECH_SHED_WallS", bmx, bmy - 12.6, 0.16, 10.4, 0.35, 5.2, m_mech_wall, col="Zone3_Parking")
    add_corrugated_pitched_roof("BUS_MECH_SHED_Roof", bmx, bmy, 5.36, 11.2, 26.8, 1.75, m_mech_roof, axis="Y", col="Zone3_Parking", add_vents=True)
    for pi_m in range(4):
        py_m = bmy - 11.7 + pi_m * 7.8
        add_box(f"BUS_MECH_SHED_Col_{pi_m}", bmx + 5.1, py_m, 0.16, 0.36, 0.36, 5.2, m_cafe_dk, col="Zone3_Parking")
    for bi_s in range(3):
        add_box(f"BUS_MECH_SHED_BayShutter_{bi_s}", bmx + 5.1, bmy - 7.8 + bi_s * 7.8, 3.0, 0.18, 6.2, 2.35, m_mech_sh, col="Zone3_Parking")
        add_cylinder(f"BUS_MECH_TireStack_{bi_s}", bmx + 3.6, bmy - 9.8 + bi_s * 7.8, 0.16, 0.50, 0.95, m_tire, col="Zone3_Parking", segs=12)
    add_box("BUS_MECH_ToolBench", bmx - 3.6, bmy + 4.5, 0.16, 1.1, 3.6, 0.95, m_tool, col="Zone3_Parking")
    make_sign_quad("Sign_Bus_Mechanic_Shed", bmx + 5.75, bmy, 4.45, 9.4, 1.50, math.pi * 0.5, m_bmech_s, col="Signage")

    # Explicit Bus Entrance Gate north-west of Bus Yard (user annotation #5!)
    bgx, bgy = -132.0, -162.0
    for sgn, nm in ((-1, "W"), (1, "E")):
        add_box(f"GATE_BUS_Plinth_{nm}", bgx + sgn * 5.2, bgy, 0.0, 1.55, 1.55, 0.45, m_cafe_dk, col="Zone3_Parking")
        add_box(f"GATE_BUS_Pillar_{nm}", bgx + sgn * 5.2, bgy, 0.45, 1.2, 1.2, 4.2, m_wht, col="Zone3_Parking")
        add_box(f"GATE_BUS_Cap_{nm}", bgx + sgn * 5.2, bgy, 4.65, 1.48, 1.48, 0.20, m_yel, col="Zone3_Parking")
    add_box("GATE_BUS_Beam", bgx, bgy, 4.05, 11.8, 1.35, 0.80, m_yel, col="Zone3_Parking")
    add_box("GATE_BUS_Boom", bgx - 0.6, bgy + 0.85, 0.95, 7.6, 0.10, 0.10, m_tool, col="Zone3_Parking")
    make_sign_quad("Sign_Bus_Entrance", bgx, bgy + 0.72, 4.46, 8.4, 1.15, math.pi, m_bentry_s, col="Signage")

    # Queue of yellow CIT buses exiting along RD-BUS-EXIT toward Back Gate!
    bpts = bp["roads"]["RD-BUS-EXIT"]["points_m"]
    for i in range(1, min(len(bpts) - 2, 8)):
        p1, p2 = bpts[i], bpts[i + 1]
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        add_vehicle("bus", f"ExitQueue_Bus_{i}", (p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5, 0.03, rot_z=ang)
