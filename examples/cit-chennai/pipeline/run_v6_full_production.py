import os
import sys
import traceback

LOG = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build\v6_full_production.log"
f = open(LOG, "w", encoding="utf-8", buffering=1)
sys.stdout = f
sys.stderr = f
try:
    v6_root = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build"
    if v6_root not in sys.path:
        sys.path.insert(0, v6_root)
    from pipeline.build_cit_campus_v6 import main
    main()
except Exception:
    traceback.print_exc()
finally:
    f.close()
