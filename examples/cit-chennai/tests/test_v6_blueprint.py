"""Black-box acceptance tests for CIT v6 blueprint coordinates, clearances, and walkthrough spline."""

import json
import math
import os
import sys
import unittest

V6_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PIPELINE_DIR = os.path.join(V6_ROOT, "pipeline")

BASELINE_STRUCTURE_IDS = [
    "H-BHV", "H-AMR", "CAN-HST", "COE-BIF", "UTL-GEN", "COE-KUKA", "COE-FRN",
    "UC-LAB", "LIB-01", "COE-CTAR", "SVC-XRX", "GST-01", "PRK-CAR", "PRK-BUS",
    "JNC-TEA", "ACA-ABCD", "MESS-NEW", "UC-MESS", "GATE-MAIN", "HC-ATM",
    "TMP-01", "DIN-DS", "LMK-FNT", "PRK-MINI", "ZONE-F2", "ZONE-F3", "ACA-M",
    "ACA-C", "H-POD-B", "MESS-OLD", "H-POD-G", "CAN-APR", "SPT-GND", "SVC-G1",
    "CAN-G2", "AUD-OAT", "AUD-PRT", "SPT-G4", "H-VAI", "H-THM", "GATE-BCK",
    "H-PAL", "LAB-ADD", "LAB-BAJA",
]

V6_NEW_STRUCTURE_IDS = [
    "AUD-PRT-ANNEX",
    "HUT-AREA",
    "MC-STAIR",
    "SPT-G4-INDOOR",
    "M-DG-STP",
]

REQUIRED_ROAD_IDS = [
    "RD-SH113",
    "RD-SH113-N",
    "RD-MAIN",
    "RD-JUNCTION",
    "RD-COVERED",
    "RD-BUS-EXIT",
    "RD-NE-COURTS",
    "RD-WEST-EXIT",
]


def _obb_corners(cx, cy, sx, sy, yaw_deg):
    rad = math.radians(yaw_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -uy, ux
    hx, hy = sx * 0.5, sy * 0.5
    return [
        (cx - hx * ux - hy * vx, cy - hx * uy - hy * vy),
        (cx + hx * ux - hy * vx, cy + hx * uy - hy * vy),
        (cx + hx * ux + hy * vx, cy + hx * uy + hy * vy),
        (cx - hx * ux + hy * vx, cy - hx * uy + hy * vy),
    ]


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def _point_to_seg_dist(p, a, b):
    abx, aby = b[0] - a[0], b[1] - a[1]
    ab_len2 = abx * abx + aby * aby
    if ab_len2 <= 1e-12:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = ((p[0] - a[0]) * abx + (p[1] - a[1]) * aby) / ab_len2
    t = max(0.0, min(1.0, t))
    proj_x = a[0] + t * abx
    proj_y = a[1] + t * aby
    return math.hypot(p[0] - proj_x, p[1] - proj_y)


def _point_in_convex_poly(p, poly):
    sign = 0
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if abs(cross) <= 1e-9:
            continue
        cur = 1 if cross > 0 else -1
        if sign == 0:
            sign = cur
        elif cur != sign:
            return False
    return True


def _segs_intersect(a, b, c, d):
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    def on_seg(p, q, r):
        return (
            min(p[0], r[0]) - 1e-9 <= q[0] <= max(p[0], r[0]) + 1e-9
            and min(p[1], r[1]) - 1e-9 <= q[1] <= max(p[1], r[1]) + 1e-9
        )

    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)

    if ((o1 > 1e-9 and o2 < -1e-9) or (o1 < -1e-9 and o2 > 1e-9)) and (
        (o3 > 1e-9 and o4 < -1e-9) or (o3 < -1e-9 and o4 > 1e-9)
    ):
        return True
    if abs(o1) <= 1e-9 and on_seg(a, c, b):
        return True
    if abs(o2) <= 1e-9 and on_seg(a, d, b):
        return True
    if abs(o3) <= 1e-9 and on_seg(c, a, d):
        return True
    if abs(o4) <= 1e-9 and on_seg(c, b, d):
        return True
    return False


