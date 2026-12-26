# Core architecture

MAKE-IT-TO-3D is the application. Its generic, reusable implementation lives under
`src/make_it_to_3d/`. Example locations live under `examples/` and must never be
required imports for the product to run.

## Core modules

- `research.py`: public-source geocoding, OSM footprint/road ingestion, coordinate
  conversion, public image candidate discovery, user-reference intake, caching,
  provenance manifest and blueprint creation.
- `cli.py`: command-line arguments, output project location and Blender process launch.
- `blender_builder.py`: generic Blender scene construction and .blend/.glb exports.
- `__main__.py`: supports `python -m make_it_to_3d`.

## Data flow

`place query + user reference files`
→ `research.py`
→ `blueprint.json + research_manifest.json`
→ `blender_builder.py`
→ `.blend + .glb + build_report.json`

The research manifest records data sources and known licensing information. The
blueprint keeps map coordinates in local metres and labels inferred heights.
Unknown facades and interiors remain placeholders until an AI evidence module and
human review workflow are implemented.

## Example projects

`examples/cit-chennai/` is a detailed, location-specific worked example. It keeps
its own coordinates, blueprint, assets, scripts and outputs. The generic core must
not import CIT code, use CIT dimensions as defaults, or assume campus-only scenes.

Future examples should use the same core with different input evidence and should
remain isolated in their own `examples/<place-slug>/` directories.
