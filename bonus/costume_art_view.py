"""Read-only helper that turns Unreal asset metadata into a costume and art view."""

import argparse
import json
from pathlib import Path

SAMPLE_ASSETS = [
    {"name": "SM_Chair_01", "category": "Meshes", "path": "/Game/Props/SM_Chair_01", "size_kb": 420, "referencers": ["/Game/Maps/Ballroom"]},
    {"name": "T_Velvet_Red", "category": "Textures", "path": "/Game/Materials/T_Velvet_Red", "size_kb": 8100, "referencers": ["/Game/Materials/M_Curtain"]},
    {"name": "M_Curtain", "category": "Materials", "path": "/Game/Materials/M_Curtain", "size_kb": 60, "referencers": ["/Game/Props/SM_Curtain"]},
    {"name": "SK_Gown_Lady", "category": "Meshes", "path": "/Game/Characters/Costume/SK_Gown_Lady", "size_kb": 15300, "referencers": []},
    {"name": "T_Gown_Diffuse", "category": "Textures", "path": "/Game/Characters/Costume/T_Gown_Diffuse", "size_kb": 10240, "referencers": ["/Game/Characters/Costume/SK_Gown_Lady"]},
    {"name": "SM_Candelabra", "category": "Meshes", "path": "/Game/Set/SM_Candelabra", "size_kb": 530, "referencers": ["/Game/Maps/Ballroom"]},
]

ART_CATEGORIES = {"Meshes", "Textures", "Materials", "Animations"}


def _detect_area(path: str) -> str:
    """Maps scattered Unreal folder paths into a simple art team area."""
    lower = path.lower()
    if "/costume/" in lower or "/characters/" in lower:
        return "Costume and Characters"
    if "/materials/" in lower:
        return "Materials and Surfaces"
    if "/props/" in lower or "/set/" in lower:
        return "Props and Set Dressing"
    return "Other Art Assets"


def build_costume_art_view(assets: list[dict]) -> dict:
    """Builds a read-only art summary grouped by area without editing any assets."""
    groups: dict[str, dict] = {}
    unused = []
    total_kb = 0
    total_assets = 0

    for asset in assets:
        category = asset.get("category", "Unknown")
        if category not in ART_CATEGORIES:
            continue

        area = _detect_area(asset.get("path", ""))
        size_kb = int(asset.get("size_kb", 0))
        refs = asset.get("referencers", [])

        total_assets += 1
        total_kb += size_kb

        # Create area bucket on first sight so grouping stays flat and easy to read.
        if area not in groups:
            groups[area] = {"total_size_kb": 0, "categories": {}}
        if category not in groups[area]["categories"]:
            groups[area]["categories"][category] = []

        groups[area]["total_size_kb"] += size_kb
        groups[area]["categories"][category].append({
            "name": asset["name"],
            "path": asset["path"],
            "size_kb": size_kb,
            "referencer_count": len(refs),
        })

        # Empty referencers only flag candidates for review. Nothing is deleted.
        if not refs:
            unused.append({"name": asset["name"], "path": asset["path"], "size_kb": size_kb})

    return {
        "view": "Costume / Art Team (Read-Only)",
        "total_assets": total_assets,
        "total_size_kb": total_kb,
        "groups": groups,
        "potentially_unused": unused,
    }


def main() -> None:
    """Reads sample or custom asset JSON and prints the read-only art view."""
    parser = argparse.ArgumentParser(description="Generate a costume and art asset view.")
    parser.add_argument("--input", help="Optional path to a JSON array of asset metadata.")
    args = parser.parse_args()

    assets = json.loads(Path(args.input).read_text(encoding="utf-8")) if args.input else SAMPLE_ASSETS
    print(json.dumps(build_costume_art_view(assets), indent=2))


if __name__ == "__main__":
    main()
