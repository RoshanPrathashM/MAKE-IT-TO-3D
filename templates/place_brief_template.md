# Place 3D Brief Template

Copy this template, fill in your own details, attach a satellite screenshot (with optional numbered notes/sketches), and hand it to your AI model alongside [`docs/AI_AGENT_WORKFLOW.md`](../docs/AI_AGENT_WORKFLOW.md).

## 1. Identity & Location
- **Place Name:** `<e.g., My College Campus / City Square / Research Park>`
- **City / State / Country:** `<e.g., Chennai, Tamil Nadu, India>`
- **Anchor Landmark (Origin `0, 0, 0`):** `<e.g., Main Entrance Gate>`
- **Anchor GPS Coordinates:** `<lat, lon>`
- **Official Website / Map Links:** `<URLs>`

## 2. Key Buildings & Zones
List every major structure and approximate height/floors:
| ID | Name | Floors / Approx Height | Roof Type (flat / pitched / barrel-vault / solar) | Exterior Colors & Notes |
| :--- | :--- | :---: | :--- | :--- |
| `GATE-01` | Main Entrance Gate | 1F (~6 m) | Flat ACP Arch | Charcoal wing walls, iron picket gate |
| `MAIN-01` | Main Building | 3F (~11.5 m) | Flat + 3D solar racks | White + terracotta accent, entrance portico |
| `PARK-01` | Central Park / Plaza | Open | Trees + shelter | Brick pavers, benches, fountain |

## 3. Roads, Entrances & Paths
- Main highway/front road: `<name, width, side>`
- Secondary/service gates: `<locations>`
- Bus/car parking areas: `<locations>`
- Pedestrian walkways / walkthrough path you want featured: `<start -> landmarks -> end>`

## 4. Reference Inputs Provided
- [ ] Satellite map image (ideally zoom 18+)
- [ ] Hand-drawn sketch or numbered region comments on the satellite image
- [ ] Public photo folder / official site gallery / YouTube tour links
- [ ] Specific features to highlight (e.g., solar panels, sports courts, pond, statue, interior rooms)

## 5. Desired Output Formats
- [x] Editable Blender `.blend`
- [x] Web-optimized `.glb` (`< 25 MB`)
- [x] Interactive Three.js `.html` viewer
- [x] Rendered PNG stills
- [x] 30s silent clean drone MP4 (no text/music)
- [ ] 2-minute cinematic MP4 with soft ambient music & subtle location titles
- [ ] Optional: `.usdz` / `.fbx` / `.stl` for AR or 3D printing
