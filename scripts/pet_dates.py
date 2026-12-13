#!/usr/bin/env python3
"""Write the date each pet was added, and last changed, for the site.

Reads them from git, so there is nothing to fill in by hand:
- created: the day the pet's spritesheet.webp first reached the repo;
- updated: the day it last changed, only if that is a later day than created.
Only the sheet counts: changing a pet's texts or translations doesn't update it.

Writes site/data/pet_dates.json, read by site/layouts/_partials/pet-data.html:
    {"braise": {"created": "2026-12-10"}, "...": {"created": "...", "updated": "..."}}
A pet that isn't committed yet has no dates, and its page shows none.

Run from anywhere, before building the site:
    python3 scripts/pet_dates.py

Needs only Python and git, with the whole history: in CI, check out with fetch-depth: 0.
"""

from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
PETS_DIR = ROOT / "pets"
OUT = ROOT / "site" / "data" / "pet_dates.json"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def sheet_dates(pet_id: str) -> dict:
    """Commit dates (YYYY-MM-DD, the day the commit reached the branch) of the pet's sheet, newest first."""
    days = git("log", "--follow", "--format=%cs", "--", f"pets/{pet_id}/spritesheet.webp").split()
    if not days:
        return {}
    dates = {"created": days[-1]}
    if days[0] != days[-1]:
        dates["updated"] = days[0]
    return dates


def main() -> int:
    try:
        shallow = git("rev-parse", "--is-shallow-repository")
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Needs git and the repo's history: {error}", file=sys.stderr)
        return 1
    if shallow == "true":
        print("This clone has only part of the history, so the dates would be wrong.\n"
              "Fetch it all (git fetch --unshallow), or in CI check out with fetch-depth: 0.", file=sys.stderr)
        return 1

    dates = {}
    for pet_dir in sorted(d for d in PETS_DIR.iterdir() if d.is_dir()):
        found = sheet_dates(pet_dir.name)
        if found:
            dates[pet_dir.name] = found
        else:
            print(f"{pet_dir.name}: not committed yet, no dates")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dates, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote the dates of {len(dates)} pets to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
