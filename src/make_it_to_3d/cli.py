#!/usr/bin/env python3
"""Create a first-pass 3D project from a place name and public map data.

This MVP uses Nominatim and Overpass (OpenStreetMap) for geocoding, building
footprints, and roads. It also discovers (but does not automatically download)
relevant Wikimedia Commons image references with their license metadata.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, re, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

APP_VERSION = "0.1.0"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_ENDPOINTS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
DEFAULT_RADIUS_M = 300.0

CACHE_DIR = Path.home() / ".cache" / "make-it-to-3d" / "api"

def cached_json(cache_key: str, loader, ttl_seconds: int) -> Any:
    """Cache small public API responses locally to avoid repeat requests."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(cache_key.encode("utf-8")).hexdigest()
    cache_file = CACHE_DIR / f"{digest}.json"
    if cache_file.is_file():
        age = time.time() - cache_file.stat().st_mtime
        if age < ttl_seconds:
            try:
                return json.loads(cache_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                pass
    result = loader()
    cache_file.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return result

def _respect_nominatim_rate_limit() -> None:
    """Keep this single-machine CLI at or below one live request per second."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = CACHE_DIR / "nominatim_last_request.txt"
    try:
        last = float(stamp.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        last = 0.0
    remaining = 1.0 - (time.time() - last)
    if remaining > 0:
        time.sleep(remaining)
    stamp.write_text(str(time.time()), encoding="utf-8")

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def user_agent() -> str:
    contact = os.environ.get("MAKEIT3D_CONTACT", "").strip()
    suffix = f"; contact: {contact}" if contact else ""
    return f"MAKE-IT-TO-3D/{APP_VERSION} (+https://github.com/RoshanPrathashM/MAKE-IT-TO-3D{suffix})"

def request_json(url: str, *, params: dict[str, Any] | None = None,
                 data: bytes | None = None, timeout: int = 60) -> dict[str, Any]:
    if params:
        url = f"{url}?{urlencode(params)}"
    headers = {"User-Agent": user_agent(), "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
    req = Request(url, data=data, headers=headers)
    with urlopen(req, timeout=timeout) as response:
        parsed = json.loads(response.read().decode("utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected a JSON object from {url}")
    return parsed

def request_json_array(url: str, *, params: dict[str, Any], timeout: int = 30) -> list[Any]:
    full_url = f"{url}?{urlencode(params)}"
    req = Request(full_url, headers={"User-Agent": user_agent(), "Accept": "application/json"})
    with urlopen(req, timeout=timeout) as response:
        parsed = json.loads(response.read().decode("utf-8"))
    if not isinstance(parsed, list):
        raise ValueError(f"Expected a JSON array from {url}")
    return parsed

def search_place(place_name: str, limit: int = 5) -> list[dict[str, Any]]:
    params = {
        "q": place_name, "format": "jsonv2", "addressdetails": 1,
        "limit": max(1, min(limit, 5)),
    }
    def load():
        _respect_nominatim_rate_limit()
        return request_json_array(NOMINATIM_URL, params=params)
    return cached_json("nominatim:" + urlencode(params), load, 30 * 24 * 60 * 60)

def bounding_box(lat: float, lon: float, radius_m: float) -> tuple[float, float, float, float]:
    """Return south, west, north, east for an approximate metric-radius box."""
    radius_m = max(25.0, min(float(radius_m), 2500.0))
    lat_delta = radius_m / 110_540.0
    lon_scale = max(0.01, math.cos(math.radians(lat)))
    lon_delta = radius_m / (111_320.0 * lon_scale)
    return lat - lat_delta, lon - lon_delta, lat + lat_delta, lon + lon_delta

def local_xy(lat: float, lon: float, origin_lat: float, origin_lon: float) -> tuple[float, float]:
    """Convert nearby WGS84 coordinates to a local east/north metric plane."""
    x = (lon - origin_lon) * 111_320.0 * math.cos(math.radians(origin_lat))
    y = (lat - origin_lat) * 110_540.0
    return x, y

def parse_distance_m(value: Any) -> float | None:
    if value is None:
        return None
    match = re.search(r"[-+]?[0-9]*\.?[0-9]+", str(value).replace(",", ""))
    if not match:
        return None
    amount = float(match.group(0))
    text = str(value).lower()
    if "ft" in text or "feet" in text or "foot" in text or "'" in text:
        amount *= 0.3048
    return amount if 1.0 <= amount <= 500.0 else None

def infer_building_height(tags: dict[str, Any]) -> tuple[float, int, str]:
    """Infer a conservative blockout height and preserve whether it was measured."""
    explicit_height = parse_distance_m(tags.get("height"))
    raw_levels = tags.get("building:levels") or tags.get("levels")
    levels: int | None = None
    if raw_levels is not None:
        try:
            candidate = int(float(str(raw_levels).replace(",", ".")))
            if 1 <= candidate <= 100:
                levels = candidate
        except (TypeError, ValueError):
            pass
    if explicit_height is not None:
        floors = levels or max(1, min(100, round(explicit_height / 3.0)))
        return explicit_height, floors, "osm_height"
    if levels is not None:
        return levels * 3.2, levels, "osm_levels_estimated_height"
    building_type = str(tags.get("building", "")).lower()
    if building_type in {"garage", "shed", "roof", "carport", "hut"}:
        return 3.2, 1, "building_type_default"
    return 6.4, 2, "generic_default_estimate"

def infer_road_width(tags: dict[str, Any]) -> tuple[float, str]:
    explicit = parse_distance_m(tags.get("width"))
    if explicit is not None:
        return max(2.0, min(explicit, 40.0)), "osm_width"
    highway = str(tags.get("highway", "unclassified")).lower()
    defaults = {
        "motorway": 14.0, "trunk": 12.0, "primary": 10.0, "secondary": 8.0,
        "tertiary": 7.0, "residential": 5.5, "unclassified": 5.0,
        "service": 4.0, "living_street": 4.0, "pedestrian": 3.0,
        "footway": 1.8, "path": 1.5, "cycleway": 2.0, "track": 3.0,
    }
    return defaults.get(highway, 4.0), "highway_class_estimate"

def fetch_overpass(south: float, west: float, north: float, east: float) -> dict[str, Any]:
    bbox = f"{south:.7f},{west:.7f},{north:.7f},{east:.7f}"
    query = f'[out:json][timeout:60];(way["building"]({bbox});relation["building"]({bbox});way["highway"]({bbox}););out tags geom;'
    def load():
        body = urlencode({"data": query}).encode("utf-8")
        errors: list[str] = []
        for endpoint in OVERPASS_ENDPOINTS:
            try:
                return request_json(endpoint, data=body, timeout=90)
            except HTTPError as exc:
                if exc.code == 429:
                    raise RuntimeError("Overpass rate limit reached (HTTP 429). Do not retry immediately; try again later or configure a managed/self-hosted data provider.") from exc
                errors.append(f"{endpoint}: {exc}")
            except (URLError, TimeoutError, ValueError) as exc:
                errors.append(f"{endpoint}: {exc}")
        raise RuntimeError("All Overpass endpoints failed:\n" + "\n".join(errors))
    return cached_json("overpass:" + query, load, 7 * 24 * 60 * 60)

def discover_commons_images(place_name: str, limit: int = 12) -> list[dict[str, Any]]:
    """Find image references and license metadata; do not download or rehost images."""
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f'filetype:bitmap "{place_name}"', "gsrnamespace": 6,
        "gsrlimit": max(1, min(limit, 20)), "prop": "imageinfo",
        "iiprop": "url|extmetadata", "iiurlwidth": 640,
    }
    def load():
        try:
            payload = request_json(COMMONS_API, params=params, timeout=30)
        except Exception as exc:
            return [{"discovery_error": str(exc), "query": place_name}]
        pages = payload.get("query", {}).get("pages", {})
        results: list[dict[str, Any]] = []
        for page in pages.values():
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata") or {}
            def meta_value(key: str) -> str | None:
                value = meta.get(key, {}).get("value")
                return re.sub(r"<[^>]+>", "", str(value)).strip() if value else None
            results.append({
                "title": page.get("title"), "file_page": page.get("canonicalurl"),
                "image_url": info.get("url"), "thumbnail_url": info.get("thumburl"),
                "license": meta_value("LicenseShortName"), "license_url": meta_value("LicenseUrl"),
                "artist": meta_value("Artist"), "credit": meta_value("Credit"),
                "attribution_required": True, "source": "Wikimedia Commons",
            })
        return results
    return cached_json("commons:" + urlencode(params), load, 7 * 24 * 60 * 60)

def _feature_points(element: dict[str, Any], origin_lat: float, origin_lon: float) -> list[list[float]]:
    points: list[list[float]] = []
    for item in element.get("geometry", []):
        if "lat" not in item or "lon" not in item:
            continue
        x, y = local_xy(float(item["lat"]), float(item["lon"]), origin_lat, origin_lon)
        points.append([round(x, 3), round(y, 3)])
    if len(points) > 1 and points[0] == points[-1]:
        points.pop()
    return points

def _join_outer_rings(members: list[dict[str, Any]]) -> list[list[dict[str, float]]]:
    """Join ordered OSM outer-member way segments into closed polygon rings."""
    remaining: list[list[dict[str, float]]] = []
    for member in members:
        geometry = member.get("geometry") or []
        if len(geometry) >= 2:
            remaining.append([{"lat": float(p["lat"]), "lon": float(p["lon"])}
                              for p in geometry if "lat" in p and "lon" in p])
    rings: list[list[dict[str, float]]] = []
    tolerance = 1e-7

    def same(a: dict[str, float], b: dict[str, float]) -> bool:
        return math.hypot(a["lat"] - b["lat"], a["lon"] - b["lon"]) <= tolerance

    while remaining:
        ring = remaining.pop(0)
        while len(ring) >= 3 and not same(ring[0], ring[-1]):
            endpoint = ring[-1]
            match_index = None
            reverse_match = False
            for index, segment in enumerate(remaining):
                if same(endpoint, segment[0]):
                    match_index = index
                    break
                if same(endpoint, segment[-1]):
                    match_index = index
                    reverse_match = True
                    break
            if match_index is None:
                break
            segment = remaining.pop(match_index)
            if reverse_match:
                segment.reverse()
            ring.extend(segment[1:])
        if len(ring) >= 4 and same(ring[0], ring[-1]):
            rings.append(ring)
    return rings


def normalize_osm(data: dict[str, Any], origin_lat: float,
                  origin_lon: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    buildings: list[dict[str, Any]] = []
    roads: list[dict[str, Any]] = []

    def add_building(element: dict[str, Any], tags: dict[str, Any],
                     geometry: list[dict[str, Any]], part_index: int = 0) -> None:
        points: list[list[float]] = []
        for item in geometry:
            if "lat" not in item or "lon" not in item:
                continue
            x, y = local_xy(float(item["lat"]), float(item["lon"]), origin_lat, origin_lon)
            points.append([round(x, 3), round(y, 3)])
        if len(points) > 1 and points[0] == points[-1]:
            points.pop()
        if len(points) < 3:
            return
        height, floors, height_source = infer_building_height(tags)
        osm_id = element.get("id")
        if part_index:
            osm_id = f"{osm_id}-outer-{part_index}"
        buildings.append({
            "osm_id": osm_id, "name": tags.get("name") or tags.get("official_name"),
            "building_type": tags.get("building", "yes"), "levels": floors,
            "height_m": round(height, 2), "height_source": height_source,
            "height_confidence": ("high" if height_source == "osm_height" else
                                  "medium" if height_source == "osm_levels_estimated_height" else "low"),
            "footprint_xy_m": points, "tags": tags,
        })

    for element in data.get("elements", []):
        tags = element.get("tags") or {}
        element_type = element.get("type")
        if "building" in tags and element_type == "way":
            add_building(element, tags, element.get("geometry", []))
        elif "building" in tags and element_type == "relation":
            outer_members = [member for member in element.get("members", [])
                             if member.get("role") == "outer"]
            for outer_index, ring in enumerate(_join_outer_rings(outer_members), start=1):
                add_building(element, tags, ring, outer_index)
        elif "highway" in tags and element_type == "way":
            points = _feature_points(element, origin_lat, origin_lon)
            if len(points) < 2:
                continue
            width, width_source = infer_road_width(tags)
            roads.append({
                "osm_id": element.get("id"), "name": tags.get("name"),
                "highway": tags.get("highway"), "width_m": width,
                "width_source": width_source, "path_xy_m": points,
            })
    return buildings, roads

def safe_project_name(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()).strip("_").lower()
    return slug[:60] or "place_3d_project"

def copy_references(paths: list[str], project_dir: Path) -> list[dict[str, str]]:
    references_dir = project_dir / "references"
    copied: list[dict[str, str]] = []
    for raw in paths:
        source = Path(raw).expanduser().resolve()
        if not source.is_file():
            raise FileNotFoundError(f"Reference file not found: {source}")
        references_dir.mkdir(parents=True, exist_ok=True)
        destination = references_dir / source.name
        if destination.exists():
            stem, suffix = source.stem, source.suffix
            index = 2
            while destination.exists():
                destination = references_dir / f"{stem}_{index}{suffix}"
                index += 1
        shutil.copy2(source, destination)
        copied.append({"original_path": str(source),
                       "project_path": str(destination.relative_to(project_dir))})
    return copied

def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

def run_project(place_name: str, output_dir: Path, radius_m: float,
                reference_paths: list[str], candidate_index: int = 0) -> dict[str, Any]:
    print(f"[1/5] Locating: {place_name}")
    candidates = search_place(place_name)
    if not candidates:
        raise RuntimeError(f"No place match found for: {place_name}")
    if len(candidates) > 1:
        print("      Possible place matches:")
        for index, item in enumerate(candidates):
            print(f"        [{index}] {item.get('display_name', item.get('name', 'Unknown'))}")
    if candidate_index < 0 or candidate_index >= len(candidates):
        raise ValueError(f"--candidate must be between 0 and {len(candidates)-1}")
    selected = candidates[candidate_index]
    lat, lon = float(selected["lat"]), float(selected["lon"])
    display_name = selected.get("display_name", place_name)
    south, west, north, east = bounding_box(lat, lon, radius_m)
    print(f"      Selected: {display_name}")
    print(f"      Center: {lat:.6f}, {lon:.6f} | radius: {radius_m:.0f} m")

    print("[2/5] Collecting OpenStreetMap building footprints and roads")
    osm = fetch_overpass(south, west, north, east)
    buildings, roads = normalize_osm(osm, lat, lon)
    if not buildings:
        print("      WARNING: No building footprints were returned in this area.")
    print(f"      Found {len(buildings)} buildings and {len(roads)} road segments")

    print("[3/5] Discovering public architectural image references")
    commons_results = discover_commons_images(display_name)
    if isinstance(commons_results, dict):
        commons_results = [commons_results]
    commons = [item for item in commons_results if item.get("image_url")]
    commons_errors = [item for item in commons_results if item.get("discovery_error")]
    print(f"      Found {len(commons)} Wikimedia Commons image references")

    output_dir.mkdir(parents=True, exist_ok=True)
    user_refs = copy_references(reference_paths, output_dir)
    blueprint = {
        "schema_version": "1.0", "project_name": safe_project_name(place_name),
        "place": {"query": place_name, "display_name": display_name,
                  "latitude": lat, "longitude": lon,
                  "bounding_box_s_w_n_e": [south, west, north, east], "radius_m": radius_m},
        "coordinate_system": "local east/north metres; origin is the selected geocoded point",
        "osm_attribution": "© OpenStreetMap contributors (ODbL)",
        "buildings": buildings, "roads": roads,
        "generation_notes": [
            "OSM footprints and road centerlines are mapped data, not a complete architectural survey.",
            "Heights tagged in OSM are used directly; missing heights are estimated from levels or generic defaults.",
            "Facade details, roof forms, interiors, and hidden structures are not inferred in this MVP.",
        ],
    }
    evidence = {
        "created_at_utc": utc_now(), "place_candidates": candidates,
        "selected_candidate_index": candidate_index, "selected_place": selected,
        "sources": [
            {"name": "Nominatim", "url": NOMINATIM_URL, "purpose": "Geocoding",
             "usage_policy": "https://operations.osmfoundation.org/policies/nominatim/",
             "license": "OpenStreetMap data; ODbL"},
            {"name": "Overpass API", "endpoints": list(OVERPASS_ENDPOINTS),
             "usage_guidance": "https://wiki.openstreetmap.org/wiki/Overpass_API",
             "purpose": "Building footprints and road geometry",
             "license": "© OpenStreetMap contributors; ODbL"},
            {"name": "Wikimedia Commons", "url": COMMONS_API,
             "purpose": "Discover public reference image candidates; see per-image license metadata"},
        ],
        "wikimedia_commons_images": commons, "wikimedia_discovery_errors": commons_errors,
        "user_provided_references": user_refs,
        "counts": {"buildings": len(buildings), "roads": len(roads),
                   "commons_images": len(commons), "user_files": len(user_refs)},
        "limitations": [
            "Commons matches are search candidates and may depict a different building with a similar name; verify before use.",
            "Image files are not automatically downloaded or embedded. Respect each item's license and attribution terms.",
            "No AI vision model is called in this MVP; user images are copied and indexed for the next refinement stage.",
        ],
    }
    write_json(output_dir / "blueprint.json", blueprint)
    write_json(output_dir / "research_manifest.json", evidence)
    project_readme = f"""# {display_name} — 3D project

Generated by MAKE-IT-TO-3D {APP_VERSION}.

- Buildings: {len(buildings)}
- Road segments: {len(roads)}
- Public image candidates: {len(commons)}
- User reference files: {len(user_refs)}

Open blueprint.json for geometry and research_manifest.json for sources and evidence.

**Accuracy note:** this is an initial blockout based on public map data. It is not a surveyed or construction-ready model. Verify inferred heights, footprints, and all public image matches.

OpenStreetMap attribution: © OpenStreetMap contributors, ODbL.
"""
    (output_dir / "README.md").write_text(project_readme, encoding="utf-8")
    print("[4/5] Saved blueprint.json and research_manifest.json")
    print("[5/5] Project research stage completed")
    return {"blueprint": blueprint, "evidence": evidence}

def find_blender(explicit: str | None) -> str | None:
    if explicit:
        path = Path(explicit).expanduser()
        if path.is_file():
            return str(path)
        raise FileNotFoundError(f"Blender executable not found: {path}")
    env_path = os.environ.get("BLENDER_EXECUTABLE")
    if env_path and Path(env_path).is_file():
        return env_path
    return shutil.which("blender")

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Research a place and prepare a Blender 3D blockout project.")
    parser.add_argument("place", help="Building, landmark, campus, or location name (include city/country for precision)")
    parser.add_argument("--output", default=None, help="Project output directory (default: projects/<place-slug>)")
    parser.add_argument("--radius", type=float, default=DEFAULT_RADIUS_M, help="Research radius in metres (25–2500; default 300)")
    parser.add_argument("--candidate", type=int, default=0, help="Nominatim result index when multiple places match (default 0)")
    parser.add_argument("--reference", action="append", default=[], help="User-provided image/PDF/reference file; may be repeated")
    parser.add_argument("--build", action="store_true", help="Also run Blender to create .blend and .glb files")
    parser.add_argument("--blender", default=None, help="Path to blender executable; otherwise use BLENDER_EXECUTABLE or PATH")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    output_dir = Path(args.output).expanduser().resolve() if args.output else repo_root / "projects" / safe_project_name(args.place)
    try:
        run_project(args.place, output_dir, args.radius, args.reference, args.candidate)
        if args.build:
            blender = find_blender(args.blender)
            if not blender:
                raise RuntimeError("Blender was not found. Install it and add it to PATH, set BLENDER_EXECUTABLE, or pass --blender.")
            build_script = Path(__file__).with_name("build_osm_blockout.py")
            command = [blender, "--background", "--python", str(build_script), "--",
                       "--blueprint", str(output_dir / "blueprint.json"),
                       "--output-dir", str(output_dir)]
            print("Running Blender blockout build...")
            subprocess.run(command, check=True)
        print(f"\nProject created: {output_dir}")
        if not args.build:
            print("Next: install Blender, then rerun with --build to export .blend and .glb.")
        return 0
    except (HTTPError, URLError, TimeoutError, RuntimeError, ValueError,
            FileNotFoundError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
