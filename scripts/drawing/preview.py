"""Previews of a sprite sheet, to look at a pet before shipping it."""

from PIL import Image, ImageDraw

from .canvas import CELL_H, CELL_W

BACKGROUND = (236, 236, 240, 255)

def _durations(frames, each, last):
    return [each] * (frames - 1) + [last]


# The states shown by the GIF: (label, sheet row, frame durations in ms, as Orca plays them).
STATES = [
    ("idle", 0, [1680, 660, 660, 840, 840, 1920]),
    ("working", 7, _durations(6, 120, 220)),
    ("waiting", 6, _durations(6, 150, 260)),
    ("done", 8, _durations(6, 150, 280)),
    ("hover", 4, _durations(5, 140, 280)),
    ("drag", 1, _durations(8, 120, 220)),
]


def cell(sheet, row, col):
    return sheet.crop((col * CELL_W, row * CELL_H, (col + 1) * CELL_W, (row + 1) * CELL_H))


def gif(sheet, path, seconds=6, step=60):
    """An animated GIF of six states side by side, each with Orca's real timings."""
    sheet = sheet.convert("RGBA")
    width, height = 144, 156  # each state at 3/4 size
    frames = []
    for t in range(0, seconds * 1000, step):
        im = Image.new("RGBA", (len(STATES) * width, height + 28), BACKGROUND)
        draw = ImageDraw.Draw(im)
        for i, (label, row, durations) in enumerate(STATES):
            elapsed, k = t % sum(durations), 0
            while elapsed >= durations[k]:
                elapsed -= durations[k]
                k += 1
            im.alpha_composite(cell(sheet, row, k).resize((width, height), Image.NEAREST), (i * width, 4))
            draw.text((i * width + width // 2 - len(label) * 3, height + 10), label, fill=(60, 60, 70, 255))
        frames.append(im.convert("RGB"))
    # One palette for all frames, so colours don't flicker from one frame to the next.
    strip = Image.new("RGB", (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames):
        strip.paste(f, (0, i * frames[0].height))
    palette = strip.quantize(colors=160, method=Image.MEDIANCUT)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=step, loop=0)


def overview(sheet, path):
    """The whole sheet at half size, on a light background."""
    bg = Image.new("RGBA", sheet.size, BACKGROUND)
    bg.alpha_composite(sheet.convert("RGBA"))
    bg.convert("RGB").resize((sheet.width // 2, sheet.height // 2), Image.NEAREST).save(path)


def zoom(sheet, cells, path, scale=1.5):
    """Chosen cells side by side, enlarged: zoom(sheet, [(row, col), …], "out/faces.png")."""
    w, h = int(CELL_W * scale), int(CELL_H * scale)
    out = Image.new("RGBA", (w * len(cells), h), BACKGROUND)
    for i, (r, c) in enumerate(cells):
        out.alpha_composite(cell(sheet.convert("RGBA"), r, c).resize((w, h), Image.NEAREST), (i * w, 0))
    out.convert("RGB").save(path)