def _polys_overlap(poly_a, poly_b):
    for poly in (poly_a, poly_b):
        n = len(poly)
        for i in range(n):
            p1 = poly[i]
            p2 = poly[(i + 1) % n]
            axis = (-(p2[1] - p1[1]), p2[0] - p1[0])
            proj_a = [_dot(pt, axis) for pt in poly_a]
            proj_b = [_dot(pt, axis) for pt in poly_b]
            if max(proj_a) < min(proj_b) - 1e-9 or max(proj_b) < min(proj_a) - 1e-9:
                return False
    return True


def _poly_to_poly_dist(poly_a, poly_b):
    if _polys_overlap(poly_a, poly_b):
        return 0.0
    best = float("inf")
    for p in poly_a:
        for j in range(len(poly_b)):
            best = min(best, _point_to_seg_dist(p, poly_b[j], poly_b[(j + 1) % len(poly_b)]))
    for p in poly_b:
        for i in range(len(poly_a)):
            best = min(best, _point_to_seg_dist(p, poly_a[i], poly_a[(i + 1) % len(poly_a)]))
    return best


def _poly_to_seg_dist(poly, a, b):
    if _point_in_convex_poly(a, poly) or _point_in_convex_poly(b, poly):
        return 0.0
    n = len(poly)
    for i in range(n):
        if _segs_intersect(poly[i], poly[(i + 1) % n], a, b):
            return 0.0
    best = float("inf")
    for p in poly:
        best = min(best, _point_to_seg_dist(p, a, b))
    for q in (a, b):
        for i in range(n):
            best = min(best, _point_to_seg_dist(q, poly[i], poly[(i + 1) % n]))
    return best


def _poly_to_road_clearance(poly, road):
    pts = road["points_m"]
    half_w = float(road["width_m"]) * 0.5
    if len(pts) < 2:
        raise ValueError(f"Road {road.get('id')} has fewer than 2 points")
    min_center_dist = min(
        _poly_to_seg_dist(poly, pts[i], pts[i + 1]) for i in range(len(pts) - 1)
    )
    return min_center_dist - half_w


def _road_x_at_y(road_pts, y):
    best_x = None
    best_dy = float("inf")
    for i in range(len(road_pts) - 1):
        x1, y1 = road_pts[i]
        x2, y2 = road_pts[i + 1]
        lo, hi = min(y1, y2), max(y1, y2)
        if lo - 1e-6 <= y <= hi + 1e-6:
            if abs(y2 - y1) < 1e-9:
                return min(x1, x2)
            t = (y - y1) / (y2 - y1)
            return x1 + t * (x2 - x1)
        for px, py in ((x1, y1), (x2, y2)):
            dy = abs(py - y)
            if dy < best_dy:
                best_dy = dy
                best_x = px
    return best_x


