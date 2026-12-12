#!/usr/bin/env python3
"""Draw a pet's sprite sheet from its drawing code, pets/<id>/draw.py.

Usage:
    python3 scripts/build_pet.py <id> [<id> ...]   # write pets/<id>/spritesheet.webp
    python3 scripts/build_pet.py --all             # every pet that has a draw.py
Options:
    --out DIR   write the sheet to DIR/<id>/spritesheet.webp instead, with a copy of pet.json:
                a bundle you can import in Orca to try a change, pets/<id>/ left untouched
    --check     draw in memory and compare with the sheet already in pets/<id>/, without writing
    --preview   also write out/<id>.gif (six states, Orca's timings), out/<id>.png (whole sheet) and
                out/<id>-sizes.png (key frames at 60, 180 and 360 px, on light and dark backgrounds)

The sheet is only rewritten when its pixels change, so an unchanged pet leaves no diff.
Exits with 1 if a sheet differs (--check) or if a drawing touches the edge of its cell.
Needs Pillow (requirements.txt).
"""

import argparse
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is missing. Activate the virtual environment (source .venv/bin/activate),\n"
             "or create it first: see \"Python scripts\" in README.md.")

from drawing import pets, preview
from drawing.sheet import DrawingError, differing_cells, render_sheet, save_sheet, touching_edges

OUT_DIR = Path(__file__).resolve().parent.parent / "out"


def build(pet_id, check, with_preview, out=None):
    """Build one pet; returns True if all went well."""
    module = pets.load(pet_id)
    sheet = render_sheet(module.ANIMS, module.render)
    folder = pets.PETS_DIR / pet_id
    path = folder / "spritesheet.webp"
    ok = True

    if out:
        target = out / pet_id
        target.mkdir(parents=True, exist_ok=True)
        save_sheet(sheet, target / "spritesheet.webp")
        if (folder / "pet.json").is_file():
            shutil.copyfile(folder / "pet.json", target / "pet.json")
        status = f"written to {target}"
    else:
        if path.is_file():
            with Image.open(path) as current:
                cells = differing_cells(sheet, current)
        else:
            cells = None  # no sheet yet
        if check:
            if cells == []:
                status = "identical"
            else:
                status = "no sheet to compare with" if cells is None else f"differs in {len(cells)} cell(s): {cells}"
                ok = False
        elif cells == []:
            status = "unchanged"
        else:
            save_sheet(sheet, path)
            status = "written"

    edges = touching_edges(sheet)
    if edges:
        status += f"; touching the edge of their cell: {edges}"
        ok = False

    if with_preview:
        OUT_DIR.mkdir(exist_ok=True)
        preview.gif(sheet, OUT_DIR / f"{pet_id}.gif")
        preview.overview(sheet, OUT_DIR / f"{pet_id}.png")
        preview.sizes(sheet, OUT_DIR / f"{pet_id}-sizes.png")
        status += f"; preview in out/{pet_id}.gif, {pet_id}.png and {pet_id}-sizes.png"

    print(f"{pet_id}: {status}")
    return ok


def main():
    parser = argparse.ArgumentParser(description="Draw pets' sprite sheets from pets/<id>/draw.py.")
    parser.add_argument("ids", nargs="*", metavar="id", help="pet id(s)")
    parser.add_argument("--all", action="store_true", help="every pet that has a draw.py")
    parser.add_argument("--out", type=Path, metavar="DIR",
                        help="write DIR/<id>/spritesheet.webp and a copy of pet.json instead of pets/<id>/")
    parser.add_argument("--check", action="store_true", help="compare with the current sheets, don't write")
    parser.add_argument("--preview", action="store_true", help="also write a GIF and an overview in out/")
    args = parser.parse_args()

    if args.out and args.check:
        parser.error("--out and --check don't go together")
    ids = pets.with_drawing_code() if args.all else args.ids
    if not ids:
        parser.error("give one or more pet ids, or --all")

    ok = True
    for pet_id in ids:
        try:
            ok = build(pet_id, args.check, args.preview, args.out) and ok
        except DrawingError as e:
            print(f"{pet_id}: {e}")
            ok = False
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
