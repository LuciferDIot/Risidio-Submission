"""Read-only view builder that filters, groups, and checks Unreal asset metadata."""

from bonus.implementation.enums import Area, OutputSection, ROLE_CATEGORIES, Role, UnusedReason


def _is_costume_asset(name: str, path: str) -> bool:
    """Checks whether an asset belongs to costume or characters by folder or prefix."""
    lower_path = path.lower()
    return "/costume/" in lower_path or "/characters/" in lower_path or name.upper().startswith("SK_")


def _index_assets(assets: list[dict]) -> tuple[set[str], set[str]]:
    """Collects all known asset paths and costume/character paths."""
    known_paths = set()
    costume_paths = set()
    for asset in assets:
        path = str(asset.get("path") or "")
        name = str(asset.get("name") or "")
        if path:
            known_paths.add(path)
            if _is_costume_asset(name, path):
                costume_paths.add(path)
    return known_paths, costume_paths


def _detect_area(name: str, path: str, referencers: list[str], costume_paths: set[str]) -> Area:
    """Groups assets using Unreal name prefixes, referencer links, and folder hints."""
    if _is_costume_asset(name, path):
        return Area.COSTUME
    if name.upper().startswith(("M_", "T_")) or "/materials/" in path.lower():
        for ref in referencers:
            if ref in costume_paths:
                return Area.COSTUME
        return Area.MATERIALS
    if name.upper().startswith("SM_") or "/props/" in path.lower() or "/set/" in path.lower():
        return Area.PROPS
    return Area.OTHER


def _add_to_group(groups: dict[str, dict], area: str, category: str, entry: dict) -> None:
    """Adds one asset entry into its area and category bucket and updates total size."""
    if area not in groups:
        groups[area] = {"total_size_kb": 0, "categories": {}}
    if category not in groups[area]["categories"]:
        groups[area]["categories"][category] = []

    groups[area]["total_size_kb"] += entry["size_kb"]
    groups[area]["categories"][category].append(entry)


def _find_missing_targets(refs: list[str], known_paths: set[str]) -> list[str]:
    """Returns referencer paths that are missing from the scanned asset list."""
    missing = []
    for ref in refs:
        if ref not in known_paths:
            missing.append(ref)
    return missing


def build_role_view(assets: list[dict], role: Role | str = Role.ART) -> dict:
    """Builds a read-only asset summary for a valid role without modifying any files."""
    role_enum = Role(role)
    allowed = ROLE_CATEGORIES[role_enum]
    known_paths, costume_paths = _index_assets(assets)

    groups: dict[str, dict] = {}
    potentially_unused = []
    missing_referencers = []
    total_kb = 0
    total_assets = 0

    for asset in assets:
        category = str(asset.get("category") or "Unknown")
        if category not in allowed:
            continue

        name = str(asset.get("name") or "Unknown")
        path = str(asset.get("path") or "")
        size_kb = int(asset.get("size_kb") or 0)
        refs = [str(r) for r in (asset.get("referencers") or [])]

        area = _detect_area(name, path, refs, costume_paths).value
        total_assets += 1
        total_kb += size_kb

        entry = {"name": name, "path": path, "size_kb": size_kb, "referencer_count": len(refs)}
        _add_to_group(groups, area, category, entry)

        # Empty referencers only flag items to check later. Nothing is deleted.
        if not refs:
            potentially_unused.append({
                "name": name,
                "path": path,
                "size_kb": size_kb,
                "reason": UnusedReason.NO_REFERENCERS.value,
            })

        missing_targets = _find_missing_targets(refs, known_paths)
        if missing_targets:
            missing_referencers.append({"name": name, "path": path, "missing_targets": missing_targets})

    return {
        "view": f"{role_enum.title()} Team (Read-Only)",
        "role": role_enum.value,
        "total_assets": total_assets,
        "total_size_kb": total_kb,
        "groups": groups,
        "potentially_unused": potentially_unused,
        "missing_referencers": missing_referencers,
    }


def select_output_section(view: dict, section: OutputSection | str = OutputSection.ALL) -> dict:
    """Returns either the full report or a single selected output section."""
    section_enum = OutputSection(section)
    if section_enum is OutputSection.ALL:
        return view
    if section_enum is OutputSection.GROUPS:
        return {"view": view["view"], "groups": view["groups"]}
    if section_enum is OutputSection.UNUSED:
        return {"view": view["view"], "potentially_unused": view["potentially_unused"]}
    if section_enum is OutputSection.MISSING:
        return {"view": view["view"], "missing_referencers": view["missing_referencers"]}
    return {
        "view": view["view"],
        "total_assets": view["total_assets"],
        "total_size_kb": view["total_size_kb"],
        "unused_count": len(view["potentially_unused"]),
        "missing_ref_count": len(view["missing_referencers"]),
    }
