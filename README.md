# MAKE-IT-TO-3D

**Turn a real-world place into an editable 3D starting model.**

MAKE-IT-TO-3D is a general-purpose, AI-assisted place-to-3D project. A user enters
a building, campus, landmark, or location, adds any photographs, sketches, plans,
PDFs, or measurements they have, and the system gathers permitted public evidence
to create the strongest editable 3D model the available data supports.

The core product is **not tied to Chennai Institute of Technology or any single
building**. CIT Chennai is one worked example under `examples/`, used to demonstrate
how the same modelling principles can be applied to a real campus.

## What the product is designed to do

1. **Locate the place** — resolve a name or address and define the area/building of interest.
2. **Collect evidence** — gather mapped footprints, roads, official/public references,
   and reusable public images with source and license information.
3. **Use the user's data** — combine uploads such as photos, sketches, plans, videos,
   measurements, and corrections with public sources.
4. **Understand the architecture** — an AI evidence layer will identify building
   forms, floors, roof types, facade patterns, entrances, materials, and uncertainty.
5. **Create geometry** — convert the evidence-backed blueprint into modular Blender geometry.
6. **Review and refine** — compare the result with its references and let users correct it.
7. **Export** — deliver editable Blender files, web-ready GLB, previews, and reports.

## Current implementation

The first generic prototype is a map-based blockout pipeline:

| Capability | Status |
|---|---|
| Place-name geocoding | Implemented |
| OpenStreetMap building footprints and roads | Implemented |
| Local metre-based coordinate blueprint | Implemented |
| Public Wikimedia Commons image candidates with license metadata | Implemented |
| User-provided reference file intake | Implemented |
| Generic Blender footprint, road and facade-placeholder generation | Implemented in code; local Blender run required |
| Editable `.blend` and `.glb` export | Implemented in code; local Blender run required |
| AI understanding of images, plans and sketches | Next development stage |
| Evidence-linked architectural reconstruction | Planned |
| Guided web UI and interactive preview | Planned |

The prototype is deliberately honest about uncertainty: OSM building heights are
used when available; otherwise, floor counts or generic estimates are labelled as
estimates. The first blockout does not claim exact facade, roof, interior, or
construction dimensions.

## Quick start

Requirements:
- Python 3.10+
- Blender 4.2+ for 3D generation/export

Clone the repository and install the package in editable mode:

~~~bash
git clone https://github.com/RoshanPrathashM/MAKE-IT-TO-3D.git
cd MAKE-IT-TO-3D
py -m pip install -e .
~~~

Research a place:

~~~bash
make-it-to-3d "My Building, Kundrathur, Chennai, India" --radius 350
~~~

Add your own references:

~~~bash
make-it-to-3d "My Building, Chennai, India" --radius 150 \
  --reference "C:\\MyPhotos\\front.jpg" \
  --reference "C:\\MyPhotos\\side.jpg"
~~~

Generate the Blender project and GLB in the same run (Blender must be available
on `PATH`, or provide `--blender`):

~~~bash
make-it-to-3d "My Building, Chennai, India" --radius 150 --build
~~~

You can also run without installing the package:

~~~bash
py -m make_it_to_3d "My Building, Chennai, India" --radius 150 --build
~~~

See [the MVP usage guide](docs/AUTO_PLACE_TO_3D_MVP.md) for the detailed commands,
data sources, attribution, usage limits and current limitations.

## Repository structure

~~~text
MAKE-IT-TO-3D/
├── src/make_it_to_3d/         # Generic product/core implementation
│   ├── research.py            # Public evidence collection and blueprint creation
│   ├── cli.py                 # User command and pipeline orchestration
│   ├── blender_builder.py     # Generic Blender blockout and export engine
│   └── __main__.py            # python -m make_it_to_3d support
├── scripts/                   # Thin command-line compatibility launchers
├── docs/                      # Product vision, architecture and usage guides
├── templates/                 # Reusable place brief and input templates
├── tests/                     # Tests for the generic core
├── .github/workflows/         # Automated core test workflow
├── examples/
│   ├── README.md              # How examples relate to the core product
│   └── cit-chennai/           # One worked example, not the main application
└── pyproject.toml              # Installable Python package and CLI entry point
~~~

The CIT example retains its own blueprint, detailed Blender zones, textures,
renders, viewer and test suite. It is a reference implementation and quality
benchmark for the generic core — not a required dependency of the product.

## Product principles

- **Evidence before invention:** distinguish mapped facts, user measurements,
  AI interpretations and default placeholders.
- **Traceability:** keep the source and confidence for important generated features.
- **User corrections take priority:** surface source conflicts rather than silently
  replacing one source with another.
- **Reusable core:** a new place should not require editing a CIT-specific script.
- **Editable output:** generate geometry users can continue working on in Blender.
- **Respect source rights:** follow API terms, map-data licenses, image licenses,
  attribution rules, privacy and access controls.

## Roadmap

- **MVP:** geospatial data ingestion and generic blockout (current).
- **Evidence engine:** AI vision for uploaded/public images, plans and sketches;
  feature extraction with confidence and source references.
- **Architecture modeller:** smarter footprint cleanup, roof/facade inference,
  building-specific detail and multi-view consistency.
- **Human review loop:** interactive reference board, map/blueprint editor and
  side-by-side model review.
- **Product UI:** guided project creation, progress, preview, corrections and exports.

## Examples

- [Chennai Institute of Technology — campus reconstruction](examples/cit-chennai/README.md):
  a worked real-world campus example demonstrating a detailed multi-source workflow.
- [Examples index](examples/README.md): how example projects should be structured.

## License

The repository is released under the MIT License. Individual datasets, images,
map-derived information and third-party assets remain subject to their own
licenses and attribution requirements.
