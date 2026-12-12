"""Toolkit to draw the pets in code. A pet's pets/<id>/draw.py starts with, for instance:

    from drawing import Frame, Layer, fx, INK, WHITE

and defines render(pose) and ANIMS (see sheet.py); a colour variant uses variant() instead
(see pets.py). scripts/build_pet.py turns it into the pet's spritesheet.webp.
"""

from .canvas import CELL_H, CELL_W, COLS, ROWS, SCALE, H, W, Frame, Layer, recolor_rows
from .colors import *  # noqa: F401,F403 (the shared colours)
from .effects import fx, star
from .pets import variant
