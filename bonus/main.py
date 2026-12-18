"""Interactive console menu for Unreal asset metadata views."""

import json
from pathlib import Path
import sys

# Ensure project root is importable when running `python bonus/main.py` directly.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from bonus.implementation import (
    OutputSection,
    Role,
    SAMPLE_ASSETS,
    build_role_view,
    select_output_section,
)


def _prompt_choice(title: str, options: list[str], allow_back: bool = False) -> str | None:
    """Prompts until valid choice, returning 'back' or None on exit."""
    while True:
        print(f"\n{title}")
        for idx, opt in enumerate(options, start=1):
            print(f"  {idx}. {opt}")
        if allow_back:
            print("  b. Go back")
        print("  q. Exit")

        try:
            raw = input("Enter choice: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return None

        if raw in {"q", "exit", "0"}:
            return None
        if allow_back and raw in {"b", "back"}:
            return "back"
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        if raw in options:
            return raw

        print("Invalid choice. Please try again.")


def main() -> None:
    """Runs the interactive console menu with back, retry, loop, and exit support."""
    roles = [r.value for r in Role]
    sections = [s.value for s in OutputSection]

    while True:
        role = _prompt_choice("Choose role:", roles, allow_back=False)
        if role is None:
            print("Exited.")
            return

        section = _prompt_choice(f"Choose output for '{role}':", sections, allow_back=True)
        if section is None:
            print("Exited.")
            return
        if section == "back":
            continue

        try:
            view = build_role_view(SAMPLE_ASSETS, role=Role(role))
            print(json.dumps(select_output_section(view, section=OutputSection(section)), indent=2))
        except (ValueError, KeyError, TypeError) as exc:
            print(f"Error building view: {exc}")


if __name__ == "__main__":
    main()
