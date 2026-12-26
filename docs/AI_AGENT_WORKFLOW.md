# AI Agent Workflow: Turn Any Real-World Place into 3D

Follow this 6-stage playbook whenever you ask an AI coding agent (with file + terminal + Blender access) to turn a **new place** — college campus, school, hospital, office park, village, or landmark — into a high-detail 3D world.

---

## Copy-Paste Starter Prompt for Your AI Model

```text
Use the MAKE-IT-TO-3D repository as your reference architecture and quality benchmark.
I want you to build a realistic, multi-format 3D world of: <PLACE NAME>, <CITY, COUNTRY>.
Center coordinates (lat, lon): <LAT, LON>

Follow docs/AI_AGENT_WORKFLOW.md stage by stage:
1. Gather public multi-angle reference images, official website dimensions/facts, satellite imagery, and my sketches/annotations.
2. Build a metric 2D blueprint anchored to the satellite image with zero unintended OBB overlaps and verified road clearances.
3. Synthesize compact, seamless, world-space-tiled PBR textures and crisp architectural signage.
4. Build the modular Blender Python pipeline (terrain, roads, curbs, zone buildings, 3D rooftop equipment/solar, instanced foliage & vehicles, key interiors, HDRI sky).
5. Run automated QA tests (blueprint clearances, 3D geometry checks, GLB < 25 MB budget) and visually inspect rendered stills from every major zone.
6. Export multi-format deliverables: .blend, web-optimized .glb, interactive Three.js .html viewer, PNG stills, and MP4 drone tour video(s).

Never commit secrets (.env), never include real human faces/portraits in the 3D scene, and verify every rendered output visually before declaring done.
```

---

## Stage-by-Stage Engineering Rules

### Stage 1 — Multi-Source Data Collection & Ground Truth
- **Satellite base:** Capture an orthographic zoom-18+ satellite image (Esri World Imagery, Google Maps Static API, or OpenStreetMap + Overpass polygons). Record exact image pixel-to-meter scale `(m_per_px_x, m_per_px_y)` anchored to one unmistakable landmark (e.g., Main Gate).
- **Group photos by place:** Before modeling a building, cluster all photos showing that same building from different angles (front, rear, roof, courtyard, interior) so colors, roof shapes (flat vs pitched vs barrel-vault), heights, and window grids match reality.
- **Priority hierarchy:** Direct user annotations/sketches > verified satellite outlines > official website/PDF specs > public aerial/ground photos > inferred architectural context.

### Stage 2 — Metric 2D Blueprint & Clearance Checks
- Define every building, court, park, parking lot, road, perimeter wall, and walkthrough waypoint in a single source-of-truth Python module (see [`examples/cit-chennai/pipeline/core_blueprint_v6.py`](../examples/cit-chennai/pipeline/core_blueprint_v6.py)).
- Store each structure as an **oriented bounding box (OBB)**: `(center_x, center_y, width_x, length_y, yaw_deg, floors, height_m)`.
- Run 2D Separating Axis Theorem (SAT) overlap checks so:
  - No buildings accidentally intersect each other or overlap roads.
  - Compound walls stop cleanly at gate wing walls (prevents **Z-fighting**!).
  - Ground-level walkthrough splines clear all obstacles and curbs.

### Stage 3 — Compact World-Space PBR Textures & Signage
- **Critical UV rule:** Never normalize box UVs to `[0..1]` across huge meshes (a 130 m field becomes 1 blurry pixel!). Tile UVs in **real-world meters** (e.g., `4 m` for stucco/brick/pavers, `6–8 m` for asphalt, `16–18 m` for striped sports turf).
- Use **shared, compact generated textures** (`1–200 KB`) for repeating elements: solar PV grids, 2×2 reflective window glass, corrugated metal ribs (`albedo + normal`), woven thatch, granite, and asphalt.
- Keep **GLB size under `25 MB`** for smooth web viewing by using **shared mesh data-blocks / collection instancing** for repeated trees, classrooms, cars, buses, and lamps.

### Stage 4 — Modular Blender Build (`zone1`–`zoneN`)
- Split the world into logical zones (Front Axis, Main Complex, South, West, East, etc.) plus:
  - **Terrain & Roads:** Large smooth horizon skirt (avoids floating-island cutoffs), road ribbons with raised curbs/sidewalks/crosswalks, lane dashes.
  - **Hero Details:** True **3D tilted rooftop solar panel racks** (casts real geometric shadows!), curved barrel-vault or corrugated turbine-vented roofs, rooftop stair/lift penthouses, water tanks, entrance porticos, glass partitions, and clean crisp fascia signage.
  - **Organic Context:** Sample the satellite image greenness index (`ExG = 2G - R - B`) to scatter instanced branching shade trees & smooth-arched palms where real trees exist. Add subtle low-detail surrounding neighborhood context blocks outside the perimeter.
  - **Lighting & Water:** Use a real cloudy HDRI sky (`world` shader only so it doesn't bloat `.glb`!). Hollow out pool/pond coping caps as 4 perimeter rims so translucent glossy turquoise water reveals mosaic tile floors underneath.

### Stage 5 — Automated Testing & Visual Inspection
- Write automated checks modeled on [`examples/cit-chennai/tests/`](../examples/cit-chennai/tests/):
  - Blueprint SAT clearances & spline collision check
  - Blender headless scene check (required objects, tree poly quality, interior presence, zero prohibited names, PBR materials present)
  - GLB binary header validation + strict `< 25 MB` size cap + non-blank stills + valid H.264 MP4 probe
- **Always visually inspect rendered stills** from ground, rooftop, interior, and drone angles — automated tests catch math bugs, while eye-inspection catches Z-fighting, solid lids over ponds, shadowed signs, or stretched textures!

### Stage 6 — Multi-Format Export & Cinematic Videos
- Export editable `.blend` (`pack_all()`), master `.glb`, web `< 25 MB` `.glb`, interactive Three.js `.html` viewer, and HD PNG stills.
- Render **multi-shot drone films** cleanly with `ffmpeg`:
  - **Silent clean reel (`~30 s`, `-an`, zero text)** for portfolios, reels, and embeds.
  - **Cinematic tour (`~2 min`)** with subtle lower-third cards, cross-dissolves, and soft copyright-free ambient music composed procedurally via `numpy` + `scipy` (see [`compose_cinematic_music_v6.py`](../examples/cit-chennai/pipeline/compose_cinematic_music_v6.py)).
  - Tip: When converting low-fps 3D frame sequences to 24 fps, use `framerate=fps=24:interp_start=215:interp_end=255:scene=100` to avoid double-exposure ghosting on fast drone pans!
