"""Modular implementation package for Unreal asset metadata role views."""

from bonus.implementation.enums import Area, OutputSection, ROLE_CATEGORIES, Role, UnusedReason
from bonus.implementation.sample_data import SAMPLE_ASSETS
from bonus.implementation.viewer import (
    build_costume_art_view,
    build_role_view,
    select_output_section,
)

__all__ = [
    "Area",
    "OutputSection",
    "ROLE_CATEGORIES",
    "Role",
    "SAMPLE_ASSETS",
    "UnusedReason",
    "build_costume_art_view",
    "build_role_view",
    "select_output_section",
]
