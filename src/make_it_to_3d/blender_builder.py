"""Blender-side generator for the generic OpenStreetMap blockout MVP.

Creates terrain, road ribbons, extruded building footprints, estimated facade
windows, a camera and lighting, then saves an editable .blend and exports a .glb.
"""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--blueprint", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args(argv)

def collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col

def move_to(obj, collection_name):
    target = collection(collection_name)
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    target.objects.link(obj)
    return obj

def material(name, color, roughness=0.82, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    if shader:
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metallic
    return mat

def make_mesh(name, vertices, faces, mat, collection_name):
    if not vertices or not faces:
        return None
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    move_to(obj, collection_name)
    obj.data.materials.append(mat)
    return obj

def create_building(building, facade, roof, glass):
    points = [(float(p[0]), float(p[1])) for p in building.get("footprint_xy_m", [])]
    if len(points) < 3:
        return False, 0
    if math.dist(points[0], points[-1]) < 0.01:
        points.pop()
    n = len(points)
    height = max(2.5, float(building.get("height_m", 6.4)))
    floors = max(1, int(building.get("levels", 2)))
    vertices = [(x, y, 0.0) for x, y in points] + [(x, y, height) for x, y in points]
    faces = [tuple(range(n))]
    faces.extend((i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n))
    faces.append(tuple(range(n, 2 * n)))
    name = str(building.get("name") or f"OSM_Building_{building.get('osm_id', 'unknown')}")
    obj = make_mesh(f"Building_{building.get('osm_id', 'unknown')}_{name[:32]}",
                    vertices, faces, facade, "Buildings")
    if obj:
        obj.data.materials.append(roof)
        if len(obj.data.polygons) >= 2:
            obj.data.polygons[-1].material_index = 1
        obj["osm_id"] = str(building.get("osm_id", ""))
        obj["building_name"] = name
        obj["height_m"] = height
        obj["levels"] = floors
        obj["height_source"] = str(building.get("height_source", "unknown"))
        obj["height_confidence"] = str(building.get("height_confidence", "unknown"))
        obj["data_source"] = "OpenStreetMap"

    # Facade glazing is procedurally estimated; it is not extracted from photos.
    window_vertices, window_faces = [], []
    signed_area = sum(points[i][0] * points[(i + 1) % n][1] -
                      points[(i + 1) % n][0] * points[i][1] for i in range(n))
    ccw = signed_area > 0
    floor_height = height / floors
    for i in range(n):
        ax, ay = points[i]
        bx, by = points[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        if length < 4.0:
            continue
        ux, uy = dx / length, dy / length
        outward = (dy / length, -dx / length) if ccw else (-dy / length, dx / length)
        bays = min(16, max(1, int(length / 4.0)))
        spacing = length / bays
        pane_width = min(1.35, spacing * 0.52)
        pane_height = min(1.35, floor_height * 0.48)
        for floor in range(floors):
            z0 = floor * floor_height + max(0.75, floor_height * 0.28)
            z1 = min(height - 0.25, z0 + pane_height)
            if z1 <= z0:
                continue
            for bay in range(bays):
                centre, half = (bay + 0.5) * spacing, pane_width * 0.5
                left = (ax + ux * (centre - half) + outward[0] * 0.025,
                        ay + uy * (centre - half) + outward[1] * 0.025)
                right = (ax + ux * (centre + half) + outward[0] * 0.025,
                         ay + uy * (centre + half) + outward[1] * 0.025)
                base = len(window_vertices)
                window_vertices.extend([
                    (left[0], left[1], z0), (right[0], right[1], z0),
                    (right[0], right[1], z1), (left[0], left[1], z1),
                ])
                window_faces.append((base, base + 1, base + 2, base + 3))
    if window_faces:
        windows = make_mesh(f"Windows_{building.get('osm_id', 'unknown')}",
                            window_vertices, window_faces, glass, "Facade_Details")
        if windows:
            windows["detail_type"] = "procedural_placeholder_windows"
    return obj is not None, len(window_faces)

def create_roads(roads, road_mat):
    made = 0
    for road in roads:
        points = road.get("path_xy_m", [])
        if len(points) < 2:
            continue
        half_width = max(0.75, float(road.get("width_m", 4.0)) / 2.0)
        vertices, faces = [], []
        for a, b in zip(points, points[1:]):
            ax, ay = float(a[0]), float(a[1])
            bx, by = float(b[0]), float(b[1])
            dx, dy = bx - ax, by - ay
            length = math.hypot(dx, dy)
            if length < 0.05:
                continue
            nx, ny = (-dy / length) * half_width, (dx / length) * half_width
            base = len(vertices)
            vertices.extend([
                (ax + nx, ay + ny, 0.025), (bx + nx, by + ny, 0.025),
                (bx - nx, by - ny, 0.025), (ax - nx, ay - ny, 0.025),
            ])
            faces.append((base, base + 1, base + 2, base + 3))
        obj = make_mesh(f"Road_{road.get('osm_id', made)}_{road.get('highway', 'road')}",
                        vertices, faces, road_mat, "Roads")
        if obj:
            obj["data_source"] = "OpenStreetMap"
            obj["width_m"] = float(road.get("width_m", 4.0))
            obj["width_source"] = str(road.get("width_source", "estimate"))
            made += 1
    return made

def setup_scene(blueprint, output_dir):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    terrain_mat = material("Ground_Grass_Blockout", (0.20, 0.29, 0.16, 1.0))
    road_mat = material("Road_Asphalt_Blockout", (0.075, 0.08, 0.085, 1.0))
    facade = material("Building_Facade_Inferred", (0.64, 0.59, 0.49, 1.0))
    roof = material("Roof_Concrete_Inferred", (0.28, 0.30, 0.31, 1.0))
    glass = material("Windows_Inferred", (0.055, 0.22, 0.32, 1.0), 0.22, 0.25)

    radius = float(blueprint.get("place", {}).get("radius_m", 300.0))
    ground_size = max(2.0 * radius + 60.0, 100.0)
    bpy.ops.mesh.primitive_plane_add(size=ground_size, location=(0.0, 0.0, -0.12))
    ground = bpy.context.object
    ground.name = "Site_Ground_Placeholders"
    move_to(ground, "Terrain")
    ground.data.materials.append(terrain_mat)

    road_count = create_roads(blueprint.get("roads", []), road_mat)
    building_count, window_count = 0, 0
    for item in blueprint.get("buildings", []):
        ok, windows = create_building(item, facade, roof, glass)
        building_count += int(ok)
        window_count += windows

    scene = bpy.context.scene
    scene["source_attribution"] = str(blueprint.get("osm_attribution", "© OpenStreetMap contributors"))
    scene["coordinate_system"] = str(blueprint.get("coordinate_system", ""))
    scene["project_name"] = str(blueprint.get("project_name", "place_3d"))
    engines = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1440, 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    world = bpy.data.worlds.new("Place_World")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.52, 0.68, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    light_data = bpy.data.lights.new("Sun", "SUN")
    light_data.energy = 2.2
    light_obj = bpy.data.objects.new("Sun", light_data)
    light_obj.rotation_euler = (math.radians(25), math.radians(-25), math.radians(-30))
    collection("Lighting").objects.link(light_obj)

    cam_data = bpy.data.cameras.new("Overview_Camera")
    cam = bpy.data.objects.new("Overview_Camera", cam_data)
    collection("Cameras").objects.link(cam)
    cam.location = (ground_size * 0.62, -ground_size * 0.72, ground_size * 0.72)
    cam.rotation_euler = (Vector((0, 0, 0)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 38
    scene.camera = cam

    output_dir.mkdir(parents=True, exist_ok=True)
    project_stem = str(blueprint.get("project_name", "place_3d"))
    blend_path = output_dir / f"{project_stem}_blockout.blend"
    glb_path = output_dir / f"{project_stem}_blockout.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB",
                              export_image_format="JPEG", export_image_quality=80)
    report = {
        "build_status": "success", "build_type": "OSM footprint extrusion blockout",
        "buildings_created": building_count, "road_segments_created": road_count,
        "procedural_window_panels": window_count, "blend_file": str(blend_path),
        "glb_file": str(glb_path),
        "accuracy_warning": "Approximate visual blockout, not a surveyed architectural model.",
    }
    (output_dir / "build_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report

def main():
    args = parse_args()
    blueprint_path = Path(args.blueprint).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
    setup_scene(blueprint, output_dir)

if __name__ == "__main__":
    main()
