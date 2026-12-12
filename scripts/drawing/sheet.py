"""Turn a pet's animations into its sprite sheet, and check the result.

A pet's draw.py provides `render(pose) -> Image` (one W x H frame) and `ANIMS`, the 9 rows of
the sheet in order: `[("idle", [pose, …]), ("running-right", […]), …]`. A pose is a plain dict
that render() reads; two keys are applied here, after render():
- "rot" (degrees, counter-clockwise) around "rot_center" (default (24, 30));
- "flip": mirror the frame left to right (running-left usually mirrors running-right).
"""

from PIL import Image

from .canvas import CELL_H, CELL_W, COLS, ROWS, H, W
from .colors import TRANSPARENT


class DrawingError(ValueError):
    """A pet's drawing code doesn't follow the format: missing draw.py, ANIMS or render(), wrong rows…"""


# The rows of a .codex-pet sheet and their number of frames.
SHEET_ROWS = [("idle", 6), ("running-right", 8), ("running-left", 8), ("waving", 4), ("jumping", 5),
              ("failed", 8), ("waiting", 6), ("running", 6), ("review", 6)]


def check_anims(anims):
    """Raise DrawingError if ANIMS doesn't have the 9 rows of the format, in order, with their frame counts."""
    got = [(name, len(frames)) for name, frames in anims]
    if got != SHEET_ROWS:
        raise DrawingError(f"ANIMS must be {SHEET_ROWS}, got {got}")


def render_frame(render, pose):
    """One frame at canvas size, with the pose's rotation and mirror applied."""
    frame = render(pose)
    if frame.size != (W, H):
        raise DrawingError(f"render() must return a {W} x {H} image, got {frame.size}")
    if pose.get("rot"):
        frame = frame.rotate(pose["rot"], resample=Image.NEAREST, center=pose.get("rot_center", (24, 30)))
    if pose.get("flip"):
        frame = frame.transpose(Image.FLIP_LEFT_RIGHT)
    return frame


def render_sheet(anims, render):
    """The full sprite sheet: every frame scaled to its cell, unused cells left transparent."""
    check_anims(anims)
    sheet = Image.new("RGBA", (COLS * CELL_W, ROWS * CELL_H), TRANSPARENT)
    for r, (_, poses) in enumerate(anims):
        for c, pose in enumerate(poses):
            cell = render_frame(render, pose).resize((CELL_W, CELL_H), Image.NEAREST)
            sheet.paste(cell, (c * CELL_W, r * CELL_H))
    return sheet


def save_sheet(sheet, path):
    """Save as lossless WebP, the format Orca and Codex read."""
    sheet.save(path, "WEBP", lossless=True, quality=100, method=6)


def touching_edges(sheet):
    """Cells whose drawing touches an edge, as (row, column, sides) with sides among "TBLR"
    (top, bottom, left, right). Such a pixel would bleed into the next cell. Expected: []."""
    alpha = sheet.getchannel("A")
    found = []
    for r in range(ROWS):
        for c in range(COLS):
            box = alpha.crop((c * CELL_W, r * CELL_H, (c + 1) * CELL_W, (r + 1) * CELL_H)).getbbox()
            if box is None:
                continue
            left, top, right, bottom = box
            sides = "".join(s for s, hit in zip("TBLR", (top == 0, bottom == CELL_H, left == 0, right == CELL_W)) if hit)
            if sides:
                found.append((r, c, sides))
    return found


def differing_cells(a, b):
    """Cells where two sheets differ, as (row, column). Pixels that are fully transparent in both
    count as equal whatever their colour channels hold."""
    a, b = _normalised(a), _normalised(b)
    if a.size != b.size:
        raise ValueError(f"sheets of different sizes: {a.size} and {b.size}")
    cells = []
    for r in range(ROWS):
        for c in range(COLS):
            box = (c * CELL_W, r * CELL_H, (c + 1) * CELL_W, (r + 1) * CELL_H)
            if a.crop(box).tobytes() != b.crop(box).tobytes():
                cells.append((r, c))
    return cells


def _normalised(sheet):
    """RGBA copy where every fully transparent pixel is (0, 0, 0, 0)."""
    sheet = sheet.convert("RGBA")
    clear = sheet.getchannel("A").point(lambda a: 255 if a == 0 else 0)
    out = sheet.copy()
    out.paste(TRANSPARENT, mask=clear)
    return out
