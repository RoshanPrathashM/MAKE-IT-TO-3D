# Automatic Place-to-3D: MVP

This is the first reusable, location-driven path in MAKE-IT-TO-3D. It is separate
from the hand-authored CIT Chennai showcase pipeline, so it can be used for a new
building, landmark, campus, or small neighbourhood without editing the CIT files.

## What works in this MVP

1. The user supplies a place name (include city/state/country to avoid ambiguous matches).
2. Nominatim searches for the location and selects a geocoding result.
3. Overpass retrieves OpenStreetMap building footprints and road centerlines in a
   configurable radius.
4. The tool converts geographic coordinates to a local metre-based coordinate
   system and creates \`blueprint.json\`.
5. A research manifest records source URLs, image search candidates, licenses,
   height/width inference, and user-provided reference files.
6. Blender extrudes building footprints, adds approximate facade glazing and road
   ribbons, then exports an editable \`.blend\` and portable \`.glb\`.

## Quick start

Python 3.10+ is required. The research stage uses only the Python standard library.
Blender 4.2+ is required for 3D export.

\`\`\`bash
# Research a location and collect map geometry
python scripts/auto_place_to_3d.py "Chennai Institute of Technology, Kundrathur, Chennai, India" --radius 350

# Add local references supplied by the user
python scripts/auto_place_to_3d.py "Parthasarathy Auditorium, Chennai Institute of Technology, Chennai, India" \\
  --radius 120 --reference ./my_photos/front_view.jpg --reference ./my_sketch.png

# Research and build the .blend/.glb in one command (when Blender is on PATH)
python scripts/auto_place_to_3d.py "Chennai Institute of Technology, Kundrathur, Chennai, India" \\
  --radius 350 --build

# Or specify Blender explicitly on Windows
python scripts/auto_place_to_3d.py "My Building, Chennai, India" --build \\
  --blender "C:\\\\Program Files\\\\Blender Foundation\\\\Blender 4.5\\\\blender.exe"
\`\`\`

Optional contact information can be supplied as \`MAKEIT3D_CONTACT\` so public
geocoding services receive a descriptive User-Agent. \`BLENDER_EXECUTABLE\` can be
set instead of passing \`--blender\`.

## Project outputs

- \`blueprint.json\`: normalized local-metre building and road geometry.
- \`research_manifest.json\`: source provenance, public image candidates, image
  license metadata, and user-provided reference files.
- \`references/\`: copies of user-supplied reference files.
- \`*_blockout.blend\`: editable Blender scene.
- \`*_blockout.glb\`: portable glTF binary export.
- \`build_report.json\`: object counts and an explicit accuracy warning.

## Data and attribution

- Geocoding and map geometry come from OpenStreetMap services (Nominatim and
  Overpass). Include the required **© OpenStreetMap contributors** attribution and
  review the Open Database License (ODbL) obligations before redistributing derived
  datasets or outputs.
- Wikimedia Commons is queried for candidate reference images. The tool records
  available author/license metadata but does not automatically download or embed
  images. Verify that each match depicts the intended property and follow its
  individual license and attribution requirements.
- Do not scrape websites or bypass access controls. Respect service usage policies,
  copyright, privacy, robots rules, and rate limits. This prototype makes a small
  number of on-demand requests; it is not designed for bulk harvesting.

## Accuracy and current limits

This is intentionally a **starting model**, not a photogrammetry reconstruction or
survey-grade BIM model. A footprint can be missing, simplified, outdated, or
misaligned. Heights are used when tagged in OSM; otherwise the tool estimates height
from floor counts or a conservative default. Windows are procedural placeholders.
The current version does not infer exact facade design, roof geometry, materials,
interiors, hidden structures, or changes absent from public map data. Wikimedia
search matches are suggestions and may be unrelated.

User reference files are copied into the project and indexed, but no AI vision model
is called yet. The next development stages are:

1. **Evidence understanding:** AI vision reads user photos, sketches, PDFs, and
   permitted public references; every inferred fact is linked to its source and
   confidence.
2. **Geometry refinement:** infer roof type, facade rhythm, floor count, entrances,
   window placement, and distinctive architectural features.
3. **Review-and-correct loop:** show references beside the generated model; let the
   user correct footprints, dimensions, floors, materials, and missing structures.
4. **Specialized building mode:** select one target building and prioritize its
   multi-angle reconstruction instead of modelling the surrounding area equally.
5. **Interactive front end:** replace CLI-only setup with a guided project wizard,
   reference uploads, evidence review, and a live 3D preview.

The CIT Chennai project remains the detailed, hand-verified showcase and reusable
quality benchmark for later refinements.
