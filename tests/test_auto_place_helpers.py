"""Offline unit tests for the automatic place-ingestion helpers."""
from __future__ import annotations
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "auto_place_to_3d.py"
SPEC = importlib.util.spec_from_file_location("auto_place_to_3d", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(module)

class CoordinateTests(unittest.TestCase):
    def test_origin_maps_to_zero(self):
        self.assertEqual(module.local_xy(13.0, 80.0, 13.0, 80.0), (0.0, 0.0))
    def test_east_is_positive_x(self):
        x, y = module.local_xy(13.0, 80.001, 13.0, 80.0)
        self.assertGreater(x, 100.0)
        self.assertAlmostEqual(y, 0.0, places=6)
    def test_bbox_is_symmetric_around_center(self):
        south, west, north, east = module.bounding_box(13.0, 80.0, 300)
        self.assertAlmostEqual(south + north, 26.0)
        self.assertAlmostEqual(west + east, 160.0)
        self.assertGreater(north, south)
        self.assertGreater(east, west)

class InferenceTests(unittest.TestCase):
    def test_height_tag_with_feet(self):
        self.assertAlmostEqual(module.parse_distance_m("30 ft"), 9.144)
    def test_explicit_height_wins(self):
        height, floors, source = module.infer_building_height({"height": "12 m", "building:levels": "3"})
        self.assertEqual(height, 12.0)
        self.assertEqual(floors, 3)
        self.assertEqual(source, "osm_height")
    def test_levels_are_used_when_height_missing(self):
        height, floors, source = module.infer_building_height({"building:levels": "4"})
        self.assertEqual(height, 12.8)
        self.assertEqual(floors, 4)
        self.assertEqual(source, "osm_levels_estimated_height")
    def test_unknown_height_is_marked_as_estimate(self):
        height, floors, source = module.infer_building_height({"building": "yes"})
        self.assertEqual(height, 6.4)
        self.assertEqual(floors, 2)
        self.assertEqual(source, "generic_default_estimate")
    def test_road_width_uses_tag_then_class(self):
        self.assertEqual(module.infer_road_width({"width": "8 m", "highway": "residential"})[0], 8.0)
        self.assertEqual(module.infer_road_width({"highway": "residential"})[0], 5.5)

    def test_normalize_osm_extracts_buildings_roads_and_relation_parts(self):
        sample = {"elements": [
            {"type": "way", "id": 10, "tags": {"building": "yes", "height": "9 m"},
             "geometry": [{"lat": 13.0, "lon": 80.0}, {"lat": 13.0, "lon": 80.001},
                          {"lat": 13.001, "lon": 80.001}, {"lat": 13.0, "lon": 80.0}]},
            {"type": "way", "id": 20, "tags": {"highway": "residential"},
             "geometry": [{"lat": 13.0, "lon": 80.0}, {"lat": 13.0, "lon": 80.001}]},
            {"type": "relation", "id": 30, "tags": {"building": "industrial", "building:levels": "2"},
             "members": [
                 {"type": "way", "role": "outer",
                  "geometry": [{"lat": 13.002, "lon": 80.0}, {"lat": 13.002, "lon": 80.001},
                               {"lat": 13.003, "lon": 80.001}]},
                 {"type": "way", "role": "outer",
                  "geometry": [{"lat": 13.003, "lon": 80.001}, {"lat": 13.003, "lon": 80.0},
                               {"lat": 13.002, "lon": 80.0}]},
             ]},
        ]}
        buildings, roads = module.normalize_osm(sample, 13.0, 80.0)
        self.assertEqual(len(buildings), 2)
        self.assertEqual(len(roads), 1)
        self.assertEqual(buildings[0]["height_m"], 9.0)
        self.assertTrue(str(buildings[1]["osm_id"]).startswith("30-outer"))
        self.assertEqual(len(buildings[1]["footprint_xy_m"]), 4)
        self.assertEqual(buildings[1]["height_confidence"], "medium")

if __name__ == "__main__":
    unittest.main()
