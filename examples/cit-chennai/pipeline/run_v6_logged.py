import sys, traceback, runpy
LOG = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build\v6_build_run.log"
f = open(LOG, "w", encoding="utf-8", buffering=1)
sys.stdout = f
sys.stderr = f
try:
    print("STARTING v6_master build...")
    runpy.run_path(r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build\pipeline\build_cit_campus_v6.py", run_name="__main__")
    print("DONE_OK")
except Exception:
    traceback.print_exc()
finally:
    f.close()
