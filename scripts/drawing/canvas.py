"""The drawing surface of a pet: a small RGBA canvas, drawn layer by layer.

A frame is drawn on a 48 x 52 px canvas, then scaled x4 with nearest-neighbour into a
192 x 208 px cell of the sprite sheet. Each body part (wings, tail, body, head…) goes on its
own Layer, gets a 1 px outline, and the layers are composited back to front on a Frame.
"""

from PIL import Image, ImageChops, ImageDraw

from .colors import OUTLINE, TRANSPARENT

W, H = 48, 52  # canvas of one frame, in pixels
SCALE = 4
CELL_W, CELL_H = W * SCALE, H * SCALE  # 192 x 208, one cell of the sheet
COLS, ROWS = 8, 9  # cells per row, rows (one animation per row)


class Layer:
    """A transparent W x H image with a few drawing primitives. Coordinates are canvas pixels."""

    def __init__(self):
        self.img = Image.new("RGBA", (W, H), TRANSPARENT)
        self.d = ImageDraw.Draw(self.img)

    def px(self, x, y, c):
        """One pixel, rounded to the nearest one; ignored outside the canvas."""
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            self.img.putpixel((x, y), c)

    def rect(self, x0, y0, x1, y1, c):
        """A filled rectangle, both corners included."""
        if x1 >= x0 and y1 >= y0:
            self.d.rectangle([x0, y0, x1, y1], fill=c)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c)

    def ell(self, cx, cy, rx, ry, c):
        """A filled ellipse centred on (cx, cy), with radii rx and ry."""
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / max(rx, 0.1)) ** 2 + ((y - cy) / max(ry, 0.1)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def disc(self, cx, cy, r, c):
        """A filled circle, slightly rounder than ell() at small sizes."""
        self.ell(cx, cy, r + 0.3, r + 0.3, c)

    def line(self, x0, y0, x1, y1, c, width=1):
        self.d.line([x0, y0, x1, y1], fill=c, width=width)

    def outlined(self, color=OUTLINE):
        """A copy of the layer with a 1 px outline: every transparent pixel next to a drawn one
        (above, below, left or right) takes the outline colour."""
        solid = self.img.getchannel("A").point(lambda a: 255 if a else 0)
        around = Image.new("L", (W, H), 0)
        for offset in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            shifted = Image.new("L", (W, H), 0)
            shifted.paste(solid, offset)
            around = ImageChops.lighter(around, shifted)
        ring = ImageChops.subtract(around, solid)
        out = self.img.copy()
        out.paste(color, mask=ring)
        return out


class Frame:
    """One frame of an animation: layers composited back to front."""

    def __init__(self):
        self.img = Image.new("RGBA", (W, H), TRANSPARENT)

    def put(self, img):
        self.img = Image.alpha_composite(self.img, img)


def recolor_rows(layer, y0, y1, color, only=None):
    """Repaint the drawn pixels of a layer between rows y0 and y1 (included), or only those of
    colour `only`. Handy for shading the bottom of a shape."""
    pixels = layer.img.load()
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(W):
            r, g, b, a = pixels[x, y]
            if a and (only is None or (r, g, b) == tuple(only[:3])):
                pixels[x, y] = color
