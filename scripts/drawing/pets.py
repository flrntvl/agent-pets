"""Find and load the pets' drawing code: pets/<id>/draw.py."""

import importlib.util
from pathlib import Path

from .sheet import DrawingError

PETS_DIR = Path(__file__).resolve().parents[2] / "pets"


def draw_path(pet_id):
    return PETS_DIR / pet_id / "draw.py"


def with_drawing_code():
    """Ids of the pets that have a draw.py, sorted. Hand-drawn pets have none."""
    return sorted(p.parent.name for p in PETS_DIR.glob("*/draw.py"))


def load(pet_id):
    """A fresh copy of pets/<id>/draw.py as a module. Ids may contain dashes, so the file is
    loaded by its path rather than imported by name."""
    path = draw_path(pet_id)
    if not path.is_file():
        raise DrawingError(f"{path.relative_to(PETS_DIR.parent)} doesn't exist")
    spec = importlib.util.spec_from_file_location("pet_" + pet_id.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in ("render", "ANIMS"):
        if not hasattr(module, name):
            raise DrawingError(f"{path.relative_to(PETS_DIR.parent)} must define {name}")
    return module


def variant(base_id, **colors):
    """render and ANIMS of another pet with some of its colours replaced, for a colour variant:

        render, ANIMS = variant("braise", BODY=(64, 62, 80, 255), WING=(210, 62, 72, 255))

    Each name must be a module-level colour of pets/<base_id>/draw.py that render() reads when
    it draws. The base pet itself is left untouched: this works on a fresh copy of its code."""
    base = load(base_id)
    for name, value in colors.items():
        if not hasattr(base, name):
            raise DrawingError(f"pets/{base_id}/draw.py has no colour named {name}")
        setattr(base, name, value)
    return base.render, base.ANIMS
