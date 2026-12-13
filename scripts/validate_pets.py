#!/usr/bin/env python3
"""Check that every pet in pets/ follows the .codex-pet format and the repo's rules.

Usage: python3 scripts/validate_pets.py [<id> ...]   (all pets by default)

Run by CI on pull requests (.github/workflows/validate.yml). Needs Pillow
(requirements.txt).

Checks, per pets/<id>/:
- the folder name is a lower-case id (letters, digits, dashes) and holds only
  pet.json, spritesheet.webp and meta.json, plus the optional draw.py (the code that
  draws the sheet, see scripts/build_pet.py);
- pet.json has exactly id, displayName, description and spritesheetPath, with id
  equal to the folder name and spritesheetPath "spritesheet.webp";
- meta.json has author, license, kind and summary; the French translations
  (kind_fr, summary_fr, description_fr) are optional; so is variant_of, the id of the
  pet it is another version of, which must exist and not be a variant itself;
- no text field still holds a "TODO" placeholder (scripts/new_pet.py writes them);
- spritesheet.webp is a lossless WebP of 1536 x 1872 px with transparency: 8 x 9
  cells of 192 x 208 px, each row's frames drawn, unused cells fully transparent,
  and no pixel touching a cell edge (it would bleed into the next cell);
- if there is a draw.py, the sheet is exactly the one it draws.
"""

import json
import os
import re
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is missing. Activate the virtual environment (source .venv/bin/activate),\n"
             "or create it first: see \"Python scripts\" in README.md.")

from drawing import pets
from drawing.sheet import differing_cells, render_sheet

ROOT = Path(__file__).resolve().parent.parent
PETS = ROOT / "pets"

ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REQUIRED_FILES = {"pet.json", "spritesheet.webp", "meta.json"}
OPTIONAL_FILES = {"draw.py"}
PET_FIELDS = ["id", "displayName", "description", "spritesheetPath"]
META_REQUIRED = ["author", "license", "kind", "summary"]
META_OPTIONAL = ["kind_fr", "summary_fr", "description_fr", "variant_of"]
MAX_SHEET_BYTES = 2 * 1024 * 1024

COLUMNS, CELL_W, CELL_H = 8, 192, 208
SHEET_SIZE = (COLUMNS * CELL_W, 9 * CELL_H)
# Rows of the sheet, top to bottom: name and frame count.
ROWS = [
    ("idle", 6),
    ("running-right", 8),
    ("running-left", 8),
    ("waving", 4),
    ("jumping", 5),
    ("failed", 8),
    ("waiting", 6),
    ("running", 6),
    ("review", 6),
]


def load_json(path, errors):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        errors.append((path, f"cannot read it as JSON: {error}"))
        return None
    if not isinstance(data, dict):
        errors.append((path, "must be a JSON object"))
        return None
    return data


def check_strings(path, data, fields, errors):
    for field in fields:
        if field in data and not (isinstance(data[field], str) and data[field].strip()):
            errors.append((path, f'"{field}" must be a non-empty string'))
        elif field in data and data[field].strip().startswith("TODO"):
            errors.append((path, f'"{field}" still holds a placeholder: {data[field]}'))


def check_pet_json(folder, errors):
    path = folder / "pet.json"
    data = load_json(path, errors)
    if data is None:
        return
    missing = [f for f in PET_FIELDS if f not in data]
    extra = [f for f in data if f not in PET_FIELDS]
    if missing:
        errors.append((path, f"missing field(s): {', '.join(missing)}"))
    if extra:
        errors.append((path, f"unexpected field(s): {', '.join(extra)}. pet.json has exactly "
                             f"{', '.join(PET_FIELDS)}; anything else goes in meta.json"))
    check_strings(path, data, PET_FIELDS, errors)
    if "id" in data and data["id"] != folder.name:
        errors.append((path, f'"id" is "{data["id"]}" but the folder is "{folder.name}"'))
    if "spritesheetPath" in data and data["spritesheetPath"] != "spritesheet.webp":
        errors.append((path, '"spritesheetPath" must be "spritesheet.webp"'))


def check_meta_json(folder, errors):
    path = folder / "meta.json"
    data = load_json(path, errors)
    if data is None:
        return
    missing = [f for f in META_REQUIRED if f not in data]
    extra = [f for f in data if f not in META_REQUIRED + META_OPTIONAL]
    if missing:
        errors.append((path, f"missing field(s): {', '.join(missing)}"))
    if extra:
        errors.append((path, f"unexpected field(s): {', '.join(extra)}. Allowed: "
                             f"{', '.join(META_REQUIRED + META_OPTIONAL)}"))
    check_strings(path, data, META_REQUIRED + META_OPTIONAL, errors)
    if isinstance(data.get("variant_of"), str):
        check_variant_of(folder, path, data["variant_of"], errors)


