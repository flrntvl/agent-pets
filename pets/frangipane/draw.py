# Frangipane, a little mouse who digs through a galette des rois, looking for the charm hidden inside.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py frangipane
import math

from drawing import TRANSPARENT, WHITE, Frame, Layer, fx

FUR = (164, 160, 186, 255)
FUR_D = (120, 114, 146, 255)
FUR_L = (196, 194, 214, 255)
CREAM = (250, 240, 228, 255)
PINK = (244, 164, 172, 255)
PINK_D = (206, 116, 132, 255)
FACE = (38, 32, 48, 255)
BLUSH = (246, 150, 160, 255)
MOUTH = (190, 66, 84, 255)
TEAR = (120, 200, 246, 255)
SCARF = (48, 120, 190, 255)
SCARF_D = (32, 84, 146, 255)
CRUST = (232, 164, 70, 255)
CRUST_D = (178, 108, 40, 255)
CRUST_L = (252, 208, 118, 255)
ALMOND = (255, 236, 176, 255)  # the almond cream inside
ALMOND_D = (232, 200, 128, 255)
GOLD = (250, 200, 62, 255)
GOLD_D = (200, 140, 34, 255)
GOLD_L = (255, 236, 150, 255)
RUBY = (222, 54, 84, 255)
CHINA = (250, 250, 252, 255)
CHINA_B = (70, 130, 214, 255)


def face(L, x, y, expr, dx, chew):
    """Eyes, nose, mouth, whiskers. expr: open, blink, happy, wide, plead, hush (plead, eyes shut), x, sad."""
    for s in (-1, 1):
        ex = x + s * 5 + dx
        if expr == "open":
            L.rect(ex - 1, y - 2, ex + 1, y + 2, FACE)
            L.rect(ex - 1, y - 1, ex - 1, y, WHITE)
        elif expr in ("blink", "hush"):
            L.rect(ex - 1, y + 1, ex + 1, y + 1, FACE)
        elif expr == "happy":
            L.rect(ex - 1, y - 1, ex + 1, y - 1, FACE)
            L.rect(ex - 2, y, ex - 2, y + 1, FACE)
            L.rect(ex + 2, y, ex + 2, y + 1, FACE)
        elif expr in ("wide", "plead"):
            L.rect(ex - 1, y - 3, ex + 1, y + 2, FACE)
            L.rect(ex - 2, y - 2, ex + 2, y + 1, FACE)
            L.rect(ex - 1, y - 2, ex, y - 1, WHITE)
            if expr == "plead":
                L.px(ex + 1, y + 1, WHITE)
        elif expr == "x":
            for ox, oy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
                L.px(ex + ox, y + oy, FACE)
        elif expr == "sad":
            L.rect(ex - 1, y, ex + 1, y + 2, FACE)
            L.px(ex - s, y - 1, FACE)
        L.rect(x + s * 8 - (s > 0), y + 4, x + s * 8 + (s < 0), y + 4, BLUSH)
        for oy, length in ((3, 3), (5, 2)):  # whiskers
            L.line(x + s * 10, y + oy, x + s * (10 + length), y + oy - (oy < 4), FUR_D)
    L.rect(x - 1, y + 2, x + 1, y + 2, PINK_D)
    L.px(x, y + 3, PINK_D)
    if chew is not None:  # cheeks full
        L.rect(x - 1, y + 5 + chew, x + 1, y + 5 + chew, FACE)
        L.px(x - 2, y + 5, FACE)
        L.px(x + 2, y + 5, FACE)
    elif expr in ("open", "blink", "happy"):
        L.px(x - 2, y + 4, FACE)
        L.px(x + 2, y + 4, FACE)
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
        if expr == "happy":
            L.rect(x - 2, y + 5, x + 2, y + 6, FACE)
            L.rect(x - 1, y + 7, x + 1, y + 7, FACE)
            L.rect(x - 1, y + 6, x + 1, y + 6, MOUTH)
            L.px(x, y + 5, WHITE)  # front teeth
    elif expr == "wide":
        L.rect(x - 1, y + 5, x + 1, y + 6, FACE)
    elif expr in ("plead", "hush"):
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
    else:
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
        L.px(x - 2, y + 6, FACE)
        L.px(x + 2, y + 6, FACE)


