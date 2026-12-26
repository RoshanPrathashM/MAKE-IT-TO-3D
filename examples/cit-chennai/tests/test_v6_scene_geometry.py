"""Black-box Blender 5.3 scene geometry acceptance tests for cit_campus_v6_master.blend."""

import json
import os
import re
import subprocess
import tempfile
import time
import unittest

V6_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MASTER_BLEND = os.path.join(V6_ROOT, "cit_campus_v6_master.blend")
BLENDER_LAUNCHER = (
    r"C:\Users\Roshan Prathash M\AppData\Local\Microsoft\WindowsApps\blender-launcher.exe"
)

INSPECT_SCRIPT = r'''
import json
import os
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT_JSON = os.environ["V6_INSPECT_OUT"]
SENTINEL = os.environ["V6_INSPECT_SENTINEL"]

def write_sentinel(status, detail=""):
    with open(SENTINEL, "w", encoding="utf-8") as f:
        f.write(status + "\n" + detail)

def aabb_from_points(pts):
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]
    return [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]

def mesh_world_verts_polys(obj):
    me = obj.data
    mw = obj.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    return verts, polys

def collection_world_aabb(col, parent_mw):
    pts = []
    for o in col.all_objects:
        if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
            mw = parent_mw @ o.matrix_world
            for corner in o.bound_box:
                pts.append(mw @ Vector(corner))
    return aabb_from_points(pts)

try:
    objects_info = []
    bvh_cache = {}

    road_sh113_verts = []
    road_sh113_polys = []
    walkway_road_verts = []
    walkway_road_polys = []

    for obj in bpy.data.objects:
        cols = [c.name for c in obj.users_collection]
        info = {
            "name": obj.name,
            "type": obj.type,
            "collections": cols,
            "data_name": obj.data.name if obj.data else None,
            "instance_type": obj.instance_type,
            "instance_collection": obj.instance_collection.name if obj.instance_collection else None,
            "vertex_count": 0,
            "polygon_count": 0,
            "material_names": [],
            "world_aabb": None,
        }

        if obj.type == "MESH" and obj.data:
            me = obj.data
            info["vertex_count"] = len(me.vertices)
            info["polygon_count"] = len(me.polygons)
            info["material_names"] = [m.name for m in me.materials if m]
            if len(me.vertices) > 0:
                mw = obj.matrix_world
                pts = [mw @ v.co for v in me.vertices]
                info["world_aabb"] = aabb_from_points(pts)

                if obj.name.startswith("MC_Araucaria_"):
                    low_pts = [p for p in pts if p.z <= 1.2]
                    info["low_aabb"] = aabb_from_points(low_pts) if low_pts else info["world_aabb"]

                if obj.name == "UTL_GEN_PipeBridge":
                    road_span_pts = [p for p in pts if -209.2 <= p.x <= -205.2]
                    info["z_min_over_west_road"] = (
                        min(p.z for p in road_span_pts) if road_span_pts else None
                    )

                if obj.name.startswith("Road_RD-SH113"):
                    base = len(road_sh113_verts)
                    road_sh113_verts.extend(pts)
                    road_sh113_polys.extend([tuple(base + idx for idx in p.vertices) for p in me.polygons])

                nl = obj.name.lower()
                if (
                    obj.name.startswith("Road_")
                    or "walkway" in nl
                    or "roundabout" in nl
                    or "plaza" in nl
                    or "sidewalk" in nl
                    or "apron" in nl
                ) and not obj.name.startswith("LMK_FNT_"):
                    base = len(walkway_road_verts)
                    walkway_road_verts.extend(pts)
                    walkway_road_polys.extend([tuple(base + idx for idx in p.vertices) for p in me.polygons])

        elif obj.type == "EMPTY" and obj.instance_type == "COLLECTION" and obj.instance_collection:
            info["world_aabb"] = collection_world_aabb(obj.instance_collection, obj.matrix_world)
            mats = set()
            vcount = 0
            pcount = 0
            for co in obj.instance_collection.all_objects:
                if co.type == "MESH" and co.data:
                    vcount += len(co.data.vertices)
                    pcount += len(co.data.polygons)
                    for m in co.data.materials:
                        if m:
                            mats.add(m.name)
            info["vertex_count"] = vcount
            info["polygon_count"] = pcount
            info["material_names"] = sorted(mats)

        objects_info.append(info)

    # Exact BVH distance: GATE_MAIN_* vs Road_RD-SH113*
    gate_sh113_min_dist = None
    gate_sh113_overlap = False
    if road_sh113_verts and road_sh113_polys:
        road_bvh = BVHTree.FromPolygons(road_sh113_verts, road_sh113_polys)
        gate_verts_all = []
        gate_polys_all = []
        for obj in bpy.data.objects:
            if obj.type == "MESH" and obj.data and obj.name.startswith("GATE_MAIN_"):
                vs, ps = mesh_world_verts_polys(obj)
                base = len(gate_verts_all)
                gate_verts_all.extend(vs)
                gate_polys_all.extend([tuple(base + idx for idx in poly) for poly in ps])
                for p in vs:
                    _, _, _, d = road_bvh.find_nearest(p)
                    if d is not None:
                        gate_sh113_min_dist = d if gate_sh113_min_dist is None else min(gate_sh113_min_dist, d)
        if gate_verts_all and gate_polys_all:
            gate_bvh = BVHTree.FromPolygons(gate_verts_all, gate_polys_all)
            if gate_bvh.overlap(road_bvh):
                gate_sh113_overlap = True
            for p in road_sh113_verts:
                _, _, _, d = gate_bvh.find_nearest(p)
                if d is not None:
                    gate_sh113_min_dist = d if gate_sh113_min_dist is None else min(gate_sh113_min_dist, d)

    # Exact BVH distance: LMK_FNT_* vs roundabout/walkway/road
    fnt_walkway_min_dist = None
    if walkway_road_verts and walkway_road_polys:
        ww_bvh = BVHTree.FromPolygons(walkway_road_verts, walkway_road_polys)
        for obj in bpy.data.objects:
            if obj.type == "MESH" and obj.data and obj.name.startswith("LMK_FNT_"):
                mw = obj.matrix_world
                for v in obj.data.vertices:
                    p = mw @ v.co
                    _, _, _, d = ww_bvh.find_nearest(p)
                    if d is not None:
                        fnt_walkway_min_dist = d if fnt_walkway_min_dist is None else min(fnt_walkway_min_dist, d)

    materials_info = []
    for mat in bpy.data.materials:
        has_bsdf = False
        tex_images = []
        if mat.use_nodes and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    has_bsdf = True
                elif node.type == "TEX_IMAGE" and node.image:
                    img = node.image
                    tex_images.append({
                        "name": img.name,
                        "width": img.size[0] if len(img.size) >= 2 else 0,
                        "height": img.size[1] if len(img.size) >= 2 else 0,
                        "packed": img.packed_file is not None,
                    })
        materials_info.append({
            "name": mat.name,
            "has_principled_bsdf": has_bsdf,
            "tex_images": tex_images,
        })

    collections_info = {
        c.name: len(c.all_objects) for c in bpy.data.collections
    }

    report = {
        "objects": objects_info,
        "materials": materials_info,
        "collections": collections_info,
        "metrics": {
            "gate_sh113_min_dist": gate_sh113_min_dist,
            "gate_sh113_overlap": gate_sh113_overlap,
            "fnt_walkway_min_dist": fnt_walkway_min_dist,
        },
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f)
    write_sentinel("DONE_OK", f"objects={len(objects_info)}")
except Exception as exc:
    import traceback
    write_sentinel("ERROR", traceback.format_exc())
    sys.exit(1)
'''


