# Hulotte, a small witch owl who stirs a cauldron of code.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py hulotte
from drawing import GOLD, INK, WHITE, YELLOW, Frame, Layer, fx

BROWN = (150, 108, 76, 255)
BROWN_D = (106, 72, 50, 255)
BROWN_L = (184, 142, 102, 255)
CREAM = (238, 218, 176, 255)
CREAM_D = (204, 176, 128, 255)
FACE = (226, 200, 156, 255)
IRIS = (250, 192, 60, 255)
PUPIL = (28, 20, 20, 255)
BEAK = (240, 150, 60, 255)
BEAK_IN = (150, 60, 40, 255)
FOOT = (234, 150, 70, 255)
HAT = (104, 66, 168, 255)
HAT_D = (72, 42, 124, 255)
HAT_L = (140, 102, 206, 255)
POT = (54, 54, 66, 255)
POT_L = (92, 92, 110, 255)
POTION = (120, 232, 130, 255)
POTION_D = (70, 180, 90, 255)
WOOD = (150, 100, 60, 255)
PAGE = (248, 244, 230, 255)
PAGE_D = (210, 200, 180, 255)
BOOK = (160, 50, 60, 255)
SOOT = (80, 76, 80, 255)
FACE_LINE = INK  # eye rims, closed eyes


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 35 + dy + crouch
    hcx = cx + p.get("head_dx", 0)
    hcy = by - 4 + p.get("head_dy", 0)

    # --- wings: tip positions relative to the body (behind the body unless wings_front)
    wings = p.get("wings", ((-12, 4), (12, 4)))
    WL = Layer()
    for s, (ox, oy) in zip((-1, 1), wings):
        top = (cx + s * 9, by - 4)
        bot = (cx + s * 8, by + 6)
        tip = (cx + ox, by + oy)
        WL.poly([top, tip, bot], BROWN_D)
        WL.line(top[0], top[1] + 2, tip[0], tip[1], BROWN)
        WL.px(tip[0] - s, tip[1] - 1, BROWN_L)
    wing_img = WL.outlined()
    if not p.get("wings_front"):
        F.put(wing_img)

    # --- feet (hidden when flying: tuck)
    L = Layer()
    if not p.get("tuck"):
        for s in (-1, 1):
            for k in (-1, 0, 1):
                L.px(cx + s * 4 + k, ground - 1, FOOT)
            L.px(cx + s * 4, ground - 2, FOOT)
    F.put(L.outlined())

    # --- egg-shaped body and head
    L = Layer()
    L.ell(cx, by, 12, 12.5, BROWN)
    L.ell(cx - 6, by + 3, 3, 6, BROWN_D)
    L.ell(cx, by + 5, 7, 6, CREAM)
    for (x, y) in ((cx - 3, by + 2), (cx + 2, by + 3), (cx - 1, by + 6), (cx + 4, by + 6), (cx - 4, by + 8), (cx + 1, by + 9)):
        L.px(x, y, CREAM_D)
        L.px(x + 1, y + 1, CREAM_D)
        L.px(x - 1, y + 1, CREAM_D)
    # facial disc
    L.disc(hcx - 4.5, hcy, 4.6, FACE)
    L.disc(hcx + 4.5, hcy, 4.6, FACE)
    # eyes: open, wide, wink, blink, happy, sad, x; eye_dx / eye_dy move the pupils
    eyes = p.get("eyes", "open")
    edx, edy = p.get("eye_dx", 0), p.get("eye_dy", 0)
    for s in (-1, 1):
        ex, ey = hcx + s * 4.5, hcy
        mode = eyes
        if eyes == "wink":
            mode = "blink" if s < 0 else "open"
        if mode in ("open", "wide"):
            L.disc(ex, ey, 3.2, FACE_LINE)
            L.disc(ex, ey, 2.4, IRIS)
            r = 1.3 if mode == "open" else 1.8
            L.disc(ex + edx, ey + edy, r, PUPIL)
            L.px(ex + edx - 1, ey + edy - 1, WHITE)
        elif mode == "blink":
            L.line(ex - 2, ey, ex + 2, ey, FACE_LINE)
            L.px(ex - 2, ey - 1, FACE_LINE)
            L.px(ex + 2, ey - 1, FACE_LINE)
        elif mode == "happy":
            L.px(ex - 2, ey + 1, FACE_LINE)
            L.px(ex - 1, ey, FACE_LINE)
            L.px(ex, ey - 1, FACE_LINE)
            L.px(ex + 1, ey, FACE_LINE)
            L.px(ex + 2, ey + 1, FACE_LINE)
        elif mode == "sad":
            L.disc(ex, ey, 3.2, FACE_LINE)
            L.disc(ex, ey, 2.4, IRIS)
            L.disc(ex + edx, ey + 1, 1.2, PUPIL)
            L.rect(ex - 3, ey - 3, ex + 3, ey - 1, FACE)  # drooping eyelid
            L.line(ex - 3, ey - 1, ex + 3, ey - 1, FACE_LINE)
        elif mode == "x":
            for ox, oy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
                L.px(ex + ox, ey + oy, FACE_LINE)
    # beak
    L.poly([(hcx - 1, hcy + 3), (hcx + 1, hcy + 3), (hcx, hcy + 6)], BEAK)
    if p.get("beak") == "open":
        L.px(hcx, hcy + 4, BEAK_IN)
    # soot after the explosion
    if p.get("soot"):
        for (x, y) in ((hcx - 7, hcy + 3), (hcx + 6, hcy - 3), (hcx + 8, hcy + 2), (hcx - 3, hcy - 4), (hcx + 2, hcy + 5)):
            L.px(x, y, SOOT)
            L.px(x + 1, y, SOOT)
    F.put(L.outlined())

    # --- witch hat
    L = Layer()
    tilt = p.get("hat_tilt", 0)
    hb = hcy - 9 + p.get("hat_dy", 0)
    hx = hcx + p.get("hat_dx", 0)
    L.ell(hx, hb, 12, 2.2, HAT)
    L.ell(hx, hb + 1, 11, 1.2, HAT_D)
    tip = (hx + 2 + tilt, hb - 12)
    L.poly([(hx - 6, hb - 1), (hx + 6, hb - 1), tip], HAT)
    L.poly([(hx + 2, hb - 1), (hx + 6, hb - 1), tip], HAT_D)
    L.line(hx - 4, hb - 3, tip[0] - 1, tip[1] + 2, HAT_L)
    L.poly([tip, (tip[0] + 4 + tilt, tip[1] + 2), (tip[0] + 1, tip[1] + 3)], HAT)  # folded tip
    L.rect(hx - 5, hb - 3, hx + 5, hb - 2, GOLD)
    L.px(hx, hb - 3, YELLOW)
    L.px(hx - 1, hb - 2, YELLOW)
    L.px(hx + 1, hb - 2, YELLOW)
    L.px(hx - 3, hb - 7, YELLOW)  # small embroidered star
    F.put(L.outlined())

    # --- props in front: cauldron or spell book
    prop = p.get("prop")
    if prop == "cauldron":
        L = Layer()
        L.ell(cx, ground - 4, 9, 4.5, POT)
        L.ell(cx - 4, ground - 5, 2.5, 1.6, POT_L)
        L.rect(cx - 10, ground - 9, cx + 10, ground - 8, POT_L)
        L.ell(cx, ground - 9, 8, 1.4, POTION)
        L.px(cx - 3, ground - 9, POTION_D)
        L.px(cx + 4, ground - 9, POTION_D)
        L.rect(cx - 8, ground - 1, cx - 6, ground - 1, POT)
        L.rect(cx + 6, ground - 1, cx + 8, ground - 1, POT)
        F.put(L.outlined())
    if prop == "book":
        L = Layer()
        bx, byy = cx, by + 2
        L.poly([(bx - 9, byy - 1), (bx, byy + 1), (bx + 9, byy - 1), (bx + 9, byy + 6), (bx, byy + 8), (bx - 9, byy + 6)], BOOK)
        L.poly([(bx - 8, byy - 2), (bx, byy), (bx, byy + 6), (bx - 8, byy + 4)], PAGE)
        L.poly([(bx + 8, byy - 2), (bx, byy), (bx, byy + 6), (bx + 8, byy + 4)], PAGE)
        for k in range(3):
            L.line(bx - 7, byy + k * 2 - 1, bx - 2, byy + k * 2 + 1, PAGE_D)
            L.line(bx + 2, byy + k * 2 + 1, bx + 7, byy + k * 2 - 1, PAGE_D)
        F.put(L.outlined())

    # --- spoon or wand held by the right wing: (kind, x0, y0, x1, y1) relative to the body
    tool = p.get("tool")
    if tool:
        kind, x0, y0, x1, y1 = tool
        L = Layer()
        L.line(cx + x0, by + y0, cx + x1, by + y1, WOOD, width=1 if kind == "wand" else 2)
        if kind == "wand":
            L.px(cx + x1, by + y1 - 1, YELLOW)
            L.px(cx + x1 - 1, by + y1, YELLOW)
            L.px(cx + x1 + 1, by + y1, YELLOW)
            L.px(cx + x1, by + y1 + 1, YELLOW)
            L.px(cx + x1, by + y1, WHITE)
        F.put(L.outlined())

    if p.get("wings_front"):
        F.put(wing_img)
    if p.get("fx"):
        F.put(fx(p["fx"], hcx, hcy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(hat_tilt=0),
        dict(hat_tilt=1, crouch=1),
        dict(hat_tilt=1, crouch=1, eyes="wink"),
        dict(hat_tilt=0, eyes="blink"),
        dict(hat_tilt=-1),
        dict(hat_tilt=0, eye_dx=1),
    ]


def fly(i):
    flap = [-10, -6, 0, 5, 0, -6, -10, -12][i]
    return dict(dy=-3 + (1 if flap > 0 else 0), tuck=True, wings=((-15, flap), (15, flap)), wings_front=True,
                eye_dx=1, hat_tilt=-2, hat_dx=-1,
                fx=[("speed", [(2, 24 + (i % 2), 4), (3, 33, 3), (2, 40 - (i % 2), 4)])])


def run_right():
    return [fly(i) for i in range(8)]


def run_left():
    return [dict(fly(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(wings=((-12, 4), (14, -10)), wings_front=True, eyes="happy", beak="open"),
        dict(wings=((-12, 4), (16, -6)), wings_front=True, eyes="happy", beak="open"),
        dict(wings=((-12, 4), (14, -10)), wings_front=True, eyes="happy", beak="open", fx=[("heart", 39, 10)]),
        dict(wings=((-12, 4), (16, -6)), wings_front=True, eyes="happy", beak="open", fx=[("heart", 40, 8)]),
    ]


def jumping():
    return [
        dict(crouch=2, wings=((-12, 6), (12, 6))),
        dict(dy=-4, tuck=True, eyes="wide", wings=((-15, -6), (15, -6)), wings_front=True, hat_dy=-1),
        dict(dy=-5, tuck=True, eyes="happy", wings=((-15, -9), (15, -9)), wings_front=True, hat_dy=-3, hat_tilt=2),
        dict(dy=-2, wings=((-14, -2), (14, -2)), wings_front=True, hat_dy=-1),
        dict(crouch=1, eyes="happy", fx=[("dust", [(14, 47), (34, 47)])]),
    ]


def failed():
    """The cauldron blows up in her face: soot, crooked hat, then a rain cloud."""
    boom = ("smoke", [(16, 18, 3), (24, 15, 3.5), (32, 18, 3), (20, 22, 2.5), (29, 22, 2.5)])
    dazed = dict(prop="cauldron", soot=True, hat_tilt=4, hat_dx=3, crouch=1)
    return [
        dict(prop="cauldron", eyes="wide", wings=((-12, 2), (12, 2)), fx=[("impact", 24, 34)]),
        dict(prop="cauldron", eyes="x", soot=True, hat_tilt=4, hat_dx=2, hat_dy=-2, fx=[boom]),
        dict(prop="cauldron", eyes="x", soot=True, hat_tilt=4, hat_dx=3, fx=[("smoke", [(14, 16, 2.5), (34, 15, 2.5), (24, 12, 2)])]),
        dict(dazed, eyes="sad", fx=[("stars", 0.0)]),
        dict(dazed, eyes="sad", fx=[("stars", 1.0)]),
        dict(dazed, eyes="sad", fx=[("cloud", 0)]),
        dict(dazed, eyes="blink", fx=[("cloud", 1)]),
        dict(dazed, eyes="sad", fx=[("cloud", 0)]),
    ]


def waiting():
    """She reads her spell book while waiting for your answer."""
    look = [(-1, 1), (0, 1), (1, 1), (-1, 1), (0, 1), (1, 1)]
    return [
        dict(prop="book", wings=((-10, 4), (10, 4)), wings_front=True, eye_dx=look[i][0], eye_dy=look[i][1],
             hat_tilt=(i % 2), fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """She stirs a cauldron of code."""
    stir = [(-4, 2), (0, 3), (5, 2), (4, 0), (0, -1), (-5, 0)]
    glyph_sets = [[(9, 30, "<")], [(9, 26, "<"), (36, 32, "/")], [(9, 22, "<"), (36, 28, "/"), (11, 34, ">")],
                  [(36, 24, "/"), (11, 30, ">")], [(11, 26, ">"), (37, 33, "{")], [(37, 29, "{"), (9, 33, "<")]]
    out = []
    for i in range(6):
        sx, sy = stir[i]
        out.append(dict(prop="cauldron", wings=((-12, 2), (11, 4)), wings_front=True,
                        tool=("spoon", 10, 3, sx, 5 + sy // 2), eye_dx=1 if sx > 0 else -1, eye_dy=1,
                        hat_tilt=(i % 2), fx=[("glyphs", glyph_sets[i], POTION),
                                              ("wbubbles", [(18 + i % 3, 34 - (i % 2), 1), (29, 33 - (i % 3), 1)])]))
    return out


def review():
    """Task done: a flick of the wand and a cloud of stars."""
    stars = [[], [(37, 12, False)], [(37, 11, True), (41, 17, False), (32, 8, False)],
             [(39, 9, False), (42, 15, True), (30, 6, True), (12, 13, False)],
             [(40, 7, True), (13, 10, True), (8, 17, False), (34, 5, False)], [(10, 11, False), (42, 11, False)]]
    out = []
    for i in range(6):
        up = i >= 1
        out.append(dict(eyes="happy" if up else "open", beak="open" if up else None,
                        wings=((-12, 4), (12, -9) if up else (12, 2)), wings_front=True,
                        tool=("wand", 12, -9 if up else 2, 16, -15 if up else -3), dy=-1 if i in (2, 4) else 0,
                        fx=[("stars_burst", stars[i])] if stars[i] else None))
    return out


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