def galette(cut=None):
    """The galette on the ground. cut: "bite" (a hole dug from the back) or "slice" (one part missing)."""
    L = Layer()
    cx, top, bottom = 24, 40, 44
    for y in range(bottom, top - 1, -1):
        L.ell(cx, y, 20, 4.6, CRUST_D if y == bottom else ALMOND if y == bottom - 2 else CRUST)
    L.ell(cx, top, 20, 4.6, CRUST_D)
    L.ell(cx, top, 19, 4, CRUST)
    top_face = L.img.load()
    for y in range(top - 4, top + 5):  # the scored pattern, a lattice of curved lines
        for x in range(4, 45):
            inside = ((x - cx) / 18) ** 2 + ((y - top) / 3.6) ** 2 <= 1
            if inside and ((x - cx) + (y - top) * 2) % 7 == 0:
                top_face[x, y] = CRUST_D
            elif inside and ((x - cx) + (y - top) * 2) % 7 in (1, 2) and y < top + 1:
                top_face[x, y] = CRUST_L
    if cut == "bite":
        L.ell(cx, top - 3, 12, 4, ALMOND_D)
        L.ell(cx, top - 3.6, 11, 3.4, TRANSPARENT)
        for x, y in ((14, 39), (19, 40), (24, 41), (29, 40), (34, 39)):  # tooth marks
            L.px(x, y, ALMOND)
        L.rect(12, 34, 36, 37, TRANSPARENT)
    elif cut == "slice":
        L.poly([(24, 40), (31, 50), (46, 50), (46, 43)], TRANSPARENT)
        for x in range(24, 43):  # the inside of the cut, facing us
            y = 40 + round((x - 24) * 2 / 19)
            for oy, c in enumerate((CRUST_D, ALMOND, ALMOND, ALMOND_D, CRUST_D)):
                if x - 24 >= oy * 0.7:
                    L.px(x, y + oy, c)
    return L.outlined()


def slice_(x, y):
    """A slice of galette, its point on the left and its golden rim on the right, centred on (x, y)."""
    L = Layer()
    for i in range(13):  # from the point to the rim
        half = i * 4 / 12
        top, bottom = round(y - half), round(y + half * 0.5)
        L.rect(x - 6 + i, top, x - 6 + i, bottom, CRUST)
        L.rect(x - 6 + i, bottom + 1, x - 6 + i, bottom + 1, ALMOND)
        L.rect(x - 6 + i, bottom + 2, x - 6 + i, bottom + 2, CRUST_D)
        if i in (4, 7, 10):
            L.line(x - 6 + i, top, x - 7 + i, bottom, CRUST_D)
        elif i in (5, 8):
            L.px(x - 6 + i, top + 1, CRUST_L)
    L.rect(x + 6, y - 4, x + 6, y + 2, CRUST_D)
    L.rect(x + 5, y - 3, x + 5, y + 1, CRUST_L)
    return L.outlined()


def crown(x, y, tilt):
    """A golden crown a little too big for her, its base centred on (x, y)."""
    L = Layer()
    for ox in range(-8, 9):
        lift = round(ox * tilt / 8)
        height = (6, 4, 3, 2, 3, 4, 3, 2, 3)[abs(ox)] if abs(ox) < 8 else 6
        L.rect(x + ox, y - height - lift, x + ox, y - lift, GOLD if ox < 5 else GOLD_D)
        L.px(x + ox, y - lift, GOLD_D)
        if ox in (-8, -4, 0, 4, 8):
            peak = 7 if ox in (-8, 0, 8) else 5
            L.rect(x + ox, y - peak - lift, x + ox, y - lift - 1, GOLD_L if ox < 0 else GOLD)
            L.px(x + ox, y - peak - lift, RUBY)
    for ox in (-5, 0, 5):
        L.px(x + ox, y - 2 - round(ox * tilt / 8), RUBY if ox == 0 else CHINA_B)
    return L.outlined()


def charm(x, y):
    """The charm hidden in the galette: a tiny china duck."""
    L = Layer()
    for oy, row in enumerate(("...ww..", "...wko.", "w..ww..", "wwwbww.", ".wbbww.", "..www..")):
        for ox, c in enumerate(row):
            if c != ".":
                L.px(x - 3 + ox, y - 3 + oy, {"w": CHINA, "b": CHINA_B, "k": FACE, "o": CRUST}[c])
    return L.outlined()


