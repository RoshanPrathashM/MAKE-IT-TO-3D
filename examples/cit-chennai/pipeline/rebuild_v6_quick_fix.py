import os, sys, traceback
LOG = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build\v6_quick_fix.log"
f = open(LOG, "w", encoding="utf-8", buffering=1)
sys.stdout = f
sys.stderr = f
try:
    v6_root = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build"
    if v6_root not in sys.path:
        sys.path.insert(0, v6_root)
    import bpy
    from pipeline.core_blueprint_v6 import get_blueprint_v6
    from pipeline.materials_v6 import setup_world_sky_v6
    from pipeline.terrain_roads_v6 import build_terrain_roads_and_perimeter
    from pipeline.zones.zone1_front import build_zone1_front
    from pipeline.zones.zone2_mainblock import build_zone2_mainblock
    from pipeline.zones.zone3_south import build_zone3_south
    from pipeline.zones.zone4_west import build_zone4_west
    from pipeline.zones.zone5_east import build_zone5_east
    from pipeline.build_cit_campus_v6 import clear_scene, export_glbs, configure_render_engine, make_camera, STILLS_DIR

    clear_scene()
    bp = get_blueprint_v6()
    setup_world_sky_v6(sun_elevation_deg=40.0, sun_rotation_deg=218.0, strength=0.45)
    build_terrain_roads_and_perimeter(bp)
    build_zone1_front(bp)
    build_zone2_mainblock(bp)
    build_zone3_south(bp)
    build_zone4_west(bp)
    build_zone5_east(bp)

    blend_path = os.path.join(v6_root, "cit_campus_v6_master.blend")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"SAVED FIXED BLEND: {blend_path}")

    export_glbs()

    configure_render_engine(engine="EEVEE", res_x=960, res_y=540, samples=16)
    sc = bpy.context.scene
    for fname, loc, tgt, lens in (
        ("02_main_gate_sh113_setback.png", (-14.0, 29.0, 4.2), (3.5, -2.5, 2.8), 24.0),
        ("10_west_hostels_utl_gen.png", (-145.0, -135.0, 42.0), (-205.0, -195.0, 8.0), 26.0),
    ):
        sc.camera = make_camera(f"CamFix_{fname}", loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(STILLS_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print("RE-RENDERED:", fname)
    print("QUICK_FIX_DONE_OK")
except Exception:
    traceback.print_exc()
finally:
    f.close()
