"""Visual effects shared by the pets: speech bubble, hearts, sparks, smoke, fireworks…

A pose lists its effects as tuples, e.g. `fx=[("heart", 38, 5), ("zzz", 1)]`, and the pet's
render() draws them on top with `frame.put(fx(pose["fx"], hcx, hcy))`, where (hcx, hcy) is
the centre of the head: some effects are placed relative to it.

Effects and their arguments:
- ("bubble", n): speech bubble above the head, with n dots
- ("heart", x, y), ("note", x, y): a small heart, a music note
- ("bug", x, y, flap): a flying bug, wings up or down
- ("spark", [(x, y), …]): yellow sparks
- ("stars", phase): three stars circling the head
- ("cloud", dy): a rain cloud above the head
- ("sweat", dy): a sweat drop next to the head
- ("zzz", step): a "z" rising from the head
- ("speed", [(x, y, length), …]): horizontal speed lines
- ("dust", [(x, y), …]): dust puffs
- ("impact", x, y): a small star-shaped impact
- ("burst", x, y, r, colour): one firework of radius r
- ("confetti", [(x, y), …]): confetti in five colours
- ("smoke", [(x, y, r), …]): smoke puffs
- ("steam", x, y, phase): three rising wisps of steam
- ("wbubbles", [(x, y, r), …]): water bubbles, hollow when r > 1
- ("stars_burst", [(x, y, big), …]): four-pointed stars
- ("glyphs", [(x, y, g), …], colour): code symbols, g in "<", ">", "/", "{"
"""

import math

from PIL import Image

from .canvas import H, W, Layer
from .colors import (BUG, BUG_L, BUG_WING, CLOUD, CONFETTI, GOLD, HEART, OUTLINE, RAIN, SMOKE, SPEED,
                     TRANSPARENT, WARM_WHITE, WATER, WATER_L, WHITE, YELLOW)

# Effects drawn on one outlined layer, under the others.
HEAD_EFFECTS = ("bubble", "heart", "bug", "spark", "stars", "cloud", "sweat", "zzz", "note")
# Effects that stay without outline, unless they share their layer with one that has it.
UNOUTLINED = ("speed", "glyphs", "steam", "wbubbles", "burst", "confetti")
OTHER_EFFECTS = ("speed", "dust", "impact", "burst", "confetti", "smoke", "steam", "wbubbles", "stars_burst", "glyphs")

GLYPHS = {
    "<": [(2, 0), (1, 1), (0, 2), (1, 3), (2, 4)],
    ">": [(0, 0), (1, 1), (2, 2), (1, 3), (0, 4)],
    "/": [(2, 0), (2, 1), (1, 2), (0, 3), (0, 4)],
    "{": [(1, 0), (2, 0), (1, 1), (0, 2), (1, 3), (1, 4), (2, 4)],
}


def star(layer, x, y, c=YELLOW, big=False):
    """A four-pointed star; a big one has a white centre and longer gold points."""
    layer.px(x, y, WHITE if big else c)
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        layer.px(x + ox, y + oy, c)
    if big:
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            layer.px(x + ox, y + oy, GOLD)


def fx(effects, hcx, hcy):
    """Draw a pose's effects on a transparent canvas-sized image. (hcx, hcy): centre of the head."""
    unknown = [e[0] for e in effects if e[0] not in HEAD_EFFECTS + OTHER_EFFECTS]
    if unknown:
        raise ValueError(f"unknown effect(s): {', '.join(unknown)}")
    head = [e for e in effects if e[0] in HEAD_EFFECTS]
    other = [e for e in effects if e not in head]
    out = Image.new("RGBA", (W, H), TRANSPARENT)
    if head:
        out = Image.alpha_composite(out, _head_effects(head, hcx, hcy))
    layer = _other_effects(other)
    outline = any(e[0] not in UNOUTLINED for e in other)
    return Image.alpha_composite(out, layer.outlined() if outline else layer.img)


