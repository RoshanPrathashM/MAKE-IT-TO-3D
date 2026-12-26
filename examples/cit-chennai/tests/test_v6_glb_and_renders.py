"""Black-box acceptance tests for filesystem immutability, GLB exports, stills, and walkthrough video."""

import hashlib
import json
import os
import struct
import subprocess
import unittest

import cv2
import numpy as np
from PIL import Image

V6_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLENDER_3D_ROOT = os.path.abspath(os.path.join(V6_ROOT, ".."))
BASELINE_JSON = (
    r"C:\Users\Roshan Prathash M\.gemini\antigravity\scratch\teamwork"
    r"\3324f016-bde3-40e3-a295-4e1bcc71cae9\.agents\teamwork"
    r"\subagents\test_writer\baseline_mtimes.json"
)

WEB_GLB_MAX_BYTES = 26_214_400  # 25 MB

REQUIRED_STILLS = [
    "01_overview_campus_drone.png",
    "02_main_gate_sh113_setback.png",
    "03_fountain_and_walkway.png",
    "04_main_block_m_statue_pond.png",
    "05_mc_central_staircase.png",
    "06_dining_hall_and_temple.png",
    "07_canteen_oat_gym_g1_huts.png",
    "08_food_court_g4_aud_clearance.png",
    "09_ground_fence_shelters_labs.png",
    "10_west_hostels_utl_gen.png",
    "11_zone_ab_new_mess_busyard.png",
    "12_east_hostels_backgate.png",
    "13_int_main_block_pennai_hall.png",
    "14_int_standard_classroom.png",
    "15_int_eee_machines_lab.png",
    "16_int_parthasarathy_auditorium.png",
    "17_int_flame_gym_glass_partition.png",
    "18_int_central_library.png",
    "19_int_kuka_robotics.png",
]


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _scan_tree(root, skip_top_names=()):
    entries = {}
    for dp, dns, fns in os.walk(root):
        if dp == root and skip_top_names:
            dns[:] = [d for d in dns if d not in skip_top_names]
        for fn in sorted(fns):
            if dp == root and fn in skip_top_names:
                continue
            fp = os.path.join(dp, fn)
            rel = os.path.relpath(fp, root).replace("\\", "/")
            st = os.stat(fp)
            entries[rel] = {
                "size": st.st_size,
                "mtime_ns": st.st_mtime_ns,
            }
    return entries


def _validate_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 20:
        raise AssertionError(f"GLB too small: {path}")
    magic, version, total_len = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:
        raise AssertionError(f"Invalid GLB magic {hex(magic)} in {path}")
    if version != 2:
        raise AssertionError(f"Unexpected glTF version {version} in {path}")
    if total_len != len(data):
        raise AssertionError(f"GLB length mismatch ({total_len} != {len(data)}) in {path}")

    json_len, json_type = struct.unpack_from("<II", data, 12)
    if json_type != 0x4E4F534A:
        raise AssertionError(f"GLB chunk 0 is not JSON in {path}")
    json_bytes = data[20 : 20 + json_len]
    gltf = json.loads(json_bytes.decode("utf-8"))

    if gltf.get("asset", {}).get("version") != "2.0":
        raise AssertionError(f"glTF asset.version != 2.0 in {path}")
    if not gltf.get("scenes") or not gltf.get("nodes") or not gltf.get("meshes"):
        raise AssertionError(f"GLB missing scenes/nodes/meshes in {path}")

    bin_offset = 20 + json_len
    if bin_offset + 8 > len(data):
        raise AssertionError(f"GLB missing BIN chunk in {path}")
    bin_len, bin_type = struct.unpack_from("<II", data, bin_offset)
    if bin_type != 0x004E4942 or bin_len == 0:
        raise AssertionError(f"Invalid or empty BIN chunk in {path}")
    return gltf


