"""Zone 1 Builder — Front Axis, SH 113 Setback Main Gate, HC/ATM, Temple, Dining Hall, 1m-r 15ft Fountain & Mini Park.

Follows core_blueprint_v6.py exact coordinates & yaw angles:
- GATE-MAIN at (0, -2.1), yaw=+30 deg (>=5.2m clear of RD-SH113!)
- LMK-FNT at (5.2, -70.0), radius 1.05m, height 4.57m (~15ft) seated on roundabout ring
- HC-ATM, TMP-01, DIN-DS west of RD-MAIN; PRK-MINI east of pond/statue
"""
from __future__ import annotations

import math
from typing import Any

from ..core_blueprint_v6 import s_rect
from ..geom_v6 import (
    add_box,
    add_corrugated_pitched_roof,
    add_cylinder,
    add_vehicle,
    make_sign_quad,
    make_striped_curb_line,
    place_tree,
)
from ..materials_v6 import (
    make_pbr_mat,
    make_tex_mat,
    make_water_mat,
    mat_charcoal_granite,
    mat_concrete_sidewalk,
    mat_corrugated_metal,
    mat_cream_mustard,
    mat_herringbone_paver,
    mat_mustard_pilaster,
    mat_sandstone,
    mat_white_plaster,
    mat_wood_planks,
)


def _rot_pt(cx: float, cy: float, lx: float, ly: float, yaw_rad: float) -> tuple[float, float]:
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
    return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)


