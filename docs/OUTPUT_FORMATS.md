# Supported Output Formats

MAKE-IT-TO-3D exports a single verified 3D world into multiple formats tailored for editing, web exploration, presentations, and video sharing:

| Format | Extension | Purpose | How Generated |
| :--- | :---: | :--- | :--- |
| **Blender Project** | `.blend` | Full editable scene (meshes, modifiers, shaders, lights, cameras, packed textures) | `bpy.ops.wm.save_as_mainfile()` after `bpy.ops.file.pack_all()` |
| **glTF 2.0 Binary (Master)** | `.glb` | High-quality portable 3D asset for Unity, Unreal, Godot, Blender, or viewers | `bpy.ops.export_scene.gltf(export_format="GLB", export_apply=False)` |
| **glTF 2.0 Binary (Web)** | `.glb` | Compressed web-ready build kept strictly under **`25 MB`** via instancing + JPEG compression | `export_image_format="JPEG", export_image_quality=72, export_apply=False` |
| **Interactive Web Viewer** | `.html` | Browser-based Three.js explorer with orbit/pan/zoom & landmark camera presets | Static HTML loading the web `.glb` over HTTP |
| **Visual QA Review Sheet** | `.html` | Side-by-side comparison page pairing blueprint/reference views with rendered stills | `make_side_by_side_review.py` |
| **Showcase Stills** | `.png` | Crisp exterior, aerial, courtyard, and interior camera renders (`960×540` / `1280×720`) | Blender EEVEE / Cycles batch render |
| **Cinematic Drone Tour** | `.mp4` | 12-shot HD `1280×720` H.264 showcase with cross-dissolves, titles & soft ambient AAC music | `render_cinematic_film_v6.py` + `compose_cinematic_music_v6.py` |
| **Clean Silent Reel** | `.mp4` | Pure 30s HD `1280×720` drone reel — zero sound (`-an`), zero captions or text | `ffmpeg` assembly from raw Blender drone sequences |
| **Walkthrough Clip** | `.mp4` | Ground-level eye-height (`1.65 m`) tour following verified collision-free waypoints | `build_cit_campus_v6.py` |
| **Blueprint & Audit Data** | `.json` | Machine-readable OBB coordinates, roads, perimeter, waypoints & source metadata | `core_blueprint_v6.py` |

## Additional Export Formats You Can Add Easily

From the generated `.blend` file, Blender natively exports:
- **`.fbx`** — Autodesk / Unreal / Maya / Mixamo
- **`.obj` + `.mtl`** — Universal legacy 3D format
- **`.usdz` / `.usd`** — Apple Vision Pro / AR Quick Look / Omniverse
- **`.stl` / `.3mf`** — 3D printing scaled campus maquettes
