# Example Project: Chennai Institute of Technology (CIT Chennai)

> **This is an example only.** The main product is the general-purpose MAKE-IT-TO-3D core at the repository root. CIT-specific assets, coordinates and modelling scripts demonstrate one application of that core; they are not the product's default project or architecture.

This directory contains the complete real-world showcase of **MAKE-IT-TO-3D**, modeling **Chennai Institute of Technology (Sarathy Nagar, Kundrathur, Chennai)** from multi-source public photos, Esri World Imagery (zoom 18), official website/PDF specs, hand sketches, and **25 user-annotated satellite regions**.

## Key Highlights
- **51 blueprint structures** + **11 road segments** + **17-waypoint collision-free walkthrough**
- **Realistic architecture matching real CIT photos:**
  - Main Block M (`G+2`, burnt-orange terracotta accents, crenellated portico, turquoise reflection pond, arched bridge, bronze bust, tricolor flagpole, flanking gardens)
  - Academic C-Wings (`G+3`, inner tennis voids, rooftop stair towers, **true 3D tilted rooftop solar panel racks**)
  - Old Mess (`MESS-OLD`) with **curved silver barrel-vault roof** between peach-and-yellow Podhigai Boys & Girls hostels
  - Blocks A–D hollow courtyard enclosing the **Pickleball court** on herringbone brick pavers
  - Operational New Mess Hall (`MESS-NEW`), Tea Time Cafeteria, **Bus Yard** (dark asphalt + yellow lanes + detailed CIT buses), **Bus Mechanic Shed**, **Bus Entrance**, and **Car Parking**
  - West Zone: 9F Bhavani & Amaravathi hostels, West Canteen, Secondary West Gate, KUKA Robotics, Mahakavi Bharathiyar Library, CITAR, Laundry & Guest House
  - East Zone: Striped **Cricket Ground** (creases, stumps, sightscreens, 4 floodlight masts), concrete **Basketball court** (acrylic backboards, orange rims), outdoor **grass Volleyball courts**, woven-thatch huts, **OAT amphitheatre** w/ steel truss arch, **Flame Fitness Studio** (exposed ceiling trusses + mullioned glass partition into **Arusuvai Food Court**), **Shri Parthasarathy Auditorium**, G5/G6/G7 hostels & corrugated blue lab sheds
- **Verified QA:** `17 / 17` automated `unittest` checks passing (blueprint SAT clearances, Blender 3D BVH geometry checks, GLB header & `< 25 MB` cap, non-blank stills, valid H.264 MP4).

## Visual Showcase

| Fountain Roundabout | Main Block M & Mini Park Sequence |
| :---: | :---: |
| ![Fountain](outputs/renders/stills/03_fountain_and_walkway.png) | ![Mini Park Sequence](outputs/renders/stills/21_statue_road_minipark_sequence.png) |

| Cricket Ground & Floodlights | Flame Fitness Studio Interior |
| :---: | :---: |
| ![Cricket Ground](outputs/renders/stills/09_ground_fence_shelters_labs.png) | ![Flame Gym](outputs/renders/stills/17_int_flame_gym_glass_partition.png) |

## Included Outputs
- **Blender Master:** [`outputs/models/cit_campus_v6_master.blend`](outputs/models/cit_campus_v6_master.blend) (`29.9 MB`)
- **Web GLB:** [`outputs/models/cit_campus_v6_web.glb`](outputs/models/cit_campus_v6_web.glb) (`24.3 MB`)
- **Interactive 3D Viewer:** [`outputs/viewer/cit_campus_v6_viewer.html`](outputs/viewer/cit_campus_v6_viewer.html)
- **Visual QA Review Sheet:** [`outputs/viewer/v6_side_by_side_review.html`](outputs/viewer/v6_side_by_side_review.html)
- **24 Rendered Stills:** [`outputs/renders/stills/`](outputs/renders/stills/)
- **Videos:**
  - [`cit_campus_v6_30s_clean.mp4`](outputs/videos/cit_campus_v6_30s_clean.mp4) — 30-second silent clean drone reel (zero text/audio)
  - [`cit_campus_v6_cinematic_tour.mp4`](outputs/videos/cit_campus_v6_cinematic_tour.mp4) — 2-minute 12-shot HD tour with soft ambient music
  - [`cit_campus_v6_walkthrough.mp4`](outputs/videos/cit_campus_v6_walkthrough.mp4) — ground-level 17-waypoint walkthrough

## Note on Running the Example Scripts Locally
The example Python scripts (`pipeline/*.py`) preserve the exact absolute Windows paths from the original build machine so they document the authentic production pipeline. To re-run them on your own machine:
1. Update `ROOT` / `V6_ROOT` / `ESRI_JPG` constants in `pipeline/core_blueprint_v6.py`, `materials_v6.py`, `organic_satellite_pass_v6.py`, and `run_v6_full_production.py` to match your local clone path.
2. Optionally place a sunny equirectangular HDRI named `sky_sunny.exr` inside `textures/` (if omitted, `materials_v6.py` automatically falls back to Blender's built-in `MULTIPLE_SCATTERING` physical sky!).
3. Run:
   ```bash
   blender --background --python pipeline/run_v6_full_production.py --python-exit-code 1
   ```
   (Set `V6_SKIP_VIDEO=1` to skip the walkthrough video for faster rebuilds.)
