"""CLI and interactive console menu for the Unreal asset metadata views."""

import argparse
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

        print("Invalid choice. Please enter a listed number, name, or 'q' to exit.")


def _run_interactive(assets: list[dict]) -> None:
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

        view = build_role_view(assets, role=Role(role))
        print(json.dumps(select_output_section(view, section=OutputSection(section)), indent=2))


def _load_assets(input_path: str | None) -> list[dict]:
    """Loads custom asset JSON or returns the built-in sample assets."""
    if not input_path:
        return SAMPLE_ASSETS
    path = Path(input_path)
    if not path.exists():
        raise FileNotFoundError(f"Asset file not found: {path}")
    assets = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(assets, list):
        raise ValueError("Input JSON must be an array of asset objects.")
    return assets


def main() -> None:
    """Runs one-shot CLI output when flags are given, or interactive menu otherwise."""
    parser = argparse.ArgumentParser(description="Generate a role-based Unreal asset view.")
    parser.add_argument("--input", help="Optional path to a JSON array of asset metadata.")
    parser.add_argument("--role", choices=[r.value for r in Role], help="Target team role.")
    parser.add_argument("--section", choices=[s.value for s in OutputSection], help="Output section to print.")
    args = parser.parse_args()

    try:
        assets = _load_assets(args.input)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)

    if args.role or args.section:
        role = Role(args.role) if args.role else Role.ART
        section = OutputSection(args.section) if args.section else OutputSection.ALL
        view = build_role_view(assets, role=role)
        print(json.dumps(select_output_section(view, section=section), indent=2))
        return

    _run_interactive(assets)


if __name__ == "__main__":
    main()