def check_variant_of(folder, path, base, errors):
    """variant_of names the base pet: another existing pet, not a variant itself (no chains)."""
    base_meta = PETS / base / "meta.json"
    if base == folder.name:
        errors.append((path, '"variant_of" names the pet itself'))
    elif not base_meta.is_file():
        errors.append((path, f'"variant_of" is "{base}", but there is no pets/{base}/ with a meta.json'))
    else:
        try:
            base_data = json.loads(base_meta.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return  # reported when that pet is checked
        if isinstance(base_data, dict) and "variant_of" in base_data:
            errors.append((path, f'"variant_of" is "{base}", which is itself a variant of '
                                 f'"{base_data["variant_of"]}": name "{base_data["variant_of"]}" instead'))


def is_lossless_webp(path):
    """True if the file is a WebP whose image is VP8L (lossless) encoded."""
    with path.open("rb") as file:
        data = file.read()
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return False
    # Walk the RIFF chunks: a lossy image has a "VP8 " chunk, a lossless one "VP8L".
    offset = 12
    while offset + 8 <= len(data):
        chunk, size = data[offset:offset + 4], int.from_bytes(data[offset + 4:offset + 8], "little")
        if chunk == b"VP8L":
            return True
        if chunk == b"VP8 ":
            return False
        offset += 8 + size + (size & 1)
    return False


def check_sheet(folder, errors):
    path = folder / "spritesheet.webp"
    if path.stat().st_size > MAX_SHEET_BYTES:
        errors.append((path, f"is {path.stat().st_size // 1024} KB; keep it under "
                             f"{MAX_SHEET_BYTES // 1024 // 1024} MB"))
    try:
        image = Image.open(path)
        image.load()
    except Exception as error:  # Pillow raises many kinds of errors on broken files
        errors.append((path, f"cannot open it as an image: {error}"))
        return
    if image.format != "WEBP":
        errors.append((path, f"is a {image.format} file, not a WebP"))
        return
    if not is_lossless_webp(path):
        errors.append((path, "must be a lossless WebP (lossy compression blurs pixel art)"))
    if image.size != SHEET_SIZE:
        errors.append((path, f"is {image.size[0]} x {image.size[1]} px, not "
                             f"{SHEET_SIZE[0]} x {SHEET_SIZE[1]}"))
        return
    if "A" not in image.getbands():
        errors.append((path, "has no transparency: the background must be transparent"))
        return

    alpha = image.getchannel("A")
    for row, (name, frames) in enumerate(ROWS):
        for column in range(COLUMNS):
            left, top = column * CELL_W, row * CELL_H
            box = alpha.crop((left, top, left + CELL_W, top + CELL_H)).getbbox()
            where = f"row {row} ({name}), frame {column + 1}"
            if column >= frames:
                if box:
                    errors.append((path, f"{where}: this row has {frames} frames, "
                                         "so this cell must stay fully transparent"))
            elif not box:
                errors.append((path, f"{where} is empty"))
            elif box[0] == 0 or box[1] == 0 or box[2] == CELL_W or box[3] == CELL_H:
                errors.append((path, f"{where} touches the edge of its cell; leave at least "
                                     "1 transparent pixel on each side"))


def check_drawing(folder, errors):
    """The sheet must be the one draw.py draws, so that the code and the image never drift apart."""
    try:
        module = pets.load(folder.name)
        sheet = render_sheet(module.ANIMS, module.render)
    except Exception as error:  # the pet's own code: report whatever goes wrong
        errors.append((folder / "draw.py", f"cannot draw the sheet: {type(error).__name__}: {error}"))
        return
    with Image.open(folder / "spritesheet.webp") as current:
        if current.size != sheet.size:
            return  # already reported by check_sheet
        cells = differing_cells(sheet, current)
    if cells:
        row, column = cells[0]
        errors.append((folder / "spritesheet.webp",
                       f"isn't the sheet that draw.py draws: {len(cells)} cell(s) differ, the first at row "
                       f"{row}, column {column}. Run: python3 scripts/build_pet.py {folder.name}"))


def check_pet(folder):
    errors = []
    if not ID_PATTERN.match(folder.name):
        errors.append((folder, "the folder name must be a lower-case id: letters, digits and "
                               "dashes, e.g. my-pet"))
    names = {p.name for p in folder.iterdir()}
    for name in sorted(REQUIRED_FILES - names):
        errors.append((folder / name, "is missing"))
    for name in sorted(names - REQUIRED_FILES - OPTIONAL_FILES):
        errors.append((folder / name, "is not part of a pet: only pet.json, spritesheet.webp, "
                                      "meta.json and the optional draw.py belong in the folder"))
    if (folder / "pet.json").is_file():
        check_pet_json(folder, errors)
    if (folder / "meta.json").is_file():
        check_meta_json(folder, errors)
    if (folder / "spritesheet.webp").is_file():
        check_sheet(folder, errors)
        if (folder / "draw.py").is_file():
            check_drawing(folder, errors)
    return errors


def report(path, message):
    relative = path.relative_to(ROOT)
    if os.environ.get("GITHUB_ACTIONS"):
        # Shows the error on the file in the pull request.
        print(f"::error file={relative}::{message}")
    print(f"{relative}: {message}")


def main(ids):
    folders = [PETS / i for i in ids] if ids else sorted(p for p in PETS.iterdir() if p.is_dir())
    failed = 0
    for folder in folders:
        if not folder.is_dir():
            report(folder, "no such pet folder")
            failed += 1
            continue
        errors = check_pet(folder)
        if errors:
            failed += 1
            for path, message in errors:
                report(path, message)
        else:
            print(f"ok  {folder.name}")
    if failed:
        print(f"\n{failed} of {len(folders)} pet(s) failed.")
        return 1
    print(f"\nAll {len(folders)} pets are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