def crumbs(points):
    L = Layer()
    for i, (x, y) in enumerate(points):
        L.px(x, y, CRUST if i % 2 else CRUST_D)
        L.px(x + 1, y, CRUST_L if i % 2 else CRUST)
    return L.img


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    ground = 48 + dy
    by = 38 + dy + p.get("crouch", 0)
    hx = cx + p.get("head_dx", 0)
    hy = 23 + dy + p.get("crouch", 0) + p.get("head_dy", 0)

    # --- crumbs left behind, tail
    F.put(crumbs(p.get("trail", [])))
    sway = p.get("tail", 0)
    L = Layer()
    pts = [(cx - 5, by + 6), (cx - 12, by + 5), (cx - 17, by), (cx - 18 + sway, by - 6), (cx - 16 + sway * 2, by - 10)]
    for a, b in zip(pts, pts[1:]):
        L.line(*a, *b, PINK_D if a == pts[0] else PINK, width=2)
    F.put(L.outlined())

    # --- feet (only without the galette, which hides them) and body
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0)) if not p.get("galette", True) else ()):
        x, foot = cx + s * 4, ground - lift
        L.rect(x - 2 - (s < 0), foot - 2, x + 2 + (s > 0), foot - 1, PINK)
        L.rect(x - 2 - (s < 0), foot - 1, x + 2 + (s > 0), foot - 1, PINK_D)
    F.put(L.outlined())
    L = Layer()
    squash = p.get("crouch", 0) / 2
    L.ell(cx, by - squash, 8, 7.9 - squash, FUR_D)
    L.ell(cx - 0.6, by - squash - 0.6, 7.4, 7.4 - squash, FUR)
    L.ell(cx, by + 1, 4.6, 5.6, CREAM)
    F.put(L.outlined())
    L = Layer()
    L.rect(cx - 6, by - 6, cx + 6, by - 5, SCARF)
    L.poly([(cx - 4, by - 4), (cx + 4, by - 4), (cx, by)], SCARF)
    L.line(cx + 4, by - 4, cx, by, SCARF_D)
    F.put(L.outlined())

    # --- ears, then head
    L = Layer()
    droop = p.get("ears", 0)
    for s in (-1, 1):
        ex, ey = hx + s * (11 + droop / 2), hy - 8 + droop * 1.5
        L.disc(ex, ey, 6, FUR if s < 0 else FUR_D)
        L.disc(ex + s * 0.4, ey + 0.6, 4, PINK)
        L.disc(ex + s * 0.4 + 1, ey + 1.6, 2.4, PINK_D if s > 0 else PINK)
    F.put(L.outlined())
    chew = p.get("chew")
    L = Layer()
    wide = 12.6 if chew is not None else 11.4
    L.ell(hx, hy, 11.4, 8.9, FUR_D)
    if chew is not None or p.get("swollen"):
        for s in (-1, 1) if chew is not None else (1,):
            L.disc(hx + s * (wide - 4.4), hy + 3.4, 4.6, FUR)
    L.ell(hx - 0.4, hy - 0.5, 11, 8.5, FUR)
    L.ell(hx - 2, hy - 6, 5, 1.8, FUR_L)
    L.ell(hx, hy + 5, 6, 3.6, CREAM)
    face(L, hx, hy, p.get("eyes", "open"), p.get("eye_dx", 0), chew)
    if p.get("tear") is not None:
        L.rect(hx - 6, hy + 4 + p["tear"], hx - 5, hy + 5 + p["tear"], TEAR)
    F.put(L.outlined())
    if p.get("crown") is not None:
        F.put(crown(hx, hy - 5, p["crown"]))

    # --- galette, in front of her; it stays on the ground when she jumps
    if p.get("galette", True):
        F.put(galette(p.get("cut")))

    # --- arms: hand positions relative to the body, slice or charm in the right hand
    arms = p.get("arms", ((-8, -2), (8, -2)))
    L = Layer()
    for s, hand in zip((-1, 1), arms):
        if hand is None:
            continue
        x, y = round(cx + hand[0]), round(by + hand[1])
        if abs(hand[0]) > 8:  # stretched out
            L.line(cx + s * 7, by - 3, x, y, FUR if s < 0 else FUR_D, width=2)
        L.disc(x, y, 1.5, PINK)
    arm_img = L.outlined()
    hold = p.get("hold")
    if hold:
        x, y = round(cx + arms[1][0]), round(by + arms[1][1])
        F.put(slice_(x + 4, y - 4) if hold == "slice" else charm(x, y - 5))
    F.put(arm_img)

    F.put(crumbs(p.get("crumbs", [])))
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy - 2))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(),
        dict(crouch=1, tail=1),
        dict(crouch=1, tail=1),
        dict(eyes="blink"),
        dict(tail=-1),
        dict(tail=-1, eye_dx=1),
    ]


