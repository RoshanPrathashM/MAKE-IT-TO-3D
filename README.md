# MAKE-IT-TO-3D

Turn **any real-world place** — a college campus, neighborhood, building complex, park, or landmark — into a **verified, photorealistic 3D world** using an AI coding agent, public reference images, satellite imagery, and **Blender Python**.

Instead of relying on a single blurry photo or hand-sculpting everything from scratch, **MAKE-IT-TO-3D** provides a complete **repeatable engineering workflow, reusable templates, automated QA checks, and multi-format export pipeline** — demonstrated end-to-end with a real-world showcase of **Chennai Institute of Technology (CIT Chennai)**.

![CIT Chennai 3D Campus Aerial Overview](examples/cit-chennai/outputs/renders/stills/01_overview_campus_drone.png)

---

## Why This Repo Exists

When you want an AI model to build a realistic 3D map of a real place, the hardest part is not writing Blender code — it is **gathering accurate spatial truth, preventing overlapping geometry, avoiding blurry/stretched textures, keeping web exports lightweight, and verifying every angle visually**.

Give your AI model:
1. This repository as its **engineering blueprint & working example**
2. A short filled-out copy of [`templates/place_brief_template.md`](templates/place_brief_template.md)
3. The prompt inside [`docs/AI_AGENT_WORKFLOW.md`](docs/AI_AGENT_WORKFLOW.md)

The AI model then collects multi-angle public reference imagery, aligns footprints to satellite coordinates, builds clean modular Blender geometry with real-world PBR textures, renders stills & cinematic drone videos, and verifies clearances automatically.

---

## Workflow Architecture

```mermaid
flowchart LR
    A["1. Collect References<br/>(Satellite + Official Site +<br/>Public Photos + Sketches)"] --> B["2. Blueprint & Anchor<br/>(Metric Coords, OBB Footprints,<br/>Roads & Clearances)"]
    B --> C["3. Texture & Asset Prep<br/>(Seamless PBR Maps, Signage,<br/>Clean PV & Roof Grids)"]
    C --> D["4. Modular Blender Build<br/>(Zones, Foliage, Vehicles,<br/>3D Solar, Interiors, HDRI)"]
    D --> E["5. Automated QA Suite<br/>(SAT Overlaps, BVH Gaps,<br/>GLB Budget, Render Checks)"]
    E --> F["6. Multi-Format Outputs<br/>(.blend · .glb · HTML Viewer ·<br/>PNG Stills · MP4 Drone Films)"]
```

---

## Worked Example: Chennai Institute of Technology (CIT Chennai)

Explore [`examples/cit-chennai/`](examples/cit-chennai/README.md) — a full real-world demonstration built from ~2,500 collected reference photos, Esri zoom-18 satellite imagery, official site/PDF specs, and **25 user-annotated satellite regions**:

- **51 blueprint structures** across 5 modular build zones + **11 road segments** + **17-waypoint collision-free walkthrough**
- **25/25 annotated campus regions** modeled (Main Gate, Health Centre & SBI ATM, Vinayagar Temple, Day Scholar Dining Hall, 3-Tier Fountain, Main Block M + Bronze Statue + Turquoise Reflection Pond, Mini Park + Shelter, C-Wings + Side Cement Hut, Blocks A–D Courtyard Pickleball Court, Operational New Mess, Curved Barrel-Vault Old Mess, Bus Yard + Bus Mechanic Shed + Bus Entrance, West Hostels, KUKA Robotics, Central Library, CITAR, Laundry, Guest House, OAT, Flame Fitness Studio, Arusuvai Food Court, Striped Cricket Ground, Basketball & Grass Volleyball Courts, East Hostels & Rear Blue Lab Sheds)
- **3D tilted rooftop solar panel racks**, smooth curved royal palms, `subdivisions=2` botanical shade trees, realistic yellow CIT buses & sedans, and real-world meter-tiled PBR materials
- **17 / 17 automated tests passing** (`unittest` blueprint SAT clearances + Blender 3D BVH geometry checks + GLB/MP4 validation)

| Main Entrance Gate & Cumulus Sky | Main Block M, Statue & Turquoise Pond |
| :---: | :---: |
| ![Main Gate](examples/cit-chennai/outputs/renders/stills/02_main_gate_sh113_setback.png) | ![Main Block M](examples/cit-chennai/outputs/renders/stills/04_main_block_m_statue_pond.png) |

| Blocks A–D Pickleball & 3D Solar Racks | East Campus: OAT, Flame Gym & Cricket Ground |
| :---: | :---: |
| ![Pickleball Courtyard](examples/cit-chennai/outputs/renders/stills/23_pickleball_court_abcd.png) | ![East Campus](examples/cit-chennai/outputs/renders/stills/07_canteen_oat_gym_g1_huts.png) |

| Bus Yard, Mechanic Shed & West Canteen | Satellite Blueprint Overlay |
| :---: | :---: |
| ![Bus Yard](examples/cit-chennai/outputs/renders/stills/24_bus_mechanic_shed_and_west_canteen.png) | ![Blueprint Overlay](examples/cit-chennai/blueprint/blueprint_master_satellite_overlay.png) |

---

## Multi-Format Outputs Included

Every example produces multiple ready-to-use formats (details in [`docs/OUTPUT_FORMATS.md`](docs/OUTPUT_FORMATS.md)):

