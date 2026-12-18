"""Enums and role mapping rules for Unreal asset metadata views."""

from enum import StrEnum


class Role(StrEnum):
    """Supported team roles for asset filtering."""

    ART = "art"
    CAMERA = "camera"
    DEV = "dev"


class OutputSection(StrEnum):
    """Output sections the user can pick in the console menu."""

    ALL = "all"
    GROUPS = "groups"
    UNUSED = "unused"
    MISSING = "missing"
    SUMMARY = "summary"


class Area(StrEnum):
    """Department asset groups."""

    COSTUME = "Costume and Characters"
    MATERIALS = "Materials and Surfaces"
    PROPS = "Props and Set Dressing"
    OTHER = "Other Assets"


class UnusedReason(StrEnum):
    """Why an asset is flagged for review."""

    NO_REFERENCERS = "no referencers"


# Shared mapping so adding another team view only takes one config entry.
ROLE_CATEGORIES: dict[Role, set[str]] = {
    Role.ART: {"Meshes", "Textures", "Materials", "Animations"},
    Role.CAMERA: {"Cameras", "Sequences", "Levels"},
    Role.DEV: {"Blueprints", "Maps", "DataAssets"},
}