def scurry(i):
    """She runs away with a slice, dropping crumbs."""
    lift = [(0, 3), (0, 2), (0, 0), (2, 0), (3, 0), (2, 0), (0, 0), (0, 2)][i]
    trail = [(2 + (k * 6 - i * 3) % 24, 47 - (k * 6 - i * 3) % 24 // 6 - k % 2) for k in range(4)]
    return dict(galette=False, dx=-1, lift=lift, dy=-1 if i % 4 in (1, 3) else 0, head_dx=1, eye_dx=1,
                eyes="happy" if i >= 4 else "open", tail=[0, 1, 1, 0, 0, -1, -1, 0][i], hold="slice",
                arms=((-9, [3, 2, 0, -2, -3, -2, 0, 2][i]), (12, [-1, -1, 0, 0, -1, -1, 0, 0][i])), trail=trail)


def run_right():
    return [scurry(i) for i in range(8)]


def run_left():
    return [dict(scurry(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(eyes="happy", arms=((-8, -2), (17, -10))),
        dict(eyes="happy", arms=((-8, -2), (19, -13)), tail=1),
        dict(eyes="happy", arms=((-8, -2), (17, -10)), tail=1),
        dict(eyes="happy", arms=((-8, -2), (19, -13))),
    ]


def jumping():
    """Startled, she jumps behind her galette."""
    return [
        dict(crouch=3, eyes="wide", ears=1),
        dict(dy=-3, eyes="wide", arms=((-14, -6), (14, -6))),
        dict(dy=-5, eyes="wide", arms=((-15, -8), (15, -8)), tail=1),
        dict(dy=-2, eyes="happy", arms=((-14, -5), (14, -5)), tail=1),
        dict(crouch=2, eyes="happy"),
    ]


def failed():
    """Crack! She bites on the charm and hurts a tooth."""
    ouch = dict(cut="bite", swollen=True, arms=((-8, -2), (10, -9)))
    return [
        dict(cut="bite", head_dy=8, eyes="happy", arms=(None, None)),
        dict(cut="bite", head_dy=7, eyes="wide", arms=(None, None), fx=[("impact", 41, 31), ("impact", 7, 31)]),
        dict(ouch, eyes="x", head_dx=-1, fx=[("stars", 0)]),
        dict(ouch, eyes="x", head_dx=1, fx=[("stars", 1)]),
        dict(ouch, eyes="sad", ears=1, crouch=1, tear=0),
        dict(ouch, eyes="sad", ears=2, crouch=2, tear=1),
        dict(ouch, eyes="sad", ears=2, crouch=2, tear=2),
        dict(ouch, eyes="sad", ears=2, crouch=2, tear=0),
    ]


def waiting():
    """She holds out a slice: would you like some?"""
    return [
        dict(eyes="plead" if i != 4 else "hush", cut="slice", hold="slice", head_dx=1 if i in (1, 2, 3) else 0,
             arms=((-8, -2), (11 if i in (1, 2, 3) else 10, -5 if i in (2, 3) else -4)), tail=[0, 1, 1, 0, -1, -1][i])
        for i in range(6)
    ]


def running_work():
    """She digs into the galette, crumbs flying, and comes up with her cheeks full."""
    dig = dict(cut="bite", arms=((-13, 0), (13, 0)))
    up = dict(cut="bite", arms=((-8, -4), (8, -4)))
    return [
        dict(dig, head_dy=7, eyes="happy", tail=1, crumbs=[(10, 30), (37, 29), (7, 34), (41, 34)]),
        dict(dig, head_dy=9, eyes="happy", tail=2, crumbs=[(8, 25), (39, 24), (5, 31), (43, 30), (12, 33), (35, 33)]),
        dict(dig, head_dy=7, eyes="happy", tail=1, crumbs=[(6, 27), (41, 27), (9, 33), (38, 32), (4, 35), (44, 35)]),
        dict(up, chew=0, crumbs=[(6, 34), (42, 34)]),
        dict(up, chew=1, crouch=1, eyes="blink"),
        dict(up, chew=0, eye_dx=1),
    ]


def review():
    """Found it! The charm is hers, and so is the crown."""
    poses = []
    for i in range(6):
        up = i % 2 == 1
        stars = [(44, 20 if up else 22, False)] + [
            [(4, 26, True)], [(4, 26, False), (8, 5, False)], [(9, 5, True)], [(9, 5, False), (39, 4, False)],
            [(39, 4, True)], [(39, 4, False), (4, 26, False)]][i]
        poses.append(dict(cut="bite", crown=1 if up else -1, eyes="happy", dy=-1 if up else 0, tail=1 if up else -1, hold="charm",
                          arms=((-8, -2 + up), (17, -6 if up else -4)), fx=[("stars_burst", stars)]))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