| Format | Example File | Size | Use Case |
| :--- | :--- | :---: | :--- |
| **Blender Master** | [`cit_campus_v6_master.blend`](examples/cit-chennai/outputs/models/cit_campus_v6_master.blend) | `29.9 MB` | Full editable 3D scene with packed textures & HDRI |
| **Web GLB (glTF 2.0)** | [`cit_campus_v6_web.glb`](examples/cit-chennai/outputs/models/cit_campus_v6_web.glb) | `24.3 MB` | Fast Three.js / web / AR / Unity / Unreal import (`< 25 MB` target) |
| **Interactive HTML** | [`cit_campus_v6_viewer.html`](examples/cit-chennai/outputs/viewer/cit_campus_v6_viewer.html) | `10 KB` | Interactive orbit/zoom 3D web viewer (serve locally via HTTP) |
| **Side-by-Side QA HTML** | [`v6_side_by_side_review.html`](examples/cit-chennai/outputs/viewer/v6_side_by_side_review.html) | `1.6 MB` | Visual review report |
| **HD PNG Stills (×24)** | [`outputs/renders/stills/`](examples/cit-chennai/outputs/renders/stills/) | `16.8 MB` | Exterior, aerial & interior showcase frames |
| **30s Silent Drone Reel** | [`cit_campus_v6_30s_clean.mp4`](examples/cit-chennai/outputs/videos/cit_campus_v6_30s_clean.mp4) | HD MP4 | Pure clean drone footage — zero sound, zero captions |
| **2-Min Cinematic Tour** | [`cit_campus_v6_cinematic_tour.mp4`](examples/cit-chennai/outputs/videos/cit_campus_v6_cinematic_tour.mp4) | HD MP4 | 12-shot film with titles & soft original ambient music |
| **Ground Walkthrough** | [`cit_campus_v6_walkthrough.mp4`](examples/cit-chennai/outputs/videos/cit_campus_v6_walkthrough.mp4) | `1.9 MB` | Collision-free eye-level walkthrough (`17` waypoints) |

---

## Repository Structure

```text
MAKE-IT-TO-3D/
├── README.md                          # Project overview & quickstart
├── LICENSE                            # MIT License
├── .gitignore                         # Protects .env, caches, logs & raw render frames
├── .env.example                       # Optional API key template (no secrets)
├── requirements.txt                   # Python dependencies for texture/audio/video/QA tools
├── docs/
│   ├── AI_AGENT_WORKFLOW.md           # Reusable step-by-step guide & prompt for ANY place
│   └── OUTPUT_FORMATS.md              # Breakdown of .blend, .glb, HTML, PNG & MP4 outputs
├── templates/
│   └── place_brief_template.md        # Blank template to describe your own campus/place
└── examples/
    └── cit-chennai/                   # Full worked showcase: CIT Chennai
        ├── README.md
        ├── blueprint/                 # Satellite overlay, blueprint JSON & web/PDF audit
        ├── pipeline/                  # Modular Blender 5.3 + PBR + Music + Video scripts
        ├── tests/                     # 17 automated unittest QA checks
        ├── textures/                  # Compact seamless PBR maps & clean signage
        └── outputs/                   # .blend, .glb, HTML viewers, 24 PNG stills & 3 MP4s
```

---

## Quickstart: Recreate Your Own Place

1. **Install prerequisites:**
   - [Blender](https://www.blender.org/download/) `4.2+` / `5.x`
   - Python `3.10+` and `ffmpeg` on your `PATH`
   - Install Python helper packages:
     ```bash
     pip install -r requirements.txt
     ```
2. *(Optional)* Copy `.env.example` to `.env` if you want to fetch extra satellite/place data via APIs — **never commit `.env`**.
3. Copy [`templates/place_brief_template.md`](templates/place_brief_template.md), fill in your place name, coordinates, landmarks, and any sketches or satellite annotations.
4. Open [`docs/AI_AGENT_WORKFLOW.md`](docs/AI_AGENT_WORKFLOW.md) and give the starter prompt to your AI coding agent.

### Preview the CIT Chennai Interactive 3D Viewer Locally

```bash
cd examples/cit-chennai/outputs
python -m http.server 8000
# Open http://localhost:8000/viewer/cit_campus_v6_viewer.html
```

---

## Privacy & Safety Guidelines

- This repo contains **no real API keys, tokens, or credentials**.
- Reference photos are used solely to infer architectural layout, heights, materials, and proportions — **no real human faces or personal portraits** are placed in the generated 3D world.
- This repository is an open, living example that will continue to be refined and improved over time.


## Automatic Place-to-3D Prototype

The repository now also has an experimental, reusable location-driven pipeline that is separate from the CIT-specific showcase. Give it a place name, collect public OpenStreetMap footprints/roads and source metadata, add your own reference files, and optionally generate a Blender .blend plus .glb blockout.

See [Automatic Place-to-3D MVP](docs/AUTO_PLACE_TO_3D_MVP.md) for setup and usage, and [Product Vision](docs/PRODUCT_VISION.md) for the intended AI-assisted product journey and future stages.

**Prototype limitation:** the first version generates a map-based blockout. It does not yet use an AI vision model to reconstruct exact facades, roofs, or interiors.

## License

Released under the [MIT License](LICENSE).
