"""Command-line interface for MAKE-IT-TO-3D."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError

from .research import run_project, safe_project_name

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
    parser = argparse.ArgumentParser(
        description="Research a real-world place and create an editable 3D blockout."
    )
    parser.add_argument(
        "place",
        help="Building, landmark, campus, or location name (include city/country for precision)",
    )
    parser.add_argument("--output", default=None,
                        help="Project output directory (default: projects/<place-slug>)")
    parser.add_argument("--radius", type=float, default=300.0,
                        help="Research radius in metres (25–2500; default 300)")
    parser.add_argument("--candidate", type=int, default=0,
                        help="Nominatim result index when multiple places match")
    parser.add_argument("--reference", action="append", default=[],
                        help="User-provided image/PDF/reference file; may be repeated")
    parser.add_argument("--build", action="store_true",
                        help="Also run Blender to create .blend and .glb files")
    parser.add_argument("--blender", default=None,
                        help="Path to Blender executable; otherwise use BLENDER_EXECUTABLE or PATH")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    output_dir = (
        Path(args.output).expanduser().resolve()
        if args.output
        else repo_root / "projects" / safe_project_name(args.place)
    )
    try:
        run_project(args.place, output_dir, args.radius, args.reference, args.candidate)
        if args.build:
            blender = find_blender(args.blender)
            if not blender:
                raise RuntimeError(
                    "Blender was not found. Install it and add it to PATH, "
                    "set BLENDER_EXECUTABLE, or pass --blender."
                )
            build_script = Path(__file__).with_name("blender_builder.py")
            command = [
                blender, "--background", "--python", str(build_script), "--",
                "--blueprint", str(output_dir / "blueprint.json"),
                "--output-dir", str(output_dir),
            ]
            print("Running Blender blockout build...")
            subprocess.run(command, check=True)
        print(f"\nProject created: {output_dir}")
        if not args.build:
            print("Next: install Blender, then rerun with --build to export .blend and .glb.")
        return 0
    except (
        HTTPError, URLError, TimeoutError, RuntimeError, ValueError,
        FileNotFoundError, subprocess.CalledProcessError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
