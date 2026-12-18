"""Read-only view builder that filters, groups, and checks Unreal asset metadata."""

from bonus.implementation.enums import Area, OutputSection, ROLE_CATEGORIES, Role, UnusedReason


def _is_costume(name: str, path: str) -> bool:
    """Checks if an asset belongs to costume or characters by folder or prefix."""
    return "/costume/" in path.lower() or "/characters/" in path.lower() or name.upper().startswith("SK_")


def _detect_area(name: str, path: str, refs: list[str], costume_paths: set[str]) -> Area:
    """Groups assets by Unreal prefix, referencer links, or folder path."""
    if _is_costume(name, path):
        return Area.COSTUME
    if name.upper().startswith(("M_", "T_")) or "/materials/" in path.lower():
        return Area.COSTUME if any(r in costume_paths for r in refs) else Area.MATERIALS
    if name.upper().startswith("SM_") or "/props/" in path.lower() or "/set/" in path.lower():
        return Area.PROPS
    return Area.OTHER


def build_role_view(assets: list[dict], role: Role | str = Role.ART) -> dict:
    """Builds a read-only asset summary for a valid role without modifying any files."""
    role_enum = Role(role)
    allowed = ROLE_CATEGORIES[role_enum]

    known_paths = {str(a.get("path") or "") for a in assets if a.get("path")}
    costume_paths = {
        str(a.get("path") or "") for a in assets
        if a.get("path") and _is_costume(str(a.get("name") or ""), str(a.get("path") or ""))
    }

    groups: dict[str, dict] = {}
    unused, missing_refs = [], []
    total_kb = total_assets = 0

    for asset in assets:
        category = str(asset.get("category") or "Unknown")
        if category not in allowed:
            continue

        name = str(asset.get("name") or "Unknown")
        path = str(asset.get("path") or "")
        try:
            size_kb = max(0, int(asset.get("size_kb") or 0))
        except (TypeError, ValueError):
            size_kb = 0
        raw_refs = asset.get("referencers")
        refs = [str(r) for r in raw_refs] if isinstance(raw_refs, list) else []

        area = _detect_area(name, path, refs, costume_paths).value
        total_assets += 1
        total_kb += size_kb

        bucket = groups.setdefault(area, {"total_size_kb": 0, "categories": {}})
        bucket["total_size_kb"] += size_kb
        bucket["categories"].setdefault(category, []).append(
            {"name": name, "path": path, "size_kb": size_kb, "referencer_count": len(refs)}
        )

        if not refs:
            unused.append({"name": name, "path": path, "size_kb": size_kb, "reason": UnusedReason.NO_REFERENCERS.value})

        missing = [r for r in refs if r not in known_paths]
        if missing:
            missing_refs.append({"name": name, "path": path, "missing_targets": missing})

    return {
        "view": f"{role_enum.title()} Team (Read-Only)",
        "role": role_enum.value,
        "total_assets": total_assets,
        "total_size_kb": total_kb,
        "groups": groups,
        "potentially_unused": unused,
        "missing_referencers": missing_refs,
    }


def select_output_section(view: dict, section: OutputSection | str = OutputSection.ALL) -> dict:
    """Returns either the full report or a single selected output section."""
    sec = OutputSection(section)
    if sec is OutputSection.ALL:
        return view
    if sec is OutputSection.GROUPS:
        return {"view": view["view"], "groups": view["groups"]}
    if sec is OutputSection.UNUSED:
        return {"view": view["view"], "potentially_unused": view["potentially_unused"]}
    if sec is OutputSection.MISSING:
        return {"view": view["view"], "missing_referencers": view["missing_referencers"]}
    return {
        "view": view["view"],
        "total_assets": view["total_assets"],
        "total_size_kb": view["total_size_kb"],
        "unused_count": len(view["potentially_unused"]),
        "missing_ref_count": len(view["missing_referencers"]),
    }
