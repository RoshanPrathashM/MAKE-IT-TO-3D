"""Zone 5 Builder — East Campus: CIT Ground + Granite-Parapet Chain-Link Fence + W/E Shelters,
G1 Stationery/PET + Biotech Garden, 4 Student Huts (`HUT_0..3`), Indoor Games (`SPT-G4-INDOOR`),
Arusuvai Food Court + Attached `2,128 sq.ft` Flame Fitness Gym (glass partition, yaw=-5 deg parallel to AUD-PRT!),
OAT Granite Steps, Shri Parthasarathy Auditorium (12,000 sqft / 1,500 seats), 400-seat Mini Aud Annex,
G4 Basketball & 2 Volleyball Courts, Peach/Yellow G5/G6/G7 Hostels, Back Gate, Rear Lab Sheds & Rich Campus Foliage!
"""
from __future__ import annotations

import math
import random
from typing import Any

import bpy

from ..core_blueprint_v6 import s_rect
from ..geom_v6 import (
    add_box,
    add_chainlink_fence_segment,
    add_corrugated_pitched_roof,
    add_cylinder,
    make_facade_building,
    make_sign_quad,
    make_striped_curb_line,
    place_hv_pylon,
    place_rebar_cluster,
    place_tree,
)
from ..materials_v6 import (
    make_alpha_tex_mat,
    make_glass_mat,
    make_pbr_mat,
    make_tex_mat,
    mat_corrugated_metal,
    mat_cricket_turf,
    mat_emerald_canopy,
    mat_oat_granite,
    mat_peach_hostel,
    mat_solar_clean,
    mat_terracotta,
    mat_thatch,
    mat_white_plaster,
    mat_window_cit_glass,
    mat_yellow_trim,
)


def _rot_pt(cx: float, cy: float, lx: float, ly: float, yaw_rad: float) -> tuple[float, float]:
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
    return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)


def _add_area_light(name: str, loc: tuple[float, float, float], energy: float = 800.0, size: float = 2.8) -> None:
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = (1.0, 0.98, 0.93)
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    bpy.context.scene.collection.objects.link(lo)


