# MAKE-IT-TO-3D — Product Vision

## Product promise

A person enters the name or location of a real building/place, adds any photos,
sketches, PDFs, videos, or measurements they have, and receives the most complete
editable 3D starting model that the available evidence can support.

The product must be honest about uncertainty: it should distinguish mapped or
measured facts from AI inferences and generic placeholders, show where each fact came
from, and make it easy for the user to correct the model.

## Intended user journey

1. **Describe:** enter a building, campus, landmark, or address; select the correct
   map result and area of interest.
2. **Contribute:** upload any useful reference material and optionally mark a
   footprint, entrance, boundary, or important feature on a map.
3. **Research:** collect permitted public map data, official/public reference pages,
   and reusable public images with attribution/license metadata.
4. **Understand:** an AI evidence layer groups images by structure and estimates
   architecture, floors, roof forms, facade features, and materials.
5. **Construct:** turn verified footprints and inferred features into modular
   Blender geometry.
6. **Review:** compare the 3D model with source images and a confidence/evidence
   report; correct the geometry through a guided loop.
7. **Export:** provide editable .blend, .glb, and optionally web/Unity/Unreal
   formats.

## Core engineering principles

- Evidence first: provenance and licensing travel with every source item.
- Confidence-aware modelling: never present an estimate as a verified dimension.
- User data has priority when it is specific and internally consistent; conflicts
  should be surfaced, not silently overwritten.
- Generic geometry is a baseline, not a claim of architectural accuracy.
- Keep each location project independent and reproducible.
- Preserve the CIT Chennai scene as a rich reference example, not as a hard-coded
  template for every site.
- Keep the pipeline modular: geocoding, evidence collection, map extraction,
  image understanding, blueprint generation, Blender construction, QA, and export.

## Target deliverables

An editable Blender master scene, web-optimized GLB, preview renders, a source and
confidence report, and a clear list of model areas requiring human verification.

## Explicit non-goals for the first release

The first release is not survey-grade BIM, a legal property survey, an engineering
approval tool, or guaranteed photogrammetry. Structural safety, exact dimensions,
concealed spaces, and restricted/private areas must never be invented from sparse
public references.