def _aabb_xy_dist(a, b):
    dx = max(0.0, max(a[0] - b[3], b[0] - a[3]))
    dy = max(0.0, max(a[1] - b[4], b[1] - a[4]))
    return (dx * dx + dy * dy) ** 0.5


def _merge_aabbs(aabbs):
    return [
        min(a[0] for a in aabbs),
        min(a[1] for a in aabbs),
        min(a[2] for a in aabbs),
        max(a[3] for a in aabbs),
        max(a[4] for a in aabbs),
        max(a[5] for a in aabbs),
    ]


class TestV6SceneGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(MASTER_BLEND):
            raise AssertionError(f"Missing master blend file: {MASTER_BLEND}")
        if not os.path.isfile(BLENDER_LAUNCHER):
            raise AssertionError(f"Missing Blender launcher: {BLENDER_LAUNCHER}")

        cls._tmpdir = tempfile.TemporaryDirectory(prefix="v6_inspect_")
        script_path = os.path.join(cls._tmpdir.name, "inspect_v6.py")
        out_json = os.path.join(cls._tmpdir.name, "scene_report.json")
        sentinel = os.path.join(cls._tmpdir.name, "sentinel.txt")

        with open(script_path, "w", encoding="utf-8") as f:
            f.write(INSPECT_SCRIPT)

        env = os.environ.copy()
        env["V6_INSPECT_OUT"] = out_json
        env["V6_INSPECT_SENTINEL"] = sentinel

        cmd = [
            BLENDER_LAUNCHER,
            "--background",
            MASTER_BLEND,
            "--python",
            script_path,
            "--python-exit-code",
            "1",
        ]
        subprocess.run(cmd, env=env, check=True)

        deadline = time.time() + 180.0
        while time.time() < deadline:
            if os.path.isfile(sentinel):
                with open(sentinel, "r", encoding="utf-8") as sf:
                    content = sf.read()
                if content.startswith("DONE_OK"):
                    break
                if content.startswith("ERROR"):
                    raise AssertionError(f"Blender inspection failed:\n{content}")
            time.sleep(0.5)
        else:
            raise TimeoutError("Timed out waiting for Blender inspection sentinel")

        with open(out_json, "r", encoding="utf-8") as f:
            cls.report = json.load(f)

        cls.objects = cls.report["objects"]
        cls.by_name = {o["name"]: o for o in cls.objects}
        cls.materials = cls.report["materials"]
        cls.metrics = cls.report["metrics"]

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "_tmpdir"):
            cls._tmpdir.cleanup()

    def _find_prefix(self, prefix):
        return [
            o
            for o in self.objects
            if o["name"].startswith(prefix) and o.get("world_aabb") is not None
        ]

    def test_ac01_main_gate_3d_setback_from_sh113(self):
        gates = self._find_prefix("GATE_MAIN_")
        sh113 = self._find_prefix("Road_RD-SH113")
        self.assertGreater(len(gates), 0, "No GATE_MAIN_* objects found")
        self.assertGreater(len(sh113), 0, "No Road_RD-SH113* objects found")

        self.assertFalse(
            self.metrics["gate_sh113_overlap"],
            "GATE_MAIN_* mesh overlaps Road_RD-SH113* mesh",
        )
        dist = self.metrics["gate_sh113_min_dist"]
        self.assertIsNotNone(dist, "Failed to compute GATE_MAIN_* vs Road_RD-SH113* distance")
        self.assertGreaterEqual(
            dist,
            4.5,
            f"3D GATE_MAIN_* clearance from Road_RD-SH113* is {dist:.3f} m (< 4.5 m)",
        )

    def test_ac02_fountain_scale_position_and_connectivity(self):
        self.assertIn("LMK_FNT_Fountain", self.by_name, "Missing LMK_FNT_Fountain")
        fnt = self.by_name["LMK_FNT_Fountain"]
        bb = fnt["world_aabb"]
        self.assertIsNotNone(bb, "LMK_FNT_Fountain has empty geometry")

        rx = (bb[3] - bb[0]) * 0.5
        ry = (bb[4] - bb[1]) * 0.5
        z_span = bb[5] - bb[2]
        cx = (bb[0] + bb[3]) * 0.5
        cy = (bb[1] + bb[4]) * 0.5

        self.assertTrue(0.8 <= rx <= 1.2, f"Fountain X radius {rx:.3f} m not in [0.8, 1.2]")
        self.assertTrue(0.8 <= ry <= 1.2, f"Fountain Y radius {ry:.3f} m not in [0.8, 1.2]")
        self.assertTrue(4.2 <= z_span <= 4.9, f"Fountain height {z_span:.3f} m not in [4.2, 4.9]")
        self.assertLessEqual(
            ((cx - 5.2) ** 2 + (cy - (-70.0)) ** 2) ** 0.5,
            1.2,
            f"Fountain center ({cx:.2f}, {cy:.2f}) not near (5.2, -70.0)",
        )

        gap = self.metrics["fnt_walkway_min_dist"]
        self.assertIsNotNone(gap, "Failed to compute LMK_FNT_* vs roundabout/walkway gap")
        self.assertLess(
            gap,
            0.05,
            f"LMK_FNT_* disconnected from roundabout/walkway (gap={gap:.4f} m >= 0.05 m)",
        )

    def test_ac03_mc_central_staircase_and_araucarias(self):
        stairs = self._find_prefix("MC_Central_Stair_")
        self.assertGreater(len(stairs), 0, "Missing MC_Central_Stair_* meshes")
        stair_bb = _merge_aabbs([o["world_aabb"] for o in stairs])

        self.assertGreaterEqual(stair_bb[0], 37.5, f"Stair xmin {stair_bb[0]:.2f} < 37.5")
        self.assertLessEqual(stair_bb[3], 53.0, f"Stair xmax {stair_bb[3]:.2f} > 53.0")
        self.assertGreaterEqual(stair_bb[1], -120.9, f"Stair ymin {stair_bb[1]:.2f} < -120.9")
        self.assertLessEqual(stair_bb[4], -112.2, f"Stair ymax {stair_bb[4]:.2f} > -112.2")

        arau = self._find_prefix("MC_Araucaria_")
        self.assertGreaterEqual(len(arau), 2, "Expected at least 2 MC_Araucaria_* objects")

        stair_treads = [
            o for o in stairs if "canopy" not in o["name"].lower() and "roof" not in o["name"].lower()
        ]
        tread_bb = _merge_aabbs([o["world_aabb"] for o in (stair_treads or stairs)])
        tread_cy = (tread_bb[1] + tread_bb[4]) * 0.5

        sides = set()
        for a in arau:
            low_bb = a.get("low_aabb", a["world_aabb"])
            clr = _aabb_xy_dist(low_bb, tread_bb)
            self.assertGreater(
                clr,
                0.0,
                f"{a['name']} planter/base overlaps MC_Central_Stair_* (clr={clr:.3f} m)",
            )
            ay = (low_bb[1] + low_bb[4]) * 0.5
            sides.add("north" if ay > tread_cy else "south")
        self.assertEqual(sides, {"north", "south"}, "Araucarias must flank both N and S sides")

    def test_ac05_generator_assemblies(self):
        for i in range(3):
            name = f"UTL_GEN_Unit_{i}"
            self.assertIn(name, self.by_name, f"Missing {name}")
            bb = self.by_name[name]["world_aabb"]
            self.assertIsNotNone(bb, f"{name} has empty mesh")
            cx = (bb[0] + bb[3]) * 0.5
            cy = (bb[1] + bb[4]) * 0.5
            self.assertTrue(-202.0 <= cx <= -178.0, f"{name} X={cx:.2f} out of [-202, -178]")
            self.assertTrue(-181.0 <= cy <= -166.0, f"{name} Y={cy:.2f} out of [-181, -166]")

        self.assertIn("UTL_GEN_PipeBridge", self.by_name, "Missing UTL_GEN_PipeBridge")
        pb = self.by_name["UTL_GEN_PipeBridge"]
        pb_bb = pb["world_aabb"]
        self.assertIsNotNone(pb_bb, "UTL_GEN_PipeBridge has empty mesh")
        self.assertLessEqual(pb_bb[0], -207.2, "PipeBridge must cross West over RD-WEST-EXIT")
        z_over = pb.get("z_min_over_west_road")
        self.assertIsNotNone(z_over, "UTL_GEN_PipeBridge has no geometry over RD-WEST-EXIT")
        self.assertGreaterEqual(
            z_over,
            4.5,
            f"UTL_GEN_PipeBridge clearance over RD-WEST-EXIT is {z_over:.2f} m (< 4.5 m)",
        )

        self.assertIn("M_Diesel_Generator", self.by_name, "Missing M_Diesel_Generator")
        mdg_bb = self.by_name["M_Diesel_Generator"]["world_aabb"]
        self.assertIsNotNone(mdg_bb)
        mx = (mdg_bb[0] + mdg_bb[3]) * 0.5
        my = (mdg_bb[1] + mdg_bb[4]) * 0.5
        self.assertLessEqual(
            ((mx - (-11.0)) ** 2 + (my - (-94.5)) ** 2) ** 0.5,
            3.0,
            f"M_Diesel_Generator at ({mx:.2f}, {my:.2f}) not near (-11.0, -94.5)",
        )

    def test_ac06_grounds_shelters_fences_and_trees(self):
        for i in range(4):
            self.assertIn(f"HUT_{i}", self.by_name, f"Missing HUT_{i}")
        self.assertGreater(len(self._find_prefix("MiniPark_")), 0, "Missing MiniPark_* objects")
        self.assertGreater(
            len(self._find_prefix("G1_BiotechGarden")), 0, "Missing G1_BiotechGarden*"
        )
        self.assertGreater(
            len(self._find_prefix("Ground_Perimeter_Fence")), 0, "Missing Ground_Perimeter_Fence*"
        )
        self.assertGreater(
            len(self._find_prefix("Campus_Perimeter_Wall")), 0, "Missing Campus_Perimeter_Wall*"
        )
        self.assertGreaterEqual(
            len(self._find_prefix("Crosswalk_")), 4, "Expected >= 4 Crosswalk_* objects"
        )
        self.assertIn("SPT_GND_Shelter_W", self.by_name, "Missing SPT_GND_Shelter_W")
        self.assertIn("SPT_GND_Shelter_E", self.by_name, "Missing SPT_GND_Shelter_E")

        trees = [
            o
            for o in self.objects
            if o["name"].startswith("Tree_") or o["name"].startswith("MC_Araucaria_")
        ]
        self.assertGreaterEqual(len(trees), 40, f"Expected >= 40 trees, found {len(trees)}")

        shade_trees = [o for o in self.objects if o["name"].startswith("Tree_shade_")]
        self.assertGreater(len(shade_trees), 0, "Expected Tree_shade_* objects")
        for t in shade_trees:
            # Bare single-icosphere/cone placeholders have very low face count or single material
            self.assertGreaterEqual(
                t["polygon_count"],
                100,
                f"{t['name']} looks like a bare low-poly blob ({t['polygon_count']} polys)",
            )
            self.assertGreaterEqual(
                len(t["material_names"]),
                2,
                f"{t['name']} must have separate bark and foliage materials",
            )

    def test_ac07_key_interiors_annexes_and_2025_2026_signage(self):
        classrooms = [
            o
            for o in self.objects
            if "Standard_CIT_Classroom" in o["name"]
            or (o.get("instance_collection") and "Standard_CIT_Classroom" in o["instance_collection"])
        ]
        self.assertGreaterEqual(
            len(classrooms),
            49,
            f"Expected >= 49 Standard_CIT_Classroom instances, got {len(classrooms)}",
        )

        host_aabbs = [
            o["world_aabb"]
            for o in self.objects
            if (o["name"].startswith("ACA_C_") or o["name"].startswith("ACA_ABCD_"))
            and o.get("world_aabb") is not None
        ]
        self.assertGreater(len(host_aabbs), 0, "Missing ACA_C_* / ACA_ABCD_* host meshes")
        for cl in classrooms:
            bb = cl.get("world_aabb")
            if bb is None:
                continue
            cx = (bb[0] + bb[3]) * 0.5
            cy = (bb[1] + bb[4]) * 0.5
            inside = any(
                (hb[0] - 1.0) <= cx <= (hb[3] + 1.0) and (hb[1] - 1.0) <= cy <= (hb[4] + 1.0)
                for hb in host_aabbs
            )
            self.assertTrue(inside, f"{cl['name']} center ({cx:.2f}, {cy:.2f}) outside ACA-C/ABCD")

        required_prefixes = [
            "Pennai_",
            "Kavery_",
            "Bharani_",
            "EEE_Lab_",
            "LIB_01_",
            "COE_KUKA_",
            "GYM_G2_",
            "AUD_PRT_",
            "AUD_PRT_ANNEX_",
            "SPT_G4_INDOOR_",
            "MESS_OLD_",
            "HC_ATM_",
        ]
        for pref in required_prefixes:
            with self.subTest(prefix=pref):
                found = self._find_prefix(pref)
                self.assertGreater(len(found), 0, f"Missing non-empty {pref}* objects")

        gym_glass = [
            o
            for o in self.objects
            if (o["name"].startswith("GYM_G2_") or o["name"].startswith("CAN_G2_"))
            and ("glass" in o["name"].lower() or "partition" in o["name"].lower()
                 or any("glass" in m.lower() for m in o["material_names"]))
        ]
        self.assertGreater(
            len(gym_glass),
            0,
            "GYM_G2_* / CAN_G2_* must include a glass partition connecting Gym and Canteen",
        )

        signs = self._find_prefix("Sign_")
        self.assertGreaterEqual(len(signs), 5, "Expected >= 5 2025-2026 Sign_* meshes")

    def test_ac08_scene_integrity_no_people_no_takshashila_pbr_materials(self):
        person_re = re.compile(
            r"(?:^|_)(person|people|human|face|pedestrian|man|woman|crowd|avatar|character)(?:_|\d|$)",
            re.I,
        )
        bad_people = [o["name"] for o in self.objects if person_re.search(o["name"])]
        self.assertEqual(bad_people, [], f"Prohibited person/face objects found: {bad_people}")

        bad_stage = [
            o["name"]
            for o in self.objects
            if "takshashila" in o["name"].lower() or "festival_stage" in o["name"].lower()
        ]
        self.assertEqual(bad_stage, [], f"Prohibited Takshashila stage objects found: {bad_stage}")

        bsdf_mats = [m for m in self.materials if m["has_principled_bsdf"]]
        tex_mats = [m for m in self.materials if len(m["tex_images"]) > 0]
        self.assertGreater(len(bsdf_mats), 10, "Expected PBR Principled BSDF materials")
        self.assertGreater(len(tex_mats), 5, "Expected image-textured PBR materials on landmarks")


if __name__ == "__main__":
    unittest.main()