def build_zone1_front(bp: dict[str, Any]) -> None:
    structs = bp["structures"]

    m_acp = make_tex_mat("Gate_ACP_Clean", "real_acp_panel_clean.png", rough=0.35, metal=0.45)
    m_gran = mat_charcoal_granite()
    m_wood = mat_wood_planks()
    m_sign_g = make_tex_mat("Gate_CIT_BlueSign", "sign_gate_cit_clean.png", rough=0.32)
    m_sign_hc = make_tex_mat("Gate_HC_CleanSign", "sign_health_centre_clean.png", rough=0.36)
    m_sign_atm = make_tex_mat("Gate_ATM_CleanSign", "sign_sbi_atm_clean.png", rough=0.34)
    m_sign_din = make_tex_mat("Gate_DIN_CleanSign", "sign_dining_hall_clean.png", rough=0.36)
    m_tcs = make_tex_mat("Gate_TCS_Sign", "real_tcs_ion_sign.png", rough=0.45)
    m_bar = make_tex_mat("Gate_Barricade_NIRF", "real_barricade_banner_nirf.png", rough=0.52)
    m_iron = make_pbr_mat("Iron_Black", (0.05, 0.055, 0.06, 1.0), rough=0.38, metal=0.88)
    m_yel = make_pbr_mat("Safety_Yellow", (0.95, 0.72, 0.05, 1.0), rough=0.42, metal=0.35)
    m_wht = mat_white_plaster()
    m_crm = mat_cream_mustard()
    m_mus = mat_mustard_pilaster()
    m_snd = mat_sandstone()
    m_wat = make_water_mat("Fnt_Water_Turq", (0.04, 0.46, 0.56, 1.0), rough=0.04, alpha=0.62)
    m_swk = mat_concrete_sidewalk()
    m_pvr = mat_herringbone_paver()
    m_corr_slv = mat_corrugated_metal("Dining_Corrugated_Silver", (0.72, 0.75, 0.78, 1.0))
    m_sign_pk = make_tex_mat("Park_Mini_CleanSign", "sign_park_mini.png", rough=0.36)
    m_grs = make_pbr_mat("Lawn_Grass_Z1", (0.14, 0.35, 0.09, 1.0), rough=0.86, noise_scale=6.0, noise_amt=0.18)

    # === 1. GATE-MAIN (Set back >=5.2m off SH 113, parallel yaw=+30 deg!) ===
    gx, gy, gsx, gsy, gyaw = s_rect(structs["GATE-MAIN"])
    gr = math.radians(gyaw)

    # Paved apron connecting SH 113 exit cleanly to RD-MAIN start (1.2, -4.2)
    add_box("Gate_Apron_Driveway", 1.2, -3.5, 0.014, 18.0, 9.5, 0.04, m_swk, col="Roads", rot_z=gr)

    # Dual-bay grey ACP panel arch (NO blue sign on overhead arch!)
    for suf, lx in (("Pillar_L", -9.0), ("Pillar_C", 0.0), ("Pillar_R", 9.0)):
        px, py = _rot_pt(gx, gy, lx, 0.0, gr)
        add_box(f"GATE_MAIN_{suf}", px, py, 0.0, 1.55, 1.75, 5.75, m_acp, col="Zone1_Gate", rot_z=gr)
    add_box("GATE_MAIN_BeamTop", gx, gy, 4.80, 19.8, 1.85, 1.00, m_acp, col="Zone1_Gate", rot_z=gr)

    # Overhead clean centered blue CIT fascia signboard on the main gate arch!
    g_sx, g_sy = _rot_pt(gx, gy, 0.0, 0.94, gr)
    add_box("GATE_MAIN_HeaderFrame", g_sx, g_sy, 4.92, 16.4, 0.14, 1.04, m_iron, col="Zone1_Gate", rot_z=gr)
    g_sf_x, g_sf_y = _rot_pt(gx, gy, 0.0, 1.03, gr)
    make_sign_quad("GATE_MAIN_HeaderSign", g_sf_x, g_sf_y, 5.44, 16.0, 0.96, gr + math.pi, m_sign_g, col="Signage")

    # Left/right dark charcoal granite wing walls INSIDE the Gate bounds (clear of SH113!)
    for suf, lx, wl in (("Wing_L", -14.8, 10.2), ("Wing_R", 14.8, 10.2)):
        wx, wy = _rot_pt(gx, gy, lx, -0.5, gr)
        add_box(f"GATE_MAIN_{suf}", wx, wy, 0.0, wl, 0.65, 3.10, m_gran, col="Zone1_Gate", rot_z=gr)

    # Clean architectural CIT fascia sign on RIGHT wing wall (ZERO human portraits/posters!)
    sx_r, sy_r = _rot_pt(gx, gy, 14.8, -0.5, gr)
    add_box("GATE_MAIN_SignBack", sx_r, sy_r, 3.10, 10.0, 0.20, 1.48, m_iron, col="Zone1_Gate", rot_z=gr)
    sxf, syf = _rot_pt(gx, gy, 14.8, -0.14, gr)
    make_sign_quad("GATE_MAIN_CIT_BlueSign", sxf, syf, 3.84, 9.8, 1.40, gr + math.pi, m_sign_g, col="Signage")
    # Clean stone coping cap on wing walls
    for suf, lx, wl in (("Cap_L", -14.8, 10.5), ("Cap_R", 14.8, 10.5)):
        cx_w, cy_w = _rot_pt(gx, gy, lx, -0.5, gr)
        add_box(f"GATE_MAIN_{suf}", cx_w, cy_w, 3.10, wl, 0.80, 0.14, m_snd, col="Zone1_Gate", rot_z=gr)

    # Central vertical wood-slat security cabin & striped median planter
    mx, my = _rot_pt(gx, gy, 0.0, -1.6, gr)
    add_box("GATE_MAIN_SecBase", mx, my, 0.0, 2.5, 4.4, 0.26, m_wht, col="Zone1_Gate", rot_z=gr)
    add_box("GATE_MAIN_SecCabin", mx, my, 0.26, 2.0, 2.3, 2.65, m_wood, col="Zone1_Gate", rot_z=gr)
    add_box("GATE_MAIN_SecRoof", mx, my, 2.91, 2.4, 2.8, 0.22, m_acp, col="Zone1_Gate", rot_z=gr)
    for k, ly in enumerate((-2.8, -3.5)):
        px_m, py_m = _rot_pt(gx, gy, 0.0, ly, gr)
        place_tree("palm", px_m, py_m, 0.0, scale=0.88 + 0.06 * k, col="Foliage")

    # Open black wrought-iron picket sliding gates (top/mid/bot rails + vertical pickets — NO solid slab!)
    for suf, lx in (("GateLeaf_L", -6.2), ("GateLeaf_R", 6.2)):
        for rz_g in (0.18, 1.15, 2.22):
            rx_g, ry_g = _rot_pt(gx, gy, lx, -0.5, gr)
            add_box(f"GATE_MAIN_{suf}_Rail_{rz_g:.2f}", rx_g, ry_g, rz_g, 3.65, 0.08, 0.08, m_iron, col="Zone1_Gate", rot_z=gr)
        for pi_g in range(11):
            plx = lx - 1.75 + pi_g * 0.35
            px_g, py_g = _rot_pt(gx, gy, plx, -0.5, gr)
            add_box(f"GATE_MAIN_{suf}_Bar_{pi_g}", px_g, py_g, 0.14, 0.055, 0.055, 2.20, m_iron, col="Zone1_Gate", rot_z=gr)

    # Yellow NIRF safety barricades + neatly parked motorcycles inside right wing
    for i, lx in enumerate((-11.8, 10.8, 14.0)):
        bx, by = _rot_pt(gx, gy, lx, -2.6, gr)
        add_box(f"GATE_MAIN_BarrTop_{i}", bx, by, 1.02, 2.1, 0.08, 0.08, m_yel, col="Zone1_Gate", rot_z=gr)
        for s_off in (-1.0, 1.0):
            llx, lly = _rot_pt(gx, gy, lx + s_off, -2.6, gr)
            add_box(f"GATE_MAIN_BarrLeg_{i}_{s_off:.0f}", llx, lly, 0.0, 0.08, 0.55, 1.05, m_yel, col="Zone1_Gate", rot_z=gr)
        make_sign_quad(f"GATE_MAIN_BarrBan_{i}", bx, by + 0.06, 0.62, 1.9, 0.68, gr + math.pi, m_bar, col="Signage")

    for mb in range(5):
        mbx, mby = _rot_pt(gx, gy, 11.2 + mb * 1.15, -4.4, gr)
        add_vehicle("motorcycle", f"Gate_Moto_{mb}", mbx, mby, 0.0, rot_z=gr + math.pi * 0.5)

    # === 2. HC-ATM (Watchman Partition, Health Clinic & SBI ATM — sequentially facing RD-MAIN!) ===
    hx, hy, hsx, hsy, hyaw = s_rect(structs["HC-ATM"])
    hr = math.radians(hyaw)
    m_hc_lime = make_pbr_mat("HC_Wall_Lime", (0.64, 0.80, 0.12, 1.0), rough=0.62)
    m_hc_chk = make_tex_mat("HC_CIT_Checker", "real_hc_cit_checker.png", rough=0.55)
    m_atm_b = make_pbr_mat("SBI_ATM_Blue", (0.06, 0.28, 0.72, 1.0), rough=0.40)
    m_glass_atm = make_pbr_mat("SBI_ATM_Glass", (0.14, 0.34, 0.48, 1.0), rough=0.08, metal=0.1)
    # Continuous front-axis concrete sidewalk linking Main Gate -> Health Centre/ATM -> Temple -> Dining Hall -> Fountain!
    add_box("FrontAxis_Services_Walkway", -5.2, -38.0, 0.02, 3.2, 62.0, 0.06, m_swk, col="Roads", rot_z=math.radians(-14.0))
    add_box("HC_ATM_Shell", hx, hy, 0.0, hsx, hsy, 3.25, m_wht, col="Zone1_Services", rot_z=hr)
    add_box("HC_ATM_Roof", hx, hy, 3.25, hsx + 0.55, hsy + 0.55, 0.24, m_acp, col="Zone1_Services", rot_z=hr)
    add_box("HC_ATM_Inner_Lime", hx, hy, 0.08, hsx - 0.8, hsy - 0.8, 2.85, m_hc_lime, col="Interiors", rot_z=hr)
    # Crisp HEALTH CENTRE fascia sign + awning canopy + red medical cross emblem facing East toward RD-MAIN
    m_med_red = make_pbr_mat("HC_RedCross", (0.82, 0.10, 0.10, 1.0), rough=0.35)
    hcx_c, hcy_c = _rot_pt(hx, hy, hsx * 0.56, -2.2, hr)
    add_box("HC_ATM_Canopy", hcx_c, hcy_c, 2.25, 1.35, 5.8, 0.12, m_acp, col="Zone1_Services", rot_z=hr)
    add_box("HC_ATM_DoorFrame", *_rot_pt(hx, hy, hsx * 0.505, -2.2, hr), 0.04, 0.16, 1.65, 2.15, m_glass_atm, col="Zone1_Services", rot_z=hr)
    add_box("HC_ATM_CrossV", *_rot_pt(hx, hy, hsx * 0.515, -4.6, hr), 1.45, 0.10, 0.24, 0.72, m_med_red, col="Signage", rot_z=hr)
    add_box("HC_ATM_CrossH", *_rot_pt(hx, hy, hsx * 0.515, -4.6, hr), 1.69, 0.10, 0.72, 0.24, m_med_red, col="Signage", rot_z=hr)
    hcx_s, hcy_s = _rot_pt(hx, hy, hsx * 0.51, -2.2, hr)
    make_sign_quad("HC_ATM_HealthSign", hcx_s, hcy_s, 2.75, 5.4, 1.15, hr - math.pi * 0.5, m_sign_hc, col="Signage")
    hbx, hby = _rot_pt(hx, hy, 0.0, -hsy * 0.42, hr)
    make_sign_quad("HC_ATM_Backdrop", hbx, hby, 1.75, 2.8, 2.0, hr, m_hc_chk, col="Interiors")
    # Distinct SBI ATM kiosk booth attached on the North-East corner facing RD-MAIN
    ax_b, ay_b = _rot_pt(hx, hy, hsx * 0.51, 3.2, hr)
    add_box("HC_ATM_SBI_Band", ax_b, ay_b, 2.15, 0.28, 3.8, 1.05, m_atm_b, col="Signage", rot_z=hr)
    add_box("HC_ATM_SBI_Door", ax_b, ay_b, 0.04, 0.22, 1.5, 2.1, m_glass_atm, col="Zone1_Services", rot_z=hr)
    ax_s, ay_s = _rot_pt(hx, hy, hsx * 0.51 + 0.16, 3.2, hr)
    make_sign_quad("HC_ATM_SBI_Sign", ax_s, ay_s, 2.66, 3.4, 1.0, hr - math.pi * 0.5, m_sign_atm, col="Signage")
    # Watchman Gate / Security Room extension connecting HC-ATM to the Main Gate edge
    wmx, wmy = _rot_pt(hx, hy, hsx * 0.42, 6.2, hr)
    add_box("HC_Watchman_Room", wmx, wmy, 0.0, 3.6, 2.8, 2.85, m_wht, col="Zone1_Services", rot_z=hr)
    add_box("HC_Watchman_Roof", wmx, wmy, 2.85, 4.1, 3.2, 0.20, m_acp, col="Zone1_Services", rot_z=hr)

    # === 3. VINAYAGAR TEMPLE (TMP-01 — polychrome Dravidian mandapam & gopuram!) ===
    tx, ty, tsx, tsy, _ = s_rect(structs["TMP-01"])
    m_tmp_d = make_tex_mat("Temple_Gopuram_Tex", "real_temple_gopuram_colors.png", rough=0.48)
    m_tmp_t = make_pbr_mat("Temple_Teal", (0.08, 0.48, 0.46, 1.0), rough=0.55)
    m_tmp_p = make_pbr_mat("Temple_Pink", (0.76, 0.26, 0.40, 1.0), rough=0.55)
    m_tmp_u = make_pbr_mat("Temple_Purple", (0.34, 0.22, 0.52, 1.0), rough=0.55)
    m_gld = make_pbr_mat("Temple_Gold", (0.92, 0.70, 0.18, 1.0), rough=0.20, metal=0.95)
    m_gnt = make_pbr_mat("Temple_Granite", (0.34, 0.29, 0.27, 1.0), rough=0.35, spec=0.6)
    add_box("TMP_01_Platform", tx, ty, 0.0, tsx, tsy, 0.50, m_gnt, col="Zone1_Temple")
    add_box("TMP_01_Step", tx + tsx * 0.5 + 0.35, ty, 0.0, 0.7, 3.2, 0.25, m_gnt, col="Zone1_Temple")
    add_box("TMP_01_Sanctum", tx - 1.2, ty, 0.50, 3.6, 3.6, 3.2, m_tmp_u, col="Zone1_Temple")
    add_box("TMP_01_Roof", tx, ty, 3.70, 6.6, 6.8, 0.34, m_tmp_t, col="Zone1_Temple")
    add_box("TMP_01_Trim", tx, ty, 4.04, 6.8, 7.0, 0.18, m_tmp_p, col="Zone1_Temple")
    for px_o in (tx + 0.8, tx + 2.7):
        for py_o in (ty - 2.3, ty + 2.3):
            add_box(f"TMP_01_PBase_{px_o:.1f}_{py_o:.1f}", px_o, py_o, 0.50, 0.62, 0.62, 0.45, m_tmp_u, col="Zone1_Temple")
            add_box(f"TMP_01_PShaft_{px_o:.1f}_{py_o:.1f}", px_o, py_o, 0.95, 0.42, 0.42, 2.25, m_tmp_t, col="Zone1_Temple")
            add_box(f"TMP_01_PCap_{px_o:.1f}_{py_o:.1f}", px_o, py_o, 3.20, 0.66, 0.66, 0.50, m_tmp_p, col="Zone1_Temple")
    add_cylinder("TMP_01_Dome1", tx - 1.2, ty, 4.22, 1.85, 1.25, m_tmp_d, col="Zone1_Temple", segs=16, r_top=1.35)
    add_cylinder("TMP_01_Dome2", tx - 1.2, ty, 5.47, 1.25, 1.15, m_tmp_d, col="Zone1_Temple", segs=16, r_top=0.45)
    add_cylinder("TMP_01_Kalasam", tx - 1.2, ty, 6.62, 0.16, 0.58, m_gld, col="Zone1_Temple", segs=12, r_top=0.04)
    add_box("TMP_01_Pedestal", tx + 1.5, ty, 0.50, 0.85, 0.85, 1.05, m_tmp_t, col="Zone1_Temple")
    place_tree("shade", tx - 5.2, ty - 4.0, 0.0, scale=1.02, col="Foliage")

    # === 4. DAY SCHOLAR DINING HALL (DIN-DS, parallel to RD-MAIN!) ===
    dx, dy, dsx, dsy, dyaw = s_rect(structs["DIN-DS"])
    dr = math.radians(dyaw)
    add_box("DIN_DS_Slab", dx, dy, 0.0, dsx, dsy, 0.24, m_swk, col="Zone1_Services", rot_z=dr)
    bwx, bwy = _rot_pt(dx, dy, -dsx * 0.46, 0.0, dr)
    add_box("DIN_DS_BackWall", bwx, bwy, 0.24, 0.30, dsy, 3.2, m_crm, col="Zone1_Services", rot_z=dr)
    add_corrugated_pitched_roof("DIN_DS_Roof", dx, dy, 3.44, dsx + 0.8, dsy + 0.8, 1.45, m_corr_slv, axis="Y", col="Zone1_Services", rot_z=dr, add_vents=True)
    dsx_s, dsy_s = _rot_pt(dx, dy, dsx * 0.48, 0.0, dr)
    make_sign_quad("DIN_DS_FasciaSign", dsx_s, dsy_s, 3.05, 8.6, 1.10, dr - math.pi * 0.5, m_sign_din, col="Signage")
    for lx in (-dsx * 0.42, 0.0, dsx * 0.42):
        for ly in (-dsy * 0.42, 0.0, dsy * 0.42):
            cpx_d, cpy_d = _rot_pt(dx, dy, lx, ly, dr)
            add_cylinder(f"DIN_DS_Col_{lx:.0f}_{ly:.0f}", cpx_d, cpy_d, 0.24, 0.15, 3.2, m_mus, col="Zone1_Services")
    # Dining tables inside open pavilion
    m_ss = make_pbr_mat("DIN_SS_Table", (0.76, 0.78, 0.80, 1.0), rough=0.26, metal=0.9)
    for r in range(3):
        for c in (-1, 1):
            tbx, tby = _rot_pt(dx, dy, c * 3.2, -5.0 + r * 5.0, dr)
            add_box(f"DIN_DS_Tbl_{r}_{c}", tbx, tby, 0.96, 1.15, 3.2, 0.06, m_ss, col="Zone1_Services", rot_z=dr)
            add_box(f"DIN_DS_TblLeg_{r}_{c}", tbx, tby, 0.24, 0.85, 2.6, 0.72, m_iron, col="Zone1_Services", rot_z=dr)

    # === 5. SCULPTED ARCHITECTURAL 3-TIER FOUNTAIN (1.05m RADIUS x 4.57m / 15ft HEIGHT!) ===
    fx, fy, _, _, _ = s_rect(structs["LMK-FNT"])
    m_fnt_stone = make_pbr_mat("Fnt_Carved_Granite", (0.76, 0.72, 0.65, 1.0), rough=0.42, spec=0.55)
    m_fnt_brass = make_pbr_mat("Fnt_Brass_Nozzle", (0.86, 0.66, 0.24, 1.0), rough=0.22, metal=0.92)
    m_fnt_jet = make_water_mat("Fnt_Water_Jet", (0.72, 0.94, 0.98, 1.0), rough=0.05, alpha=0.52)
    # Roundabout inner manicured grass island + paved stone apron + chamfered black-yellow curb ring
    add_cylinder("LMK_FNT_IslandGrass", fx, fy, 0.0, 2.38, 0.14, m_grs, col="Zone1_Fountain", segs=36)
    add_cylinder("LMK_FNT_StoneApron", fx, fy, 0.0, 1.52, 0.19, m_pvr, col="Zone1_Fountain", segs=36)
    curb_pts = [(fx + math.cos(2 * math.pi * i / 28) * 2.42, fy + math.sin(2 * math.pi * i / 28) * 2.42) for i in range(29)]
    make_striped_curb_line("LMK_FNT_Curb", curb_pts, z0=0.0, h=0.26, w=0.24, col="Zone1_Fountain")

    # Smooth 36-segment revolved lathe profile for EXACT `LMK_FNT_Fountain` (rx=ry=1.05m, height=4.57m)
    import bpy, bmesh
    from mathutils import Vector

    def _add_lathe(bm_tgt, profile_rz, segs, mat_idx):
        rings = []
        for r, z in profile_rz:
            ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                ring.append(bm_tgt.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for s in range(segs):
                sn = (s + 1) % segs
                f = bm_tgt.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                f.material_index = mat_idx
                f.smooth = True

    bm = bmesh.new()
    # Outer stepped stone basin coping wall (r max = 1.05m, z=0.0..0.72m)
    basin_prof = [
        (0.01, 0.00), (1.02, 0.00), (1.05, 0.10), (1.00, 0.22),
        (0.96, 0.56), (1.05, 0.64), (1.04, 0.72), (0.90, 0.72),
        (0.86, 0.58), (0.86, 0.24), (0.01, 0.24),
    ]
    _add_lathe(bm, basin_prof, 36, 0)
    # Sculpted central pedestal + 3 curved tulip bowls (Tier 1, 2, 3) + finial!
    tier_prof = [
        (0.01, 0.24), (0.36, 0.24), (0.34, 0.42), (0.24, 0.62), (0.22, 1.12), (0.28, 1.32),
        # Tier 1 curved bowl
        (0.56, 1.44), (0.78, 1.60), (0.84, 1.72), (0.78, 1.78), (0.68, 1.66), (0.36, 1.54),
        (0.20, 1.56), (0.18, 2.15), (0.23, 2.34),
        # Tier 2 curved bowl
        (0.44, 2.46), (0.60, 2.60), (0.64, 2.70), (0.58, 2.75), (0.48, 2.64), (0.26, 2.54),
        (0.15, 2.56), (0.14, 3.06), (0.18, 3.22),
        # Tier 3 curved bowl
        (0.32, 3.34), (0.42, 3.46), (0.44, 3.54), (0.39, 3.58), (0.31, 3.48), (0.15, 3.40),
        (0.11, 3.42), (0.13, 3.74), (0.07, 3.92), (0.02, 4.02),
    ]
    _add_lathe(bm, tier_prof, 36, 0)
    # Basin & bowl turquoise water discs
    for r_w, z_w in ((0.88, 0.62), (0.74, 1.69), (0.54, 2.67), (0.36, 3.51)):
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36, radius1=r_w, radius2=r_w, depth=0.03)
        for v in ret["verts"]:
            v.co.z += z_w
        for f in bm.faces:
            if all(v in ret["verts"] for v in f.verts):
                f.material_index = 1
    # Brass nozzle collar + upper finial ring
    ret_b = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=0.09, radius2=0.05, depth=0.22)
    for v in ret_b["verts"]:
        v.co.z += 4.04
    for f in bm.faces:
        if all(v in ret_b["verts"] for v in f.verts):
            f.material_index = 2
    # Translucent water-spray jets & spilling curtains reaching z=4.57m (~15ft)
    jet_prof = [(0.04, 4.10), (0.08, 4.35), (0.05, 4.52), (0.015, 4.57)]
    _add_lathe(bm, jet_prof, 18, 3)
    for r_top_c, r_bot_c, z_top_c, z_bot_c in ((0.76, 0.84, 1.70, 0.66), (0.56, 0.72, 2.68, 1.71), (0.37, 0.50, 3.52, 2.69)):
        _add_lathe(bm, [(r_bot_c, z_bot_c), (r_top_c * 1.03, (z_top_c + z_bot_c) * 0.55), (r_top_c, z_top_c)], 24, 3)

    bm.normal_update()
    me_f = bpy.data.meshes.new("LMK_FNT_Fountain")
    bm.to_mesh(me_f)
    bm.free()
    me_f.materials.append(m_fnt_stone)
    me_f.materials.append(m_wat)
    me_f.materials.append(m_fnt_brass)
    me_f.materials.append(m_fnt_jet)
    fobj = bpy.data.objects.new("LMK_FNT_Fountain", me_f)
    fobj.location = (fx, fy, 0.0)
    from ..geom_v6 import link_obj
    link_obj(fobj, "Zone1_Fountain")

    # === 6. MINI PARK (PRK-MINI — red herringbone brick pavers, L-shaped granite benches, white planters & shrubs!) ===
    pkx, pky, pksx, pksy, _ = s_rect(structs["PRK-MINI"])
    m_flr = make_pbr_mat("Park_Shrub_Green", (0.14, 0.36, 0.10, 1.0), rough=0.80)
    m_flw = make_pbr_mat("Park_Flower_Pink", (0.86, 0.24, 0.42, 1.0), rough=0.72)
    m_wood_b = make_pbr_mat("Park_Bench_Wood", (0.46, 0.28, 0.14, 1.0), rough=0.58)
    add_box("MiniPark_Pavers", pkx, pky, 0.03, pksx, pksy, 0.10, m_pvr, col="Zone1_Park")
    add_box("MiniPark_Border", pkx, pky, 0.02, pksx + 0.5, pksy + 0.5, 0.09, m_wht, col="Zone1_Park")
    # L-shaped low polished granite perimeter seating ledges (002657.png!)
    add_box("MiniPark_Bench_N", pkx, pky + pksy * 0.40, 0.13, pksx * 0.78, 0.72, 0.48, m_gran, col="Zone1_Park")
    add_box("MiniPark_Bench_S", pkx, pky - pksy * 0.40, 0.13, pksx * 0.78, 0.72, 0.48, m_gran, col="Zone1_Park")
    add_box("MiniPark_Bench_W", pkx - pksx * 0.40, pky, 0.13, 0.72, pksy * 0.68, 0.48, m_gran, col="Zone1_Park")
    # 3 square white-plastered tree planters + flowering shrub rings
    for idx_p, (ox, oy) in enumerate(((-4.8, 0.0), (0.0, 1.4), (4.8, -0.4))):
        add_box(f"MiniPark_Planter_{idx_p}", pkx + ox, pky + oy, 0.13, 2.1, 2.1, 0.60, m_wht, col="Zone1_Park")
        add_box(f"MiniPark_Soil_{idx_p}", pkx + ox, pky + oy, 0.70, 1.8, 1.8, 0.05, m_flr, col="Zone1_Park")
        place_tree("shade", pkx + ox, pky + oy, 0.72, scale=0.82 + 0.08 * (idx_p % 2), col="Foliage")
    # Wood-slat benches + low flower patches + shaded garden shelter/pergola + park plaque + link to RD-G1-M
    for b_i, ox in enumerate((-2.4, 2.4)):
        add_box(f"MiniPark_WoodBench_{b_i}", pkx + ox, pky - 2.6, 0.42, 1.8, 0.55, 0.08, m_wood_b, col="Zone1_Park")
        add_box(f"MiniPark_WoodLeg_{b_i}", pkx + ox, pky - 2.6, 0.13, 1.5, 0.42, 0.29, m_iron, col="Zone1_Park")
        add_box(f"MiniPark_Flowers_{b_i}", pkx + ox, pky + 2.8, 0.13, 2.6, 0.9, 0.32, m_flw, col="Zone1_Park")
    # Mini Park Shelter Gazebo (matches user aerial-view hint: "And a shelter is also there"!)
    shx_p, shy_p = pkx, pky - 1.2
    for px_s in (-2.0, 2.0):
        for py_s in (-1.4, 1.4):
            add_cylinder(f"MiniPark_ShelterPost_{px_s:.0f}_{py_s:.0f}", shx_p + px_s, shy_p + py_s, 0.13, 0.09, 2.65, m_iron, col="Zone1_Park", segs=10)
    add_corrugated_pitched_roof("MiniPark_ShelterRoof", shx_p, shy_p, 2.78, 4.6, 3.3, 0.85, m_corr_slv, axis="X", col="Zone1_Park", overhang=0.38)
    make_sign_quad("MiniPark_Plaque", pkx, pky - pksy * 0.48, 1.35, 2.6, 0.58, math.pi, m_sign_pk, col="Signage")
    add_box("MiniPark_LinkWalkway", pkx, pky - pksy * 0.5 - 4.8, 0.025, 3.0, 9.8, 0.05, m_swk, col="Roads")

    # === 7. ZONE-F2 & ZONE-F3 (low-detail boundary & temporary worker sheds) ===
    f2x, f2y, f2sx, f2sy, _ = s_rect(structs["ZONE-F2"])
    add_box("ZONE_F2_Pad", f2x, f2y, 0.01, f2sx * 0.9, f2sy * 0.9, 0.06, m_swk, col="Zone1_Boundary")
    add_box("ZONE_F2_Shed", f2x + 8.0, f2y - 6.0, 0.07, 12.0, 8.0, 3.0, m_crm, col="Zone1_Boundary")

    f3x, f3y, f3sx, f3sy, _ = s_rect(structs["ZONE-F3"])
    add_box("ZONE_F3_Pad", f3x, f3y, 0.01, f3sx * 0.85, f3sy * 0.85, 0.06, m_swk, col="Zone1_Boundary")
    for si in range(2):
        add_box(f"ZONE_F3_Shed_{si}", f3x - 6.0 + si * 12.0, f3y + 4.0, 0.07, 9.0, 5.5, 2.8, m_acp, col="Zone1_Boundary")