class TestV6Blueprint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for p in (V6_ROOT, PIPELINE_DIR):
            if p not in sys.path:
                sys.path.insert(0, p)
        try:
            import core_blueprint_v6  # type: ignore
        except ImportError:
            from pipeline import core_blueprint_v6  # type: ignore

        cls.cb = core_blueprint_v6
        cls.bp = cls.cb.get_blueprint_v6()
        cls.structures = cls.bp["structures"]
        cls.roads = cls.bp["roads"]
        cls.obbs = {
            sid: _obb_corners(*cls.cb.s_rect(s))
            for sid, s in cls.structures.items()
        }

    def test_m0_pdf_web_audit_exists(self):
        audit_path = os.path.join(V6_ROOT, "m0_pdf_web_audit.json")
        self.assertTrue(
            os.path.isfile(audit_path),
            f"Missing M0 PDF/web audit log: {audit_path}",
        )
        with open(audit_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIsInstance(data, dict)
        self.assertGreater(len(data), 0, "m0_pdf_web_audit.json must not be empty")

    def test_required_structures_and_roads_present(self):
        missing_base = [sid for sid in BASELINE_STRUCTURE_IDS if sid not in self.structures]
        self.assertEqual(missing_base, [], f"Missing baseline structures: {missing_base}")

        missing_new = [sid for sid in V6_NEW_STRUCTURE_IDS if sid not in self.structures]
        self.assertEqual(missing_new, [], f"Missing v6 structures: {missing_new}")

        self.assertGreaterEqual(len(self.structures), 49)

        # Ground shelters may be tracked inside SPT-GND metadata or as explicit entries
        has_explicit_shelters = (
            "SPT-GND-SHELTER-W" in self.structures
            and "SPT-GND-SHELTER-E" in self.structures
        )
        if has_explicit_shelters:
            for sh_id in ("SPT-GND-SHELTER-W", "SPT-GND-SHELTER-E"):
                cx, cy, sx, sy, _ = self.cb.s_rect(self.structures[sh_id])
                self.assertGreater(sx, 0.0)
                self.assertGreater(sy, 0.0)
                self.assertIsNotNone(cx)
                self.assertIsNotNone(cy)
        else:
            spt = self.structures["SPT-GND"]
            self.assertIn("SPT-GND", self.structures)
            self.assertTrue(
                any(k in json.dumps(spt).lower() for k in ("shelter", "pavilion")),
                "SPT-GND must include W/E shelters metadata when not split as separate blueprint IDs",
            )

        missing_roads = [rid for rid in REQUIRED_ROAD_IDS if rid not in self.roads]
        self.assertEqual(missing_roads, [], f"Missing roads: {missing_roads}")
        self.assertGreaterEqual(len(self.roads), 8)

    def test_ac01_main_gate_sh113_setback(self):
        gate_obb = self.obbs["GATE-MAIN"]
        for road_id in ("RD-SH113", "RD-SH113-N"):
            with self.subTest(road=road_id):
                clr = _poly_to_road_clearance(gate_obb, self.roads[road_id])
                self.assertGreaterEqual(
                    clr,
                    4.5,
                    f"GATE-MAIN setback from {road_id} is {clr:.3f} m (< 4.5 m)",
                )

    def test_ac04_food_court_dining_hall_and_clearances(self):
        _, _, _, _, can_yaw = self.cb.s_rect(self.structures["CAN-G2"])
        _, _, _, _, aud_yaw = self.cb.s_rect(self.structures["AUD-PRT"])
        yaw_diff = abs(((can_yaw - aud_yaw + 90.0) % 180.0) - 90.0)
        self.assertLessEqual(
            yaw_diff,
            2.0,
            f"CAN-G2 ({can_yaw} deg) must be parallel to AUD-PRT ({aud_yaw} deg) within +/-2 deg",
        )

        can_obb = self.obbs["CAN-G2"]
        dist_spt = _poly_to_poly_dist(can_obb, self.obbs["SPT-G4"])
        dist_aud = _poly_to_poly_dist(can_obb, self.obbs["AUD-PRT"])
        dist_svc = _poly_to_poly_dist(can_obb, self.obbs["SVC-G1"])
        dist_oat = _poly_to_poly_dist(can_obb, self.obbs["AUD-OAT"])

        self.assertGreaterEqual(dist_spt, 10.0, f"CAN-G2 to SPT-G4 = {dist_spt:.3f} m")
        self.assertGreaterEqual(dist_aud, 4.0, f"CAN-G2 to AUD-PRT = {dist_aud:.3f} m")
        self.assertGreater(dist_svc, 0.0, f"CAN-G2 overlaps SVC-G1 ({dist_svc:.3f} m)")
        self.assertGreater(dist_oat, 0.0, f"CAN-G2 overlaps AUD-OAT ({dist_oat:.3f} m)")

        rd_main = self.roads["RD-MAIN"]
        rd_pts = rd_main["points_m"]
        rd_half_w = float(rd_main["width_m"]) * 0.5
        for sid in ("DIN-DS", "HC-ATM", "TMP-01"):
            with self.subTest(structure=sid):
                obb = self.obbs[sid]
                clr = _poly_to_road_clearance(obb, rd_main)
                self.assertGreaterEqual(
                    clr,
                    4.0,
                    f"{sid} clearance from RD-MAIN is {clr:.3f} m (< 4.0 m)",
                )
                for px, py in obb:
                    rx = _road_x_at_y(rd_pts, py)
                    self.assertLess(
                        px,
                        rx - rd_half_w,
                        f"{sid} vertex ({px:.2f}, {py:.2f}) is not west of RD-MAIN",
                    )

    def test_ac04_zero_unintended_obb_overlaps_campus_wide(self):
        # Intentional containment if W/E shelters are explicit inside SPT-GND open ground
        allowed_pairs = {
            frozenset(("SPT-GND", "SPT-GND-SHELTER-W")),
            frozenset(("SPT-GND", "SPT-GND-SHELTER-E")),
        }
        sids = sorted(self.obbs.keys())
        overlaps = []
        for i, a in enumerate(sids):
            for b in sids[i + 1 :]:
                if frozenset((a, b)) in allowed_pairs:
                    continue
                if _polys_overlap(self.obbs[a], self.obbs[b]):
                    overlaps.append((a, b))
        self.assertEqual(overlaps, [], f"Unintended structure OBB overlaps: {overlaps}")

        # Gates straddle their entrance roads; central fountain sits inside roundabout center
        allowed_road_crossings = {
            ("GATE-MAIN", "RD-MAIN"),
            ("GATE-BCK", "RD-BUS-EXIT"),
            ("LMK-FNT", "RD-MAIN"),
            ("LMK-FNT", "RD-JUNCTION"),
        }
        road_overlaps = []
        for sid, obb in self.obbs.items():
            for rid, road in self.roads.items():
                if (sid, rid) in allowed_road_crossings:
                    continue
                clr = _poly_to_road_clearance(obb, road)
                if clr <= 0.0:
                    road_overlaps.append((sid, rid, round(clr, 3)))
        self.assertEqual(
            road_overlaps,
            [],
            f"Unintended structure-vs-road overlaps: {road_overlaps}",
        )

    def test_ac10_walkthrough_spline_collision_free(self):
        wps = self.bp.get("walkthrough_waypoints", [])
        self.assertGreaterEqual(len(wps), 10, "walkthrough_waypoints must have >= 10 points")
        for idx, wp in enumerate(wps):
            self.assertEqual(len(wp), 3, f"Waypoint {idx} must be (x, y, z)")
            self.assertGreaterEqual(wp[2], 1.4, f"Waypoint {idx} Z too low for eye level")
            self.assertLessEqual(wp[2], 2.0, f"Waypoint {idx} Z too high for eye level")

        # Arch portals the walkthrough passes through
        portal_structures = {"GATE-MAIN", "GATE-BCK"}
        collisions = []
        for i in range(len(wps) - 1):
            a = (wps[i][0], wps[i][1])
            b = (wps[i + 1][0], wps[i + 1][1])
            for sid, obb in self.obbs.items():
                if sid in portal_structures:
                    continue
                d = _poly_to_seg_dist(obb, a, b)
                if d <= 0.0:
                    collisions.append((i, a, b, sid, round(d, 3)))

        self.assertEqual(
            collisions,
            [],
            f"Walkthrough segments intersect blueprint OBBs: {collisions}",
        )

        # Also verify walkthrough clears the fountain outer curb ring (r=2.4 m at LMK-FNT)
        fnt_cx, fnt_cy, _, _, _ = self.cb.s_rect(self.structures["LMK-FNT"])
        for i in range(len(wps) - 1):
            a = (wps[i][0], wps[i][1])
            b = (wps[i + 1][0], wps[i + 1][1])
            d_fnt = _point_to_seg_dist((fnt_cx, fnt_cy), a, b)
            self.assertGreater(
                d_fnt,
                2.4,
                f"Walkthrough segment {i} clips LMK-FNT curb (dist={d_fnt:.2f} m <= 2.4 m)",
            )


if __name__ == "__main__":
    unittest.main()