class TestV6GlbAndRenders(unittest.TestCase):
    def test_ac08_filesystem_immutability(self):
        self.assertTrue(os.path.isfile(BASELINE_JSON), f"Missing baseline: {BASELINE_JSON}")
        with open(BASELINE_JSON, "r", encoding="utf-8") as f:
            baseline = json.load(f)

        # Check top-level entries in 06_blender_3d excluding v6_clean_build
        expected_top = baseline["blender_3d_top_entries_excluding_v6"]
        actual_top = sorted(
            e for e in os.listdir(BLENDER_3D_ROOT) if e != "v6_clean_build"
        )
        self.assertEqual(
            actual_top,
            expected_top,
            f"Unexpected top-level change in 06_blender_3d outside v6_clean_build: {actual_top} != {expected_top}",
        )

        for key, skip in (("cit_3d_map", ()), ("blender_3d_non_v6", ("v6_clean_build",))):
            snap = baseline[key]
            root = snap["root"]
            expected_files = snap["files"]
            actual_files = _scan_tree(root, skip_top_names=skip)

            with self.subTest(protected_root=key):
                missing = sorted(set(expected_files.keys()) - set(actual_files.keys()))
                added = sorted(set(actual_files.keys()) - set(expected_files.keys()))
                self.assertEqual(missing, [], f"Deleted files in {key}: {missing[:10]}")
                self.assertEqual(added, [], f"Added files in {key}: {added[:10]}")

                changed = []
                for rel, exp in expected_files.items():
                    act = actual_files[rel]
                    if act["size"] != exp["size"] or act["mtime_ns"] != exp["mtime_ns"]:
                        fp = os.path.join(root, rel)
                        act_hash = _sha256_file(fp)
                        changed.append((rel, exp["size"], act["size"], act_hash == exp["sha256"]))
                self.assertEqual(
                    changed,
                    [],
                    f"Modified files detected in protected {key}: {changed[:10]}",
                )

    def test_ac09_blend_and_glb_deliverables(self):
        master_blend = os.path.join(V6_ROOT, "cit_campus_v6_master.blend")
        master_glb = os.path.join(V6_ROOT, "cit_campus_v6_master.glb")
        web_glb = os.path.join(V6_ROOT, "cit_campus_v6_web.glb")

        self.assertTrue(os.path.isfile(master_blend), f"Missing {master_blend}")
        self.assertGreater(os.path.getsize(master_blend), 0)

        self.assertTrue(os.path.isfile(master_glb), f"Missing {master_glb}")
        master_gltf = _validate_glb(master_glb)
        self.assertGreater(len(master_gltf["meshes"]), 10)

        self.assertTrue(os.path.isfile(web_glb), f"Missing {web_glb}")
        web_size = os.path.getsize(web_glb)
        self.assertLess(
            web_size,
            WEB_GLB_MAX_BYTES,
            f"cit_campus_v6_web.glb is {web_size} bytes (>= {WEB_GLB_MAX_BYTES} / 25 MB)",
        )
        web_gltf = _validate_glb(web_glb)
        self.assertGreater(len(web_gltf["meshes"]), 10)

    def test_ac09_all_19_stills_present_and_non_blank(self):
        stills_dir = os.path.join(V6_ROOT, "renders", "stills")
        self.assertTrue(os.path.isdir(stills_dir), f"Missing stills directory: {stills_dir}")

        for fname in REQUIRED_STILLS:
            fpath = os.path.join(stills_dir, fname)
            with self.subTest(still=fname):
                self.assertTrue(os.path.isfile(fpath), f"Missing rendered still: {fpath}")
                with Image.open(fpath) as img:
                    self.assertIn(img.mode, ("RGB", "RGBA"))
                    w, h = img.size
                    self.assertGreaterEqual(w, 640, f"{fname} width {w} < 640")
                    self.assertGreaterEqual(h, 360, f"{fname} height {h} < 360")
                    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
                    std = float(np.std(arr))
                    self.assertGreater(std, 5.0, f"{fname} appears blank/uniform (std={std:.2f})")

    def test_ac09_walkthrough_mp4_valid_h264(self):
        mp4_path = os.path.join(V6_ROOT, "renders", "cit_campus_v6_walkthrough.mp4")
        self.assertTrue(os.path.isfile(mp4_path), f"Missing walkthrough video: {mp4_path}")
        self.assertGreater(os.path.getsize(mp4_path), 0)

        probe_cmd = [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_name,width,height,nb_frames",
            "-of",
            "json",
            mp4_path,
        ]
        res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
        meta = json.loads(res.stdout)
        duration = float(meta["format"]["duration"])
        self.assertGreaterEqual(duration, 10.0, f"Walkthrough duration {duration:.2f} s < 10.0 s")

        video_streams = [s for s in meta.get("streams", []) if s.get("codec_name")]
        self.assertTrue(
            any(s["codec_name"] == "h264" for s in video_streams),
            f"Expected H.264 stream, got: {video_streams}",
        )

        cap = cv2.VideoCapture(mp4_path)
        self.assertTrue(cap.isOpened(), f"OpenCV failed to open {mp4_path}")
        try:
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.assertGreaterEqual(total_frames, 200, f"Too few frames: {total_frames}")
            for idx in (0, total_frames // 2, max(0, total_frames - 2)):
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ok, frame = cap.read()
                self.assertTrue(ok and frame is not None, f"Failed to read frame {idx}")
                std = float(np.std(frame))
                self.assertGreater(std, 5.0, f"Video frame {idx} appears blank (std={std:.2f})")
        finally:
            cap.release()


if __name__ == "__main__":
    unittest.main()
