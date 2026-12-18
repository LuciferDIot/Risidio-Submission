"""Read-only view builder that filters, groups, and checks Unreal asset metadata."""

from bonus.implementation.enums import Area, OutputSection, ROLE_CATEGORIES, Role, UnusedReason


def _detect_area(name: str, path: str, referencers: list[str], path_to_area: dict[str, Area]) -> Area:
    """Groups assets using Unreal name prefixes, referencer links, and folder hints."""
    upper_name = name.upper()
    lower_path = path.lower()

    if "/costume/" in lower_path or "/characters/" in lower_path or upper_name.startswith("SK_"):
        return Area.COSTUME
    if upper_name.startswith(("M_", "T_")) or "/materials/" in lower_path:
        # If a texture or material is only used by a costume asset, keep it under Costume.
        if any(path_to_area.get(ref) == Area.COSTUME for ref in referencers):
            return Area.COSTUME
        return Area.MATERIALS
    if upper_name.startswith("SM_") or "/props/" in lower_path or "/set/" in lower_path:
        return Area.PROPS
    return Area.OTHER


def _find_unused_paths(assets: list[dict]) -> dict[str, UnusedReason]:
    """Finds assets with no referencers and assets only referenced by unused assets."""
    refs_by_path: dict[str, list[str]] = {}
    for asset in assets:
        path = str(asset.get("path") or "")
        refs = asset.get("referencers") or []
        if path:
            refs_by_path[path] = [str(r) for r in refs]

    unused_reasons: dict[str, UnusedReason] = {}
    for path, refs in refs_by_path.items():
        if not refs:
            unused_reasons[path] = UnusedReason.NO_REFERENCERS

    # Follow referencers links so assets only used by unused assets are also surfaced.
    changed = True
    while changed:
        changed = False
        for path, refs in refs_by_path.items():
            if path not in unused_reasons and refs and all(ref in unused_reasons for ref in refs):
                unused_reasons[path] = UnusedReason.INDIRECT_UNUSED
                changed = True

    return unused_reasons


def build_role_view(assets: list[dict], role: Role | str = Role.ART) -> dict:
    """Builds a read-only asset summary for a valid role without modifying any files."""
    role_enum = Role(role)
    allowed = ROLE_CATEGORIES[role_enum]
    known_paths = {str(a.get("path") or "") for a in assets if a.get("path")}
    unused_reasons = _find_unused_paths(assets)

    # First pass maps character/costume paths so linked textures in scattered folders follow them.
    path_to_area: dict[str, Area] = {}
    for asset in assets:
        name = str(asset.get("name") or "")
        path = str(asset.get("path") or "")
        if "/costume/" in path.lower() or "/characters/" in path.lower() or name.upper().startswith("SK_"):
            path_to_area[path] = Area.COSTUME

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

        area = _detect_area(name, path, refs, path_to_area).value
        total_assets += 1
        total_kb += size_kb

        if area not in groups:
            groups[area] = {"total_size_kb": 0, "categories": {}}
        if category not in groups[area]["categories"]:
            groups[area]["categories"][category] = []

        groups[area]["total_size_kb"] += size_kb
        groups[area]["categories"][category].append({
            "name": name,
            "path": path,
            "size_kb": size_kb,
            "referencer_count": len(refs),
        })

        if path in unused_reasons:
            potentially_unused.append({
                "name": name,
                "path": path,
                "size_kb": size_kb,
                "reason": unused_reasons[path].value,
            })

        missing_targets = [ref for ref in refs if ref not in known_paths]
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


def build_costume_art_view(assets: list[dict]) -> dict:
    """Builds the default costume and art team view."""
    return build_role_view(assets, role=Role.ART)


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
