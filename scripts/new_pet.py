#!/usr/bin/env python3
"""Start a new pet from an existing one, rather than from a blank page.

Usage:
    python3 scripts/new_pet.py <new-id> --from <existing-id> [--name "Display Name"] [--author handle]

Creates pets/<new-id>/ with:
- draw.py: a copy of the existing pet's drawing code, with a new header to fill in;
- pet.json and meta.json, with "TODO" placeholders that scripts/validate_pets.py refuses
  until they are replaced;
- spritesheet.webp, drawn right away by scripts/build_pet.py.

The new pet starts as a twin of the one it comes from: then change its palette, shapes,
props and animations in draw.py, and run scripts/build_pet.py <new-id> --preview to see it.
Pick the closest existing pet: a four-legged animal with a tail (timini), a floating
character (brume), a character holding props (boulon, sire-commit)…
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PETS = ROOT / "pets"
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def header(new_id, name, author):
    return (
        f"# {name}, TODO: what it looks like and what it does while your agents work.\n"
        f"# Designed by {author}, drawn in code with TODO (an AI model, or by hand).\n"
        "# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).\n"
        f"# Build: python3 scripts/build_pet.py {new_id}\n"
    )


def without_header(code):
    """The code without its leading block of comment lines."""
    lines = code.splitlines(keepends=True)
    i = 0
    while i < len(lines) and lines[i].startswith("#"):
        i += 1
    return "".join(lines[i:])


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Start a new pet from an existing one.")
    parser.add_argument("id", help="id of the new pet: lower case, digits and dashes, e.g. my-pet")
    parser.add_argument("--from", dest="source", required=True, metavar="ID", help="the pet to start from")
    parser.add_argument("--name", help="display name (default: the id, capitalised)")
    parser.add_argument("--author", default="TODO", help="your name or GitHub handle")
    args = parser.parse_args()

    if not ID_PATTERN.match(args.id):
        parser.error(f'"{args.id}" is not a valid id: use lower-case letters, digits and dashes, e.g. my-pet')
    target = PETS / args.id
    if target.exists():
        parser.error(f"pets/{args.id}/ already exists")
    source = PETS / args.source / "draw.py"
    if not source.is_file():
        parser.error(f"pets/{args.source}/draw.py doesn't exist: pick a pet that has drawing code")

    try:
        import PIL  # noqa: F401 (needed by build_pet.py below: check before creating anything)
    except ImportError:
        sys.exit("Pillow is missing. Activate the virtual environment (source .venv/bin/activate),\n"
                 "or create it first: see \"Python scripts\" in README.md.")

    name = args.name or args.id.replace("-", " ").title()
    target.mkdir()
    code = source.read_text(encoding="utf-8")
    (target / "draw.py").write_text(header(args.id, name, args.author) + without_header(code), encoding="utf-8")
    write_json(target / "pet.json", {
        "id": args.id,
        "displayName": name,
        "description": "TODO: one plain sentence, in English: what it does while your agents work, "
                       "while they wait for you, and when it's done.",
        "spritesheetPath": "spritesheet.webp",
    })
    write_json(target / "meta.json", {
        "author": args.author,
        "license": "CC-BY-4.0",
        "kind": "TODO: species or kind, e.g. Dragon",
        "summary": "TODO: one short line for the gallery card.",
    })

    build = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_pet.py"), args.id])
    if build.returncode != 0:
        sys.exit(build.returncode)

    print(f"""
Created pets/{args.id}/, a copy of {args.source} for now. Next:
  1. Fill in the TODOs in pets/{args.id}/pet.json, meta.json and the header of draw.py.
  2. Change draw.py: palette first, then shapes, props and animations.
  3. Look at it: python3 scripts/build_pet.py {args.id} --preview   (out/{args.id}.gif)
  4. Check it:   python3 scripts/validate_pets.py {args.id}""")


if __name__ == "__main__":
    main()
