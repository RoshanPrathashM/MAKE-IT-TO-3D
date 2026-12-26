"""Final Architectural Polish Pass for CIT Chennai v6_clean_build.

Adds realistic campus finishing details (zero people/faces, zero festival stages):
- Ceremonial flagpole & tricolor flag beside Main Block M reflection pond plaza
- Wayfinding campus directory board at the Fountain roundabout
- Speed-breaker yellow/black bumps along RD-MAIN & RD-G1-M
- Overhead rooftop water tanks (Sintex blue/white) on hostel & academic blocks
- Extra perimeter shade trees/palms along east & south borders (strictly clear of OBBs/roads)
"""
from __future__ import annotations

import math
import random
from typing import Any

from .core_blueprint_v6 import s_rect
from .geom_v6 import add_box, add_cylinder, make_sign_quad, place_tree
from .materials_v6 import make_pbr_mat, make_tex_mat
from .organic_satellite_pass_v6 import _is_clear


def apply_polish_pass(bp: dict[str, Any]) -> dict[str, int]:
    stats = {"flagpoles": 0, "wayfinding": 0, "speedbumps": 0, "watertanks": 0, "extra_trees": 0}
    m_ss = make_pbr_mat("Polish_Steel", (0.76, 0.78, 0.80, 1.0), rough=0.28, metal=0.92)
    m_gld = make_pbr_mat("Polish_Brass", (0.90, 0.70, 0.22, 1.0), rough=0.26, metal=0.90)
    m_wht = make_pbr_mat("Polish_White", (0.92, 0.92, 0.90, 1.0), rough=0.65)
    m_blu_t = make_pbr_mat("Polish_Tank_Blue", (0.06, 0.34, 0.74, 1.0), rough=0.42)
    m_yel = make_pbr_mat("Polish_Bump_Yellow", (0.95, 0.74, 0.06, 1.0), rough=0.58)
    m_blk = make_pbr_mat("Polish_Bump_Black", (0.10, 0.11, 0.12, 1.0), rough=0.72)
    m_flag = make_tex_mat("Polish_Flag_Mat", "flag_tricolor.png", rough=0.72)
    m_wf = make_tex_mat("Polish_Wayfinding_Mat", "sign_wayfinding_fountain.png", rough=0.34)

    # 1. Ceremonial Flagpole & Tricolor Flag beside Main Block M reflection pond plaza
    fx, fy = 22.8, -88.8
    add_box("Flagpole_Base_Tier1", fx, fy, 0.0, 2.2, 2.2, 0.28, m_wht, col="Landmarks")
    add_box("Flagpole_Base_Tier2", fx, fy, 0.28, 1.4, 1.4, 0.34, m_wht, col="Landmarks")
    add_cylinder("Flagpole_Mast", fx, fy, 0.62, 0.08, 10.6, m_ss, col="Landmarks", segs=12, r_top=0.045)
    add_cylinder("Flagpole_Finial", fx, fy, 11.22, 0.12, 0.22, m_gld, col="Landmarks", segs=12, r_top=0.02)
    make_sign_quad("Flagpole_Tricolor", fx + 1.05, fy, 10.25, 2.1, 1.38, math.pi, m_flag, col="Landmarks")
    stats["flagpoles"] += 1

    # 2. Wayfinding Campus Directory Board just NE of Fountain Roundabout
    wx, wy = 11.2, -62.2
    for sgn in (-0.95, 0.95):
        add_cylinder(f"Wayfind_Post_{sgn:.2f}", wx + sgn, wy, 0.0, 0.055, 2.55, m_ss, col="Signage", segs=10)
    add_box("Wayfind_BoardBack", wx, wy, 1.35, 2.2, 0.10, 1.42, m_blk, col="Signage")
    make_sign_quad("Wayfind_BoardFront", wx, wy + 0.07, 2.06, 2.10, 1.34, math.pi, m_wf, col="Signage")
    stats["wayfinding"] += 1

    # 3. Yellow/Black Speed Breakers along RD-MAIN & RD-G1-M
    for bi, (bx, by, rot) in enumerate(((4.4, -22.0, 0.0), (5.0, -48.0, 0.0), (22.0, -71.2, math.pi * 0.5), (60.0, -72.8, math.pi * 0.5))):
        for si in range(5):
            off = -1.6 + si * 0.8
            mat_b = m_yel if si % 2 == 0 else m_blk
            if rot == 0.0:
                add_box(f"SpeedBump_{bi}_{si}", bx + off, by, 0.03, 0.78, 0.55, 0.07, mat_b, col="Roads")
            else:
                add_box(f"SpeedBump_{bi}_{si}", bx, by + off, 0.03, 0.55, 0.78, 0.07, mat_b, col="Roads")
        stats["speedbumps"] += 1

    # 4. Rooftop Overhead Water Tanks (Sintex blue/white) on Hostels & West Blocks
    for bid in ("H-POD-B", "H-POD-G", "H-VAI", "H-THM", "H-PAL", "COE-BIF", "COE-CTAR", "LIB-01", "GST-01"):
        st = bp["structures"].get(bid)
        if not st:
            continue
        cx, cy, sx, sy, _ = s_rect(st)
        rz = float(st["height_m"]) + 0.02
        for ti, off_x in enumerate((-1.4, 1.4)):
            mat_t = m_blu_t if ti == 0 else m_wht
            add_cylinder(f"RoofTank_{bid}_{ti}", cx + off_x, cy - sy * 0.25, rz, 0.82, 1.45, mat_t, col="Polish_Props", segs=12)
            stats["watertanks"] += 1

    # 5. Extra Perimeter Trees along East behind hostels & South behind Bus Yard/Old Mess
    rng = random.Random(202605)
    candidates = [
        (266.0, -40.0), (266.0, -60.0), (272.0, -90.0), (272.0, -115.0), (270.0, -140.0),
        (256.0, -152.0), (242.0, -162.0), (-20.0, -280.0), (15.0, -278.0), (50.0, -274.0),
        (82.0, -264.0), (118.0, -248.0), (146.0, -234.0), (182.0, -214.0),
        (-136.0, -290.0), (-92.0, -286.0), (-64.0, -284.0),
    ]
    for tx, ty in candidates:
        if _is_clear(tx, ty, bp, bld_pad=3.2, road_pad=2.6):
            kind = "palm" if rng.random() < 0.25 else "shade"
            place_tree(kind, tx, ty, 0.0, scale=rng.uniform(0.92, 1.28), rot_z=rng.uniform(0.0, 6.283), col="Foliage_Organic")
            stats["extra_trees"] += 1

    print("POLISH PASS:", stats)
    return stats
