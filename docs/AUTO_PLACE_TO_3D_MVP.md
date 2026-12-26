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
   system and creates a machine-readable building/road blueprint.
5. A research manifest records source URLs, image search candidates, licenses,
   height/width inference, and user-provided reference files.
6. Blender extrudes building footprints, adds approximate facade glazing and flat
   road ribbons, then exports an editable Blender project and portable GLB.

## Quick start

Python 3.10+ is required. The research stage uses only the Python standard library.
Blender 4.2+ is required for 3D export.

~~~bash
# Research a location and collect map geometry
python scripts/auto_place_to_3d.py "Chennai Institute of Technology, Kundrathur, Chennai, India" --radius 350

# Add local references supplied by the user
python scripts/auto_place_to_3d.py "Parthasarathy Auditorium, Chennai Institute of Technology, Chennai, India" --radius 120 --reference ./my_photos/front_view.jpg --reference ./my_sketch.png

# Research and build the Blender and GLB files in one command (when Blender is on PATH)
python scripts/auto_place_to_3d.py "Chennai Institute of Technology, Kundrathur, Chennai, India" --radius 350 --build

# Or specify the path to your blender executable
python scripts/auto_place_to_3d.py "My Building, Chennai, India" --build --blender PATH_TO_BLENDER_EXECUTABLE
~~~

Optional contact information can be supplied as the MAKEIT3D_CONTACT environment
variable so public geocoding services receive a descriptive User-Agent.
BLENDER_EXECUTABLE can be set instead of passing the --blender argument.

## Project outputs

- blueprint.json: normalized local-metre building and road geometry.
- research_manifest.json: source provenance, public image candidates, image
  license metadata, and user-provided reference files.
- references/: copies of user-supplied reference files.
- *_blockout.blend: editable Blender scene.
- *_blockout.glb: portable glTF binary export.
- build_report.json: object counts and an explicit accuracy warning.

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


### Public-service limits

The public Nominatim endpoint has a maximum of one request per second per
application, requires an identifiable User-Agent, and asks applications to cache
results and display attribution. This CLI caches geocoding responses locally and
throttles live requests. Read the [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/)
before using it.

Public Overpass instances are shared infrastructure, not an unlimited backend for a
multi-user commercial product. This prototype caches its small, one-off area query
and stops rather than immediately retrying after HTTP 429. For a deployed service,
use a suitable managed data provider or your own OSM extract/Overpass deployment,
and keep the data-provider adapter replaceable.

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