def build_zone5_east(bp: dict[str, Any]) -> None:
    structs = bp["structures"]
    m_turf = mat_cricket_turf()
    m_wht = mat_white_plaster()
    m_pch = mat_peach_hostel()
    m_yel = mat_yellow_trim()
    m_rtop = mat_terracotta()
    m_eme = mat_emerald_canopy()
    m_slv = mat_corrugated_metal("Aud_Silver_Metal", (0.72, 0.75, 0.78, 1.0))
    m_shed_w = make_pbr_mat("LabShed_White", (0.84, 0.85, 0.86, 1.0), rough=0.58, normal_tex="pbr_stucco_nrm.png", uv_scale=(1.0, 1.0))
    m_shed_b = mat_corrugated_metal("LabShed_Blue", (0.12, 0.44, 0.78, 1.0), rough=0.44, metal=0.56)
    m_tel = mat_window_cit_glass("Win_Teal_Z5")
    m_navy = make_pbr_mat("Court_Navy", (0.09, 0.22, 0.44, 1.0), rough=0.68)
    m_tera = make_pbr_mat("Court_Terracotta", (0.64, 0.24, 0.18, 1.0), rough=0.72)
    m_bb_conc = make_pbr_mat("Court_BB_LightGrey", (0.66, 0.67, 0.65, 1.0), rough=0.78, normal_tex="pbr_stucco_nrm.png", uv_scale=(1.0, 1.0))
    m_vb_grass = make_pbr_mat("Court_VB_EarthGrass", (0.38, 0.42, 0.24, 1.0), rough=0.90, noise_scale=8.0, noise_amt=0.22)
    m_gb = make_pbr_mat("Ground_Granite_Bench", (0.28, 0.30, 0.32, 1.0), rough=0.26, spec=0.6)
    m_clay = make_pbr_mat("Cricket_Pitch_Clay", (0.66, 0.54, 0.36, 1.0), rough=0.90, noise_scale=12.0, noise_amt=0.14)
    m_stump = make_pbr_mat("Cricket_Stump_Wood", (0.78, 0.64, 0.42, 1.0), rough=0.65)
    m_lamp_gl = make_pbr_mat("Floodlight_Glow", (1.0, 0.98, 0.92, 1.0), rough=0.2, emission=(1.0, 0.97, 0.90), em_strength=1.8)
    m_sign_oat = make_tex_mat("Sign_OAT_Hdr", "sign_oat_header.png", rough=0.36)
    m_sign_gym_ext = make_tex_mat("Sign_FlameGym_Ext", "sign_flame_gym_ext.png", rough=0.36)
    m_sign_aru = make_tex_mat("Sign_Arusuvai_Ext", "sign_arusuvai_food.png", rough=0.36)

    # === 1. CIT GROUND + STRIPED TURF + CLAY PITCH + STUMPS + SIGHT SCREENS + FLOODLIGHTS + FENCE ===
    gx, gy, gsx, gsy, _ = s_rect(structs["SPT-GND"])
    add_box("SPT_GND_Turf", gx, gy, 0.0, gsx, gsy, 0.08, m_turf, col="Zone5_Ground", uv_tile=(18.0, 18.0))
    add_box("SPT_GND_CricketPitch", gx, gy, 0.08, 22.0, 3.2, 0.02, m_clay, col="Zone5_Ground")
    # Crisp white popping/bowling creases & wooden stumps at both ends
    for px_s in (-9.6, 9.6):
        add_box(f"SPT_GND_Crease_{px_s:.0f}", gx + px_s, gy, 0.102, 0.10, 3.1, 0.008, m_wht, col="Zone5_Ground")
        for st_y in (-0.11, 0.0, 0.11):
            add_cylinder(f"SPT_GND_Stump_{px_s:.0f}_{st_y:.2f}", gx + px_s * 1.04, gy + st_y, 0.10, 0.022, 0.71, m_stump, col="Zone5_Ground", segs=8)
    # White sight screens near E/W pitch alignment
    for ss_s in (-1, 1):
        add_box(f"SPT_GND_SightScreen_{ss_s}", gx + ss_s * 48.0, gy, 0.08, 0.35, 5.4, 3.6, m_wht, col="Zone5_Ground")
    # 4 corner stadium floodlight masts
    for fx_m in (-1, 1):
        for fy_m in (-1, 1):
            mx_fl, my_fl = gx + fx_m * (gsx * 0.48), gy + fy_m * (gsy * 0.47)
            add_cylinder(f"SPT_GND_FloodMast_{fx_m}_{fy_m}", mx_fl, my_fl, 0.08, 0.18, 13.5, m_gb, col="Zone5_Ground", segs=10, r_top=0.10)
            add_box(f"SPT_GND_FloodBank_{fx_m}_{fy_m}", mx_fl, my_fl, 13.5, 0.85, 2.2, 0.95, m_lamp_gl, col="Zone5_Ground")
    for fx_s in (-1, 1):
        for gy_o in (-16.0, 16.0):
            px, py = gx + fx_s * (gsx * 0.44), gy + gy_o
            add_cylinder(f"SPT_GND_GoalL_{px:.0f}_{py:.0f}", px, py - 3.6, 0.08, 0.06, 2.44, m_wht, col="Zone5_Ground")
            add_cylinder(f"SPT_GND_GoalR_{px:.0f}_{py:.0f}", px, py + 3.6, 0.08, 0.06, 2.44, m_wht, col="Zone5_Ground")
            add_box(f"SPT_GND_GoalBar_{px:.0f}_{py:.0f}", px, py, 2.48, 0.12, 7.3, 0.12, m_wht, col="Zone5_Ground")

    fpts = [
        (gx - gsx * 0.5, gy - gsy * 0.5), (gx + gsx * 0.5, gy - gsy * 0.5),
        (gx + gsx * 0.5, gy + gsy * 0.5), (gx - gsx * 0.5, gy + gsy * 0.5),
        (gx - gsx * 0.5, gy - gsy * 0.5),
    ]
    add_chainlink_fence_segment("Ground_Perimeter_Fence", fpts, z0=0.0, parapet_h=0.55, fence_h=2.7, col="Zone5_Ground")
    for bi in range(6):
        add_box(f"SPT_GND_Bench_{bi}", gx - gsx * 0.42 + bi * 14.0, gy + gsy * 0.5 + 1.2, 0.0, 1.6, 0.65, 0.48, m_gb, col="Zone5_Ground")

    # West & East Ground Spectator Shelters (exact names required by AC06!)
    swx, swy, swsx, swsy, _ = s_rect(structs["SPT-GND-SHELTER-W"])
    add_box("SPT_GND_Shelter_W", swx, swy, 0.0, swsx, swsy, 3.1, m_shed_w, col="Zone5_Ground")
    add_corrugated_pitched_roof("SPT_GND_Shelter_W_Roof", swx, swy, 3.1, swsx + 0.8, swsy + 0.6, 0.85, m_shed_b, axis="Y", col="Zone5_Ground")

    sex, sey, sesx, sesy, _ = s_rect(structs["SPT-GND-SHELTER-E"])
    add_box("SPT_GND_Shelter_E", sex, sey, 0.0, sesx, sesy, 3.1, m_shed_w, col="Zone5_Ground")
    add_corrugated_pitched_roof("SPT_GND_Shelter_E_Roof", sex, sey, 3.1, sesx + 0.8, sesy + 0.6, 0.85, m_shed_b, axis="Y", col="Zone5_Ground")

    # === 2. G1 Stationery/PET + Biotech Garden + 4 Student Huts (`HUT_0..3`) + Indoor Games ===
    g1x, g1y, g1sx, g1sy, _ = s_rect(structs["SVC-G1"])
    add_box("SVC_G1_Body", g1x, g1y, 0.0, g1sx, g1sy, 3.5, m_wht, col="Zone5_G1")
    add_corrugated_pitched_roof("SVC_G1_Roof", g1x, g1y, 3.5, g1sx + 0.5, g1sy + 0.5, 1.25, m_slv, axis="X", col="Zone5_G1", add_vents=True)
    m_grn = make_pbr_mat("Biotech_Garden_Soil", (0.14, 0.36, 0.10, 1.0), rough=0.86)
    for gi in range(3):
        add_box(f"G1_BiotechGarden_Bed_{gi}", g1x - 7.5 + gi * 7.5, g1y - g1sy * 0.5 - 1.8, 0.0, 5.2, 2.2, 0.42, m_wht, col="Zone5_G1")
        add_box(f"G1_BiotechGarden_Soil_{gi}", g1x - 7.5 + gi * 7.5, g1y - g1sy * 0.5 - 1.8, 0.42, 4.8, 1.8, 0.08, m_grn, col="Zone5_G1")

    hx_a, hy_a, _, _, _ = s_rect(structs["HUT-AREA"])
    m_hut = mat_thatch()
    m_hut_wood = make_pbr_mat("Hut_Bamboo_Post", (0.46, 0.30, 0.16, 1.0), rough=0.78)
    for hi in range(4):
        hx = hx_a - 6.75 + hi * 4.5
        add_cylinder(f"HUT_{hi}", hx, hy_a, 2.35, 2.15, 1.42, m_hut, col="Zone5_Huts", segs=12, r_top=0.14)
        add_cylinder(f"HUT_Seat_{hi}", hx, hy_a, 0.0, 1.38, 0.48, m_wht, col="Zone5_Huts", segs=16)
        for ppx in (-1.2, 1.2):
            for ppy in (-1.2, 1.2):
                add_cylinder(f"HUT_Post_{hi}_{ppx:.1f}_{ppy:.1f}", hx + ppx, hy_a + ppy, 0.0, 0.075, 2.35, m_hut_wood, col="Zone5_Huts")

    igx, igy, igsx, igsy, _ = s_rect(structs["SPT-G4-INDOOR"])
    add_box("SPT_G4_INDOOR_Body", igx, igy, 0.0, igsx, igsy, 3.3, m_wht, col="Zone5_G1")
    add_corrugated_pitched_roof("SPT_G4_INDOOR_Roof", igx, igy, 3.3, igsx + 0.5, igsy + 0.5, 0.95, m_shed_b, axis="X", col="Zone5_G1")

    # === 3. CAN-G2 ARUSUVAI FOOD COURT + ATTACHED `2,128 sq.ft` FLAME FITNESS GYM (yaw=-5 deg parallel to AUD-PRT!) ===
    cx, cy, sx, sy, yaw = s_rect(structs["CAN-G2"])
    cr = math.radians(yaw)
    m_deck = make_pbr_mat("Can_Deck_Green", (0.18, 0.54, 0.42, 1.0), rough=0.55)
    m_frm = make_pbr_mat("Can_Frame_Steel", (0.14, 0.34, 0.30, 1.0), rough=0.42, metal=0.8)
    m_red = make_pbr_mat("Kiosk_Red", (0.76, 0.14, 0.14, 1.0), rough=0.52)
    m_mus = make_pbr_mat("Kiosk_Mustard", (0.90, 0.70, 0.10, 1.0), rough=0.58)
    m_lime = make_pbr_mat("Gym_Lime_Wall", (0.34, 0.78, 0.06, 1.0), rough=0.62)
    m_wood = make_pbr_mat("Gym_Wood_Floor", (0.44, 0.29, 0.17, 1.0), rough=0.42)
    m_rub = make_pbr_mat("Gym_Rubber_Mat", (0.17, 0.25, 0.31, 1.0), rough=0.82)
    m_mir = make_pbr_mat("Gym_Mirror", (0.86, 0.90, 0.92, 1.0), rough=0.03, metal=0.98, spec=1.0)
    m_gls = make_glass_mat("GYM_G2_GlassPartition", tint=(0.74, 0.88, 0.90, 1.0), rough=0.06, alpha=0.34)
    m_eq = make_pbr_mat("Gym_Black_Frame", (0.09, 0.09, 0.10, 1.0), rough=0.38, metal=0.8)
    m_spin = make_pbr_mat("Gym_Spin_Red", (0.82, 0.10, 0.10, 1.0), rough=0.35, metal=0.5)
    m_lth = make_pbr_mat("Gym_Leather", (0.20, 0.14, 0.12, 1.0), rough=0.45)
    m_nirf = make_tex_mat("CAN_NIRF_Board", "real_nirf_175_board.png", rough=0.38)
    m_rest = make_tex_mat("CAN_RestRoom", "real_restroom_sign.png", rough=0.38)
    m_ex = make_tex_mat("Gym_Banner_Excuses", "real_gym_banner_excuses.png", rough=0.48)
    m_fl = make_tex_mat("Gym_Banner_Flame", "real_gym_banner_flame.png", rough=0.48)

    pastel = [
        make_pbr_mat("Can_Pink", (0.86, 0.62, 0.60, 1.0), rough=0.48, metal=0.35),
        make_pbr_mat("Can_Lav", (0.64, 0.64, 0.88, 1.0), rough=0.48, metal=0.35),
        make_pbr_mat("Can_Lime", (0.38, 0.82, 0.14, 1.0), rough=0.48, metal=0.35),
        make_pbr_mat("Can_Teal", (0.10, 0.66, 0.64, 1.0), rough=0.48, metal=0.35),
    ]

    # Canteen south dining deck + emerald canopy (posts terminate cleanly UNDER beam!)
    can_dx, can_dy = _rot_pt(cx, cy, 0.0, -sy * 0.25, cr)
    add_box("CAN_G2_Deck", can_dx, can_dy, 0.0, sx, sy * 0.45, 0.40, m_deck, col="Zone5_Canteen", rot_z=cr)
    add_box("CAN_G2_EmeraldRoof", can_dx, can_dy, 3.85, sx * 0.94, sy * 0.44, 0.12, m_eme, col="Zone5_Canteen", rot_z=cr)
    for px_i, ox in enumerate((-sx * 0.42, -sx * 0.14, sx * 0.14, sx * 0.42)):
        for py_i, oy in enumerate((-sy * 0.18, sy * 0.18)):
            ppx, ppy = _rot_pt(can_dx, can_dy, ox, oy, cr)
            add_cylinder(f"CAN_G2_Post_{px_i}_{py_i}", ppx, ppy, 0.40, 0.12, 3.34, pastel[(px_i + py_i) % 4], col="Zone5_Canteen", segs=12)
    add_box("CAN_G2_BeamF", *_rot_pt(can_dx, can_dy, 0.0, -sy * 0.18, cr), 3.74, sx * 0.92, 0.14, 0.12, m_frm, col="Zone5_Canteen", rot_z=cr)
    # Add lime/yellow back dining wall + SS canteen dining tables under emerald canopy!
    m_ss_c = make_pbr_mat("Can_SS_Tbl_v6", (0.78, 0.80, 0.82, 1.0), rough=0.22, metal=0.92)
    add_box("CAN_G2_BackWall_Lime", *_rot_pt(can_dx, can_dy, -sx * 0.10, sy * 0.21, cr), 0.40, sx * 0.70, 0.18, 1.55, m_lime, col="Zone5_Canteen", rot_z=cr)
    add_box("CAN_G2_BackWall_Mustard", *_rot_pt(can_dx, can_dy, -sx * 0.10, sy * 0.21, cr), 1.95, sx * 0.70, 0.18, 1.45, m_mus, col="Zone5_Canteen", rot_z=cr)
    for tr_i in range(2):
        for tc_i in range(3):
            tx_c, ty_c = _rot_pt(can_dx, can_dy, -sx * 0.34 + tc_i * 4.2, -1.8 + tr_i * 3.2, cr)
            add_box(f"CAN_G2_Tbl_{tr_i}_{tc_i}", tx_c, ty_c, 1.12, 2.2, 0.95, 0.06, m_ss_c, col="Zone5_Canteen", rot_z=cr)
            add_box(f"CAN_G2_TblLeg_{tr_i}_{tc_i}", tx_c, ty_c, 0.40, 1.6, 0.65, 0.72, m_frm, col="Zone5_Canteen", rot_z=cr)
    # Red/yellow snack kiosk + REST ROOM sign + NIRF 175th monolith
    kpx, kpy = _rot_pt(can_dx, can_dy, sx * 0.30, -0.5, cr)
    add_box("CAN_G2_Kiosk", kpx, kpy, 0.40, 5.2, 3.2, 2.75, m_red, col="Zone5_Canteen", rot_z=cr)
    add_box("CAN_G2_KioskBand", kpx, kpy, 1.52, 5.26, 3.26, 1.25, m_mus, col="Zone5_Canteen", rot_z=cr)
    rsx, rsy = _rot_pt(can_dx, can_dy, sx * 0.14, -sy * 0.21, cr)
    make_sign_quad("CAN_G2_RestRoomSign", rsx, rsy, 3.40, 1.15, 0.78, cr, m_rest, col="Signage")
    nx_m, ny_m = _rot_pt(cx, cy, -sx * 0.48, -sy * 0.44, cr)
    add_box("CAN_G2_NIRF_Box", nx_m, ny_m, 0.0, 2.2, 0.35, 3.4, make_pbr_mat("NIRF_Blue_v6", (0.06, 0.24, 0.64, 1.0), rough=0.4), col="Signage", rot_z=cr)
    make_sign_quad("CAN_G2_NIRF_Panel", nx_m, ny_m - 0.22, 2.25, 2.1, 1.85, cr, m_nirf, col="Signage")

    # Attached `GYM_G2` north half of CAN-G2 w/ transparent glass partition looking right into Canteen!
    gym_x, gym_y = _rot_pt(cx, cy, 0.0, sy * 0.24, cr)
    g_sx, g_sy = sx * 0.92, sy * 0.48
    add_box("GYM_G2_Floor", gym_x, gym_y, 0.06, g_sx, g_sy, 0.06, m_wood, col="Interiors", rot_z=cr)
    add_box("GYM_G2_RubberMat", *_rot_pt(gym_x, gym_y, -g_sx * 0.24, 0.0, cr), 0.12, g_sx * 0.36, g_sy - 1.0, 0.04, m_rub, col="Interiors", rot_z=cr)
    add_box("GYM_G2_WallN", *_rot_pt(gym_x, gym_y, 0.0, g_sy * 0.49, cr), 0.0, g_sx, 0.32, 4.5, m_wht, col="Zone5_Gym", rot_z=cr)
    add_box("GYM_G2_WallW", *_rot_pt(gym_x, gym_y, -g_sx * 0.49, 0.0, cr), 0.0, 0.32, g_sy, 4.5, m_lime, col="Zone5_Gym", rot_z=cr)
    add_box("GYM_G2_WallE", *_rot_pt(gym_x, gym_y, g_sx * 0.49, 0.0, cr), 0.0, 0.32, g_sy, 4.5, m_mus, col="Zone5_Gym", rot_z=cr)
    add_box("GYM_G2_DadoS", *_rot_pt(gym_x, gym_y, 0.0, -g_sy * 0.49, cr), 0.0, g_sx, 0.22, 1.15, m_lime, col="Zone5_Gym", rot_z=cr)
    add_box("GYM_G2_GlassPartition", *_rot_pt(gym_x, gym_y, 0.0, -g_sy * 0.49, cr), 1.15, g_sx, 0.06, 2.35, m_gls, col="Zone5_Gym", rot_z=cr)
    for gi_m in range(7):
        add_box(f"GYM_G2_GlassMullion_{gi_m}", *_rot_pt(gym_x, gym_y, -g_sx * 0.48 + gi_m * (g_sx * 0.16), -g_sy * 0.49, cr), 1.15, 0.09, 0.10, 2.40, m_eq, col="Zone5_Gym", rot_z=cr)
    add_corrugated_pitched_roof("GYM_G2_Roof", gym_x, gym_y, 4.5, g_sx + 0.6, g_sy + 0.6, 1.65, m_slv, axis="X", col="Zone5_Gym", rot_z=cr, add_vents=True)
    # Exterior Flame Fitness & Arusuvai Food Court fascia signs!
    make_sign_quad("GYM_G2_ExteriorSign", *_rot_pt(gym_x, gym_y, -g_sx * 0.505, 0.0, cr), 3.65, 8.6, 1.45, cr + math.pi * 0.5, m_sign_gym_ext, col="Signage")
    make_sign_quad("CAN_G2_ExteriorSign", *_rot_pt(can_dx, can_dy, 0.0, -sy * 0.22, cr), 3.85, 9.2, 1.25, cr, m_sign_aru, col="Signage")
    add_box("GYM_G2_MirrorWall", *_rot_pt(gym_x, gym_y, 0.0, g_sy * 0.45, cr), 0.25, g_sx * 0.78, 0.05, 2.1, m_mir, col="Interiors", rot_z=cr)
    make_sign_quad("GYM_G2_BannerExcuses", *_rot_pt(gym_x, gym_y, -g_sx * 0.18, g_sy * 0.42, cr), 3.1, 6.0, 1.6, cr, m_ex, col="Signage")
    make_sign_quad("GYM_G2_BannerFlame", *_rot_pt(gym_x, gym_y, g_sx * 0.22, g_sy * 0.42, cr), 3.1, 3.8, 1.6, cr, m_fl, col="Signage")
    for i in range(4):
        mx_g, my_g = _rot_pt(gym_x, gym_y, -g_sx * 0.30 + i * (g_sx * 0.18), -0.8, cr)
        add_box(f"GYM_G2_MachBase_{i}", mx_g, my_g, 0.12, 1.15, 1.45, 0.08, m_eq, col="Interiors", rot_z=cr)
        add_box(f"GYM_G2_MachStack_{i}", mx_g, my_g + 0.48, 0.20, 0.52, 0.30, 1.72, m_eq, col="Interiors", rot_z=cr)
        add_box(f"GYM_G2_MachSeatPost_{i}", mx_g, my_g - 0.30, 0.20, 0.12, 0.12, 0.34, m_eq, col="Interiors", rot_z=cr)
        add_box(f"GYM_G2_MachSeat_{i}", mx_g, my_g - 0.30, 0.52, 0.44, 0.46, 0.10, m_lth, col="Interiors", rot_z=cr)
    for b in range(3):
        spx, spy = _rot_pt(gym_x, gym_y, g_sx * 0.20 + b * 1.15, g_sy * 0.20, cr)
        add_box(f"GYM_G2_Spin_{b}", spx, spy, 0.12, 0.52, 1.15, 0.85, m_spin, col="Interiors", rot_z=cr)
    # Exposed dark steel ceiling trusses inside Flame Fitness Studio (matches flame_fitness_studio_1.jpg!)
    for tr_i in range(5):
        tx_g, ty_g = _rot_pt(gym_x, gym_y, -g_sx * 0.38 + tr_i * (g_sx * 0.19), 0.0, cr)
        add_box(f"GYM_G2_TrussChord_{tr_i}", tx_g, ty_g, 4.34, 0.12, g_sy - 0.6, 0.14, m_eq, col="Interiors", rot_z=cr)
    for li, ox in enumerate((-g_sx * 0.25, 0.0, g_sx * 0.25)):
        lx_g, ly_g = _rot_pt(gym_x, gym_y, ox, 0.0, cr)
        _add_area_light(f"Gym_LED_{li}", (lx_g, ly_g, 4.05), energy=850.0, size=2.6)

    # === 4. OAT Banded Granite Steps (in front of Gym, Gym behind/backside, Main Canteen sideways!) (#23) ===
    ox, oy, osx, osy, _ = s_rect(structs["AUD-OAT"])
    m_oat = mat_oat_granite()
    m_oat_r = make_pbr_mat("OAT_Riser_Sand", (0.76, 0.68, 0.54, 1.0), rough=0.72)
    m_oat_truss = make_pbr_mat("OAT_Stage_Truss", (0.16, 0.18, 0.22, 1.0), rough=0.38, metal=0.82)
    add_box("AUD_OAT_StageApron", ox + 5.2, oy, 0.02, 5.2, osy * 0.92, 0.22, m_oat, col="Zone5_OAT", uv_tile=(2.0, 2.0))
    for st in range(7):
        sx_step = ox + osx * 0.32 - st * 1.12
        sh_step = 0.28 + st * 0.28
        add_box(f"AUD_OAT_Step_{st}", sx_step, oy, 0.0, 1.14, osy * 0.90, sh_step, m_oat_r, col="Zone5_OAT")
        add_box(f"AUD_OAT_StepCap_{st}", sx_step, oy, sh_step, 1.18, osy * 0.90, 0.06, m_oat, col="Zone5_OAT", uv_tile=(2.0, 2.0))
    # Stage backdrop steel truss arch + crisp OAT header sign!
    for sy_t in (-osy * 0.40, osy * 0.40):
        add_box(f"AUD_OAT_TrussCol_{sy_t:.1f}", ox + 7.2, oy + sy_t, 0.22, 0.28, 0.28, 3.6, m_oat_truss, col="Zone5_OAT")
    add_box("AUD_OAT_TrussBeam", ox + 7.2, oy, 3.75, 0.30, osy * 0.84, 0.35, m_oat_truss, col="Zone5_OAT")
    make_sign_quad("AUD_OAT_HeaderSign", ox + 7.0, oy, 3.92, 7.6, 1.15, math.pi * 0.5, m_sign_oat, col="Signage")
    for sgn, nm in ((-1, "S"), (1, "N")):
        add_box(f"AUD_OAT_Flank_{nm}", ox - 0.4, oy + sgn * (osy * 0.46), 0.0, osx * 0.92, 0.48, 2.30, m_wht, col="Zone5_OAT")
        add_box(f"AUD_OAT_FlankCap_{nm}", ox - 0.4, oy + sgn * (osy * 0.46), 2.30, osx * 0.94, 0.58, 0.12, m_oat, col="Zone5_OAT")
    # Connecting walkway from OAT directly to Gym side entrance
    add_box("AUD_OAT_Gym_Link", ox + osx * 0.5 + 1.6, oy - 1.2, 0.02, 4.4, 3.2, 0.08, m_oat, col="Zone5_OAT", uv_tile=(2.0, 2.0))

    # === 5. Shri Parthasarathy Auditorium (G3: 12,000 sqft / 1,500 seats) + 400-Seat Mini Aud Annex ===
    ax, ay, asx, asy, ayaw = s_rect(structs["AUD-PRT"])
    ar = math.radians(ayaw)
    make_facade_building("AUD_PRT", ax, ay, 0.0, asx, asy, 1, 7.2, m_wht, m_yel, m_tel, None, col="Zone5_Aud", hollow_gf=True, rot_z=ar)
    add_corrugated_pitched_roof("AUD_PRT_Roof", ax, ay, 7.2, asx + 1.0, asy + 1.0, 2.75, m_slv, axis="X", col="Zone5_Aud", rot_z=ar, add_vents=True)
    m_blu = make_pbr_mat("Aud_Chair_Blue", (0.08, 0.38, 0.82, 1.0), rough=0.45)
    m_stg = make_pbr_mat("Aud_Stage_Wood", (0.30, 0.24, 0.20, 1.0), rough=0.55)
    add_box("AUD_PRT_Floor", ax, ay, 0.06, asx - 1.0, asy - 1.0, 0.08, m_wht, col="Interiors", rot_z=ar)
    add_box("AUD_PRT_Stage", *_rot_pt(ax, ay, -asx * 0.36, 0.0, ar), 0.14, 4.8, asy - 3.6, 0.95, m_stg, col="Interiors", rot_z=ar)
    for b in range(6):
        add_box(f"AUD_PRT_YelBeam_{b}", *_rot_pt(ax, ay, -asx * 0.28 + b * (asx * 0.12), 0.0, ar), 6.4, 0.45, asy - 1.2, 0.55, m_yel, col="Interiors", rot_z=ar)
    for r in range(7):
        for c in range(4):
            add_box(f"AUD_PRT_Seat_{r}_{c}", *_rot_pt(ax, ay, -asx * 0.10 + r * 3.8, -asy * 0.30 + c * 3.2, ar), 0.42, 2.4, 0.65, 0.50, m_blu, col="Interiors", rot_z=ar)
    for li, ox in enumerate((-asx * 0.22, 0.0, asx * 0.22)):
        _add_area_light(f"AUD_PRT_LED_{li}", (*_rot_pt(ax, ay, ox, 0.0, ar), 6.1), energy=1200.0, size=3.4)

    anx, any_, ansx, ansy, anyaw = s_rect(structs["AUD-PRT-ANNEX"])
    anr = math.radians(anyaw)
    make_facade_building("AUD_PRT_ANNEX", anx, any_, 0.0, ansx, ansy, 1, 6.2, m_wht, m_yel, m_tel, None, col="Zone5_Aud", hollow_gf=True, rot_z=anr)
    add_corrugated_pitched_roof("AUD_PRT_ANNEX_Roof", anx, any_, 6.2, ansx + 0.6, ansy + 0.6, 1.65, m_slv, axis="X", col="Zone5_Aud", rot_z=anr, add_vents=True)

    # === 6. G4 Basketball (light-grey concrete per Basket-Ball-1.jpg!) & 2 Outdoor Grass Volleyball Courts (Volley-Ball.jpg!) ===
    qx, qy, qsx, qsy, _ = s_rect(structs["SPT-G4"])
    add_box("SPT_G4_Outer", qx, qy, 0.02, qsx, qsy, 0.08, m_tera, col="Zone5_Courts")
    bbx = qx - qsx * 0.25
    add_box("SPT_G4_Basketball", bbx, qy, 0.08, qsx * 0.38, qsy * 0.80, 0.04, m_bb_conc, col="Zone5_Courts")
    add_box("SPT_G4_BB_MidLine", bbx, qy, 0.125, qsx * 0.38, 0.10, 0.01, m_wht, col="Zone5_Courts")
    add_cylinder("SPT_G4_BB_Circle", bbx, qy, 0.125, 1.8, 0.015, m_wht, col="Zone5_Courts", segs=24)
    m_acr_b = make_glass_mat("BB_Acrylic_Board", tint=(0.86, 0.94, 0.96, 1.0), rough=0.06, alpha=0.45)
    m_rim_o = make_pbr_mat("BB_Rim_Orange", (0.90, 0.28, 0.06, 1.0), rough=0.35, metal=0.75)
    for hy_s in (-1, 1):
        add_cylinder(f"SPT_G4_BB_Pole_{hy_s}", bbx, qy + hy_s * qsy * 0.42, 0.1, 0.09, 3.30, m_wht, col="Zone5_Courts")
        add_box(f"SPT_G4_BB_Board_{hy_s}", bbx, qy + hy_s * qsy * 0.40, 2.9, 1.8, 0.06, 1.05, m_acr_b, col="Zone5_Courts")
        add_box(f"SPT_G4_BB_Rim_{hy_s}", bbx, qy + hy_s * qsy * 0.37, 3.05, 0.48, 0.48, 0.06, m_rim_o, col="Zone5_Courts")
        add_box(f"SPT_G4_BB_Key_{hy_s}", bbx, qy + hy_s * qsy * 0.28, 0.122, 4.9, 5.8, 0.01, m_navy, col="Zone5_Courts")
    m_vnet = make_alpha_tex_mat("VolleyNet_v6", "chainlink_fence_alpha.png", rough=0.65, clip_mode=True)
    for vi, voff in enumerate((qsx * 0.12, qsx * 0.34)):
        add_box(f"SPT_G4_Volley_{vi}", qx + voff, qy, 0.08, qsx * 0.16, qsy * 0.68, 0.04, m_vb_grass, col="Zone5_Courts")
        for line_y in (-qsy * 0.33, qsy * 0.33):
            add_box(f"SPT_G4_VolleyTape_{vi}_{line_y:.1f}", qx + voff, qy + line_y, 0.122, qsx * 0.16, 0.09, 0.01, m_wht, col="Zone5_Courts")
        make_sign_quad(f"SPT_G4_VolleyNet_{vi}", qx + voff, qy, 2.15, qsx * 0.17, 0.90, 0.0, m_vnet, col="Zone5_Courts")
    add_chainlink_fence_segment("SPT_G4_Fence", [
        (qx - qsx * 0.5, qy - qsy * 0.5), (qx + qsx * 0.5, qy - qsy * 0.5),
        (qx + qsx * 0.5, qy + qsy * 0.5), (qx - qsx * 0.5, qy + qsy * 0.5),
        (qx - qsx * 0.5, qy - qsy * 0.5),
    ], z0=0.0, parapet_h=0.25, fence_h=3.2, col="Zone5_Courts")

    # === 7. G5 Vaigai, G6 Thamarabarani, G7 Palar (peach/yellow G+3 w/ 3D rooftop solar racks!) + Back Gate ===
    m_sol_z5 = mat_solar_clean()
    for bid in ("H-VAI", "H-THM", "H-PAL"):
        hx, hy, hsx, hsy, _ = s_rect(structs[bid])
        make_facade_building(
            bid.replace("-", "_"), hx, hy, 0.0, hsx, hsy, 4, 3.1,
            wall_mat=m_pch, pil_mat=m_yel, win_mat=m_tel, roof_mat=m_rtop,
            solar_mat=m_sol_z5, sunshade_mat=m_rtop, col="Zone5_Hostels", open_corridors=True, add_solar_heaters=True,
        )
    # GATE-BCK dual pillars at y=-70.6 & y=-78.6 straddling RD-BUS-EXIT!
    add_box("GATE_BCK_PillarN", 244.99, -70.6, 0.0, 4.0, 1.4, 4.4, m_wht, col="Zone5_Hostels")
    add_box("GATE_BCK_PillarS", 244.99, -78.6, 0.0, 4.0, 1.4, 4.4, m_wht, col="Zone5_Hostels")
    add_box("GATE_BCK_Beam", 244.99, -74.6, 4.1, 4.2, 9.6, 0.65, m_yel, col="Zone5_Hostels")

    # === 8. Rear Lab Sheds (LAB-ADD, LAB-BAJA — corrugated blue clerestory roof & turbine vents!) & Concrete UC Rebar ===
    for bid in ("LAB-ADD", "LAB-BAJA"):
        lx, ly, lsx, lsy, _ = s_rect(structs[bid])
        pref = bid.replace("-", "_")
        add_box(f"{pref}_Walls", lx, ly, 0.0, lsx, lsy, 3.2, m_shed_w, col="Zone5_Labs")
        add_box(f"{pref}_UpperBlueClad", lx, ly, 3.2, lsx + 0.08, lsy + 0.08, 0.95, m_shed_b, col="Zone5_Labs")
        add_corrugated_pitched_roof(f"{pref}_BlueRoof", lx, ly, 4.15, lsx + 0.6, lsy + 0.6, 1.55, m_shed_b, axis="Y", col="Zone5_Labs", add_vents=True)
    place_rebar_cluster("UC_Rear_Lab", 231.6, -133.5, 0.0, 12.0, 10.0, floors_built=2, col="Zone5_Labs")

    # Tall HV lattice steel pylon visible behind CAN-G2 / AUD-PRT
    place_hv_pylon("HV_Pylon_East", 150.0, -24.5, 0.0, h=29.0, col="Landmarks")

    # === 9. Rich Campus-Wide Organic Tree Scatter (>= 45 non-blob trees!) ===
    rng = random.Random(2026)
    # Avenue palms along RD-MAIN
    for i in range(6):
        place_tree("palm", 10.5, -16.0 - i * 8.0, 0.0, scale=rng.uniform(0.88, 1.12))
    # Shade trees bordering Ground (N, S, W, E edges, clear of fence, shelters & roads!)
    for i in range(9):
        place_tree("shade", gx - gsx * 0.44 + i * (gsx * 0.11), gy + gsy * 0.5 + 5.2, 0.0, scale=rng.uniform(0.92, 1.25), rot_z=rng.uniform(0, 6.28))
    for i in range(7):
        place_tree("shade", gx - gsx * 0.40 + i * 16.5, gy - gsy * 0.5 - 5.5, 0.0, scale=rng.uniform(0.88, 1.22), rot_z=rng.uniform(0, 6.28))
    for wy_t in (-88.0, -104.0, -146.0, -162.0):
        place_tree("shade", gx - gsx * 0.5 - 5.8, wy_t, 0.0, scale=rng.uniform(0.90, 1.20), rot_z=rng.uniform(0, 6.28))
    for ey_t in (-92.0, -158.0, -172.0):
        place_tree("shade", gx + gsx * 0.5 + 2.8, ey_t, 0.0, scale=rng.uniform(0.90, 1.20), rot_z=rng.uniform(0, 6.28))
    # Shade trees along east avenue, near Huts, Dining Hall, West Hostels & Library
    extra = [
        (78.0, -56.0), (78.0, -40.0), (78.0, -24.0), (-26.0, -34.0), (-26.0, -52.0),
        (-30.0, -72.0), (-20.0, -116.0), (195.0, -16.0), (208.0, -32.0), (222.0, -15.0),
        (-168.0, -135.0), (-168.0, -195.0), (-168.0, -255.0), (-168.0, -315.0),
        (100.0, -184.0), (120.0, -182.0), (140.0, -182.0),
    ]
    for ex_t, ey_t in extra:
        place_tree("shade", ex_t, ey_t, 0.0, scale=rng.uniform(0.85, 1.20), rot_z=rng.uniform(0, 6.28))