def _head_effects(effects, hcx, hcy):
    L = Layer()
    top = hcy - 12
    for e in effects:
        k = e[0]
        if k == "bubble":
            bx, by = hcx + 12, top - 4
            L.rect(bx, by, bx + 9, by + 5, WARM_WHITE)
            L.px(bx + 1, by + 6, WARM_WHITE)
            L.px(bx, by + 7, WARM_WHITE)
            for i in range(e[1]):
                L.rect(bx + 1 + i * 3, by + 2, bx + 2 + i * 3, by + 3, OUTLINE)
        elif k == "heart":
            x, y = e[1], e[2]
            for (ox, oy) in [(0, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (1, 3)]:
                L.px(x + ox, y + oy, HEART)
        elif k == "bug":
            x, y, flap = e[1], e[2], e[3]
            L.ell(x, y, 1.8, 1.3, BUG)
            L.px(x - 1, y - 1, BUG_L)
            L.px(x + 2, y, OUTLINE)
            if flap:
                L.px(x - 1, y - 2, BUG_WING)
                L.px(x + 1, y - 2, BUG_WING)
                L.px(x, y - 3, BUG_WING)
            else:
                L.px(x - 2, y - 1, BUG_WING)
                L.px(x + 2, y - 2, BUG_WING)
        elif k == "spark":
            for (x, y) in e[1]:
                L.px(x, y, YELLOW)
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    L.px(x + ox, y + oy, GOLD)
        elif k == "stars":
            phase = e[1]
            for i in range(3):
                a = phase + i * 2 * math.pi / 3
                x = hcx + math.cos(a) * 9
                y = top + 2 + math.sin(a) * 2
                L.px(x, y, YELLOW)
                L.px(x + 1, y, YELLOW)
        elif k == "cloud":
            x, y = hcx, top - 4 + e[1]
            for ox, r in ((-4, 2.5), (0, 3.2), (4, 2.5)):
                L.disc(x + ox, y, r, CLOUD)
            L.px(x - 2, y + 4, RAIN)
            L.px(x + 2, y + 5, RAIN)
        elif k == "sweat":
            x, y = hcx + 11, hcy - 6 + e[1]
            L.px(x, y, RAIN)
            L.rect(x - 1, y + 1, x + 1, y + 2, RAIN)
        elif k == "zzz":
            x, y = hcx + 9 + e[1], top - e[1]
            for (ox, oy) in [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)]:
                L.px(x + ox, y + oy, WARM_WHITE)
        elif k == "note":
            x, y = e[1], e[2]
            L.rect(x + 1, y, x + 1, y + 3, WARM_WHITE)
            L.px(x + 2, y, WARM_WHITE)
            L.ell(x, y + 4, 1.2, 1, WARM_WHITE)
    return L.outlined()


def _other_effects(effects):
    L = Layer()
    for e in effects:
        k = e[0]
        if k == "speed":
            for (x, y, length) in e[1]:
                L.rect(x, y, x + length, y, SPEED)
        elif k == "dust":
            for (x, y) in e[1]:
                L.disc(x, y, 1.2, SPEED)
        elif k == "impact":
            x, y = e[1], e[2]
            for angle in range(0, 360, 45):
                a = math.radians(angle)
                L.line(x + math.cos(a) * 2, y + math.sin(a) * 2, x + math.cos(a) * 4, y + math.sin(a) * 4, YELLOW)
            L.px(x, y, WHITE)
        elif k == "burst":
            x, y, r, c = e[1], e[2], e[3], e[4]
            for i in range(8):
                a = i * math.pi / 4
                px_, py_ = x + math.cos(a) * r, y + math.sin(a) * r
                L.px(px_, py_, c)
                L.px(px_ + (1 if math.cos(a) > 0.3 else -1 if math.cos(a) < -0.3 else 0), py_, c)
                if r > 2:
                    L.px(x + math.cos(a) * (r - 2), y + math.sin(a) * (r - 2), WHITE)
            if r <= 2:
                L.px(x, y, WHITE)
        elif k == "confetti":
            for i, (x, y) in enumerate(e[1]):
                c = CONFETTI[i % len(CONFETTI)]
                L.px(x, y, c)
                L.px(x + (i % 2), y + 1 - (i % 2), c)
        elif k == "smoke":
            for (x, y, r) in e[1]:
                L.disc(x, y, r, SMOKE)
                L.px(x - r / 2, y - r / 2, WHITE)
        elif k == "steam":
            phase = e[3]
            for i in range(3):
                x = e[1] + i * 2 - 2
                for j in range(3):
                    yy = e[2] - j * 2 - ((phase + i) % 2)
                    L.px(x + ((j + i + phase) % 2), yy, WHITE)
        elif k == "wbubbles":
            for (x, y, r) in e[1]:
                if r <= 1:
                    L.px(x, y, WATER)
                else:
                    L.disc(x, y, r, WATER)
                    L.disc(x, y, r - 1, TRANSPARENT)
                    L.px(x - 1, y - 1, WATER_L)
        elif k == "stars_burst":
            for (x, y, big) in e[1]:
                star(L, x, y, big=big)
        elif k == "glyphs":
            c = e[2]
            for (x, y, g) in e[1]:
                for ox, oy in GLYPHS[g]:
                    L.px(x + ox, y + oy, c)
    return L
