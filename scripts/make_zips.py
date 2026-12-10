#!/usr/bin/env python3
"""Build the downloadable bundles for the site.

For each pets/<id>/, writes site/static/downloads/<id>.codex-pet.zip containing
pet.json and spritesheet.webp at the root of the archive (no wrapping folder),
as Orca's import expects. meta.json stays out: it is for the site only.

Archives are reproducible: fixed timestamps and file order, so an unchanged pet
gives a byte-identical zip.

Run from anywhere, before building the site:
    python3 scripts/make_zips.py

Temporary: this moves into the Python generator (`python -m generator build`) once it is imported.
"""

from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
PETS_DIR = ROOT / "pets"
OUT_DIR = ROOT / "site" / "static" / "downloads"
FILES = ("pet.json", "spritesheet.webp")
FIXED_DATE = (1980, 1, 1, 0, 0, 0)  # earliest date the zip format allows


def build_zip(pet_dir: Path, dest: Path) -> None:
    with zipfile.ZipFile(dest, "w") as archive:
        for name in FILES:
            info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16  # regular file, rw-r--r--
            archive.writestr(info, (pet_dir / name).read_bytes())


def main() -> int:
    pet_dirs = sorted(d for d in PETS_DIR.iterdir() if d.is_dir())
    missing = [f"{d.name}/{f}" for d in pet_dirs for f in FILES if not (d / f).is_file()]
    if missing:
        print("Missing files: " + ", ".join(missing), file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.codex-pet.zip"):
        old.unlink()  # drop zips of pets that were renamed or removed
    for pet_dir in pet_dirs:
        dest = OUT_DIR / f"{pet_dir.name}.codex-pet.zip"
        build_zip(pet_dir, dest)
        print(f"{dest.relative_to(ROOT)}  {dest.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
