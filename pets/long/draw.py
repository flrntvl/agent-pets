# Long, a very long Chinese fire dragon who chases his flaming pearl and gets all tangled up.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py long
import math

from drawing import OUTLINE, WHITE, Frame, Layer, fx

RED = (216, 46, 50, 255)
RED_D = (158, 28, 44, 255)
RED_L = (242, 98, 78, 255)
GOLD = (250, 198, 66, 255)
GOLD_D = (204, 140, 38, 255)
GOLD_L = (255, 236, 154, 255)
FIRE = (244, 110, 34, 255)
FIRE_M = (255, 176, 52, 255)
FIRE_L = (255, 240, 150, 255)
FIRE_LINE = (146, 40, 26, 255)
FACE = (44, 22, 34, 255)
MOUTH = (120, 20, 40, 255)
PEARL = (232, 246, 255, 255)
PEARL_D = (150, 192, 226, 255)

# Where the body goes, from the neck to the tip of the tail, relative to the head.
REST = [(0, 7), (-5, 13), (-4, 20), (4, 22), (9, 17), (13, 13), (18, 15), (20, 10), (19, 4)]
CHEER = [(0, 7), (-5, 13), (-3, 20), (4, 22), (9, 17), (14, 16), (18, 18), (20, 13)]
KNOT = [(0, 7), (7, 11), (14, 15), (14, 22), (6, 22), (-3, 16), (-11, 13), (-14, 18), (-9, 23), (-1, 20), (7, 14), (15, 9), (19, 5)]


def flame(L, x, y, h, half, phase=0):
    """A flame rooted at (x, y): h px tall, `half` px on each side of its axis at its widest."""
    for i in range(h):
        t = i / max(1, h - 1)
        w = half * min(1, 0.6 + t * 2) * (1 - t) ** 0.7
        ox = math.sin(phase * 1.3 + i * 0.7) * t * 1.3
        for part, c in ((1, FIRE), (0.55, FIRE_M), (0.25, FIRE_L)):
            if part == 1 or w >= (1 if part > 0.5 else 1.6) and (part > 0.5 or t < 0.55):
                L.rect(round(x + ox - w * part), y - i, round(x + ox + w * part), y - i, c)


def curve(points):
    """A smooth line through the points (Catmull-Rom), sampled about every pixel."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for p0, p1, p2, p3 in zip(pts, pts[1:], pts[2:], pts[3:]):
        steps = max(2, int(math.dist(p1, p2)))
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [points[-1]]


def body(points, wave, phase, fire):
    """The body along a line, drawn from the tail so that the part nearest the head crosses over."""
    line = curve(points)
    n = len(line)
    joints = []
    for i, (x, y) in enumerate(line):
        (ax, ay), (bx, by) = line[max(0, i - 1)], line[min(n - 1, i + 1)]
        length = math.hypot(bx - ax, by - ay) or 1
        ux, uy = (by - ay) / length, (ax - bx) / length  # towards the belly
        t = i / n
        sway = wave * t * math.sin(i * 0.28 - phase * math.pi / 3)
        r = 3.6 if t < 0.5 else 3.6 - (t - 0.5) * 4.4
        joints.append((x + ux * sway, y + uy * sway, ux, uy, r))
    F = Frame()
    tail = Layer()
    tx, ty = joints[-1][:2]
    flame(tail, round(tx), round(ty) + 2, (0, 5, 9, 11)[fire], (0, 1.8, 2.8, 3.4)[fire], phase)
    F.put(tail.outlined(FIRE_LINE))
    L = Layer()
    for i in range(n - 1, -1, -1):
        x, y, ux, uy, r = joints[i]
        if i % 5 == 2 and i > 4:  # crest
            sx, sy = x - ux * (r + 0.7), y - uy * (r + 0.7)
            L.disc(sx, sy, 2.2, OUTLINE)
            L.disc(sx, sy, 1.2, FIRE_M)
        L.disc(x, y, r + 1, OUTLINE)
        for x, y, ux, uy, r in joints[i:i + 6]:
            L.disc(x, y, r, RED)
        for j, (x, y, ux, uy, r) in enumerate(joints[i:i + 11], i):  # as far as those discs reach
            if j % 4 < 2 and r > 1.6:  # scales
                L.px(x - ux * r * 0.45, y - uy * r * 0.45, RED_L)
            for k in (0.3, 0.6, 0.9):  # golden plates of the belly
                L.px(x + ux * r * k, y + uy * r * k, GOLD_D if j % 4 == 0 else GOLD)
    F.put(L.img)
    return F.img


def pearl(x, y, fire, phase, rays=False):
    """The flaming pearl. fire: 0 (none) to 3 (blazing)."""
    F = Frame()
    L = Layer()
    if rays:
        for k in range(12):
            a = (k + phase % 2 * 0.5) * math.pi / 6
            for r in (7, 8) if k % 2 else (7,):
                px, py = x + math.cos(a) * r, y + math.sin(a) * r
                if 1 <= round(px) <= 46 and 1 <= round(py) <= 50:
                    L.px(px, py, GOLD if r == 7 else FIRE)
        F.put(L.img)
        L = Layer()
    if fire:
        L.disc(x, y, 3.2, FIRE)
        flame(L, x, y + 1, (0, 6, 9, 10)[fire], 3.4, phase)
        F.put(L.outlined(FIRE_LINE))
    L = Layer()
    L.disc(x, y, 2, PEARL_D)
    L.disc(x - 0.4, y - 0.4, 1.5, PEARL)
    L.px(x - 1, y - 1, WHITE)
    F.put(L.img if fire else L.outlined())
    return F.img


def trail(points):
    """The streak of fire behind the pearl, from the nearest point to the furthest."""
    L = Layer()
    for i, (x, y) in enumerate(points):
        c = FIRE_M if i < len(points) * 2 / 3 else FIRE
        L.px(x, y, c)
        if i < len(points) / 2:
            L.px(x, y - 1, c)
    return L.img


def face(L, x, y, expr, dx):
    """Eyes, muzzle and mouth. expr: open, blink, happy, wide, plead, hush (plead, eyes shut), puff, sad."""
    L.ell(x, y + 5, 7.6, 3.9, RED_L)
    for s in (-1, 1):
        L.disc(x + s * 3, y + 3, 1.6, RED_L)
        L.px(x + s * 3, y + 3, RED_D)
        ex = x + s * 5 + dx
        ey = y - 2
        if expr == "open":
            L.rect(ex - 1, ey - 2, ex + 1, ey + 2, FACE)
            L.rect(ex - 2, ey - 1, ex + 2, ey + 1, FACE)
            L.rect(ex - 1, ey - 1, ex, ey, WHITE)
        elif expr in ("blink", "hush"):
            L.rect(ex - 2, ey + 1, ex + 2, ey + 1, FACE)
        elif expr == "happy":
            L.rect(ex - 1, ey - 1, ex + 1, ey - 1, FACE)
            L.rect(ex - 2, ey, ex - 2, ey + 1, FACE)
            L.rect(ex + 2, ey, ex + 2, ey + 1, FACE)
        elif expr in ("wide", "plead", "puff"):
            L.rect(ex - 1, ey - 3, ex + 1, ey + 2, FACE)
            L.rect(ex - 2, ey - 2, ex + 2, ey + 1, FACE)
            L.rect(ex - 1, ey - 2, ex, ey - 1, WHITE)
            if expr == "plead":
                L.px(ex + 1, ey + 1, WHITE)
        elif expr == "sad":
            L.rect(ex - 1, ey, ex + 1, ey + 2, FACE)
            L.px(ex - s, ey - 1, FACE)
        if expr not in ("wide", "plead", "puff"):  # golden eyebrows
            L.rect(ex - 1, ey - 4, ex + 1, ey - 4, GOLD)
            L.px(ex + s * 2, ey - 5 if expr != "sad" else ey - 3, GOLD)
    if expr in ("happy", "wide"):
        L.rect(x - 4, y + 6, x + 4, y + 6, FACE)
        L.rect(x - 3, y + 7, x + 3, y + 8, MOUTH)
        L.rect(x - 1, y + 8, x + 1, y + 8, RED_L)
        for s in (-1, 1):
            L.px(x + s * 3, y + 7, WHITE)
    elif expr == "puff":
        L.rect(x - 1, y + 6, x + 1, y + 7, FACE)
    elif expr in ("sad", "plead", "hush"):
        L.rect(x - 2, y + 6, x + 2, y + 6, FACE)
        L.px(x - 3, y + 7, FACE)
        L.px(x + 3, y + 7, FACE)
    else:
        L.px(x - 4, y + 5, FACE)
        L.rect(x - 3, y + 6, x + 3, y + 6, FACE)
        L.px(x + 4, y + 5, FACE)
        for s in (-1, 1):
            L.px(x + s * 3, y + 7, WHITE)


def render(p):
    F = Frame()
    dy = p.get("dy", 0)
    hx, hy = 20 + p.get("dx", 0) + p.get("head_dx", 0), 20 + dy + p.get("head_dy", 0)
    bx, by = 20 + p.get("dx", 0), 20 + dy
    fire = p.get("fire", 2)
    phase = p.get("phase", 0)

    gem = p.get("pearl")  # (x, y, fire[, rays]) on the canvas
    if gem and p.get("pearl_behind"):
        F.put(trail(p.get("trail", [])))
        F.put(pearl(*gem[:3], phase, *gem[3:]))

    # --- body
    points = [(bx + x, by + y) for x, y in p.get("path", REST)]
    points[0] = (hx, hy + 6)
    F.put(body(points, p.get("wave", 1.6), phase, fire))

    # --- front paws: positions relative to the head, None to hide one
    paws = p.get("paws", ((-8, 14), (6, 14)))
    L = Layer()
    for s, paw in zip((-1, 1), paws):
        if paw is None:
            continue
        x, y = hx + paw[0], hy + paw[1]
        L.line(hx + s * 2, hy + 12, x, y, RED if s < 0 else RED_D, width=3)
        L.disc(x, y, 1.5, RED if s < 0 else RED_D)
        up = -1 if paw[1] < 10 else 1
        for ox in (-2, 0, 2):
            L.px(x + ox, y + up * 2, GOLD)
    F.put(L.outlined())

    # --- mane of flames
    L = Layer()
    size = (0.55, 0.75, 1, 1.25)[fire]
    for s in (-1, 1):
        for k, (ox, oy, tx, ty) in enumerate(((7, -4, 13, -8), (8, 0, 15, -2), (7, 4, 14, 5))):
            flick = math.sin(phase * 1.6 + k * 2 + s) * (1 if fire else 0)
            ex, ey = hx + s * (ox + (tx - ox) * size), hy + oy + (ty - oy) * size + flick
            for part, c in ((3, FIRE if fire else RED_D), (1.5, FIRE_M if fire else RED_D)):
                mx, my = hx + s * ox, hy + oy
                L.poly([(mx, my - part), (mx + (ex - mx) * (0.6 + part * 0.133), my + (ey - my) * (0.6 + part * 0.133)), (mx, my + part)], c)
    F.put(L.outlined(FIRE_LINE))

    # --- antlers
    L = Layer()
    for s in (-1, 1):
        L.line(hx + s * 3, hy - 6, hx + s * 5, hy - 10, GOLD_D if s > 0 else GOLD, width=2)
        L.line(hx + s * 5, hy - 10, hx + s * 5, hy - 13, GOLD_D if s > 0 else GOLD, width=2)
        L.line(hx + s * 6, hy - 10, hx + s * 9, hy - 12, GOLD_D if s > 0 else GOLD)
    F.put(L.outlined())

    # --- head and whiskers
    L = Layer()
    wide = 1.4 if p.get("eyes") == "puff" else 0
    L.ell(hx, hy, 9.6, 7.9, RED_D)
    L.ell(hx - 0.4, hy - 0.5, 9.1, 7.4, RED)
    L.ell(hx, hy + 4, 8.6 + wide, 4.9, RED)
    L.ell(hx - 2, hy - 6, 3.4, 1.2, RED_L)
    face(L, hx, hy, p.get("eyes", "open"), p.get("eye_dx", 0))
    L.disc(hx, hy - 5, 1.1, GOLD)
    L.px(hx, hy - 6, GOLD_L)
    F.put(L.outlined())
    droop = p.get("droop", 0)
    L = Layer()
    for s in (-1, 1):
        for i in range(9):
            curl = math.sin(i * 0.55 + phase * 1.05) * 1.1
            y = hy + 5 - i * i * 0.07 * (1 - droop) + curl * i / 8 + droop * i * 0.7
            L.px(hx + s * (7 + i), y, GOLD if i % 8 else GOLD_L)
    F.put(L.outlined())

    if gem and not p.get("pearl_behind"):
        F.put(trail(p.get("trail", [])))
        F.put(pearl(*gem[:3], phase, *gem[3:]))
    if p.get("sparks"):
        L = Layer()
        for i, (x, y) in enumerate(p["sparks"]):
            c = (GOLD, RED, FIRE_M)[i % 3]
            L.px(x, y, c)
            L.px(x + (i % 2), y + 1 - (i % 2), c)
        F.put(L.img)
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    """He floats beside his pearl."""
    bob = [0, 1, 1, 0, -1, -1]
    return [dict(phase=i, dy=(0, 0, -1, -1, 0, 0)[i], pearl=(39, 13 + bob[i], 2), eyes="blink" if i == 3 else "open",
                 eye_dx=1 if i == 5 else 0) for i in range(6)]


def fly(i):
    """His whole body ripples behind him as he flies after the pearl."""
    a = i * math.pi / 4
    path = [(0, 7)] + [(-4 - k * 3.6, 14 + math.sin(k * 1.35 - a) * (2.5 + k * 0.6)) for k in range(6)]
    return dict(dx=8, dy=round(math.sin(a) * 1.5), path=path, wave=0, phase=i, eye_dx=1, eyes="happy" if i >= 4 else "open",
                paws=((-3, 14), (8, 11)), pearl=(42, round(17 - math.sin(a) * 2), 1))


def run_right():
    return [fly(i) for i in range(8)]


def run_left():
    return [dict(fly(i), flip=True) for i in range(8)]


def waving():
    return [dict(phase=i, eyes="happy", pearl=(39, 13, 2), paws=((-14, 8) if i % 2 == 0 else (-16, 5), (6, 14))) for i in range(4)]


def jumping():
    """Startled, his mane flares up."""
    return [
        dict(phase=0, eyes="wide", fire=1, pearl=(39, 13, 2)),
        dict(phase=1, dy=-3, eyes="wide", fire=3, paws=((-12, 10), (11, 10)), pearl=(39, 11, 3)),
        dict(phase=2, dy=-4, eyes="wide", fire=3, paws=((-13, 9), (12, 9)), pearl=(39, 11, 3)),
        dict(phase=3, dy=-2, eyes="happy", paws=((-12, 11), (11, 11)), pearl=(39, 12, 2)),
        dict(phase=4, eyes="happy", pearl=(39, 13, 2)),
    ]


def failed():
    """He takes a deep breath to spit fire… and only coughs up smoke."""
    def smoke(k):
        return ("smoke", [(20 - k, 33 + k, 2 + k * 0.5), (25 + k, 34 + k * 0.5, 2.4 + k * 0.3), (16 - k, 36, 1.4 + k * 0.4)])

    out = dict(fire=0, droop=1, eyes="sad", wave=0.6)
    return [
        dict(phase=0, eyes="puff", fire=2, head_dy=-1),
        dict(phase=1, eyes="puff", fire=3, head_dy=-2),
        dict(phase=2, eyes="wide", fire=1, head_dy=1, fx=[smoke(0)]),
        dict(out, phase=3, eyes="hush", head_dy=1, fx=[smoke(1)]),
        dict(out, phase=4, head_dy=2, fx=[smoke(2)]),
        dict(out, phase=5, head_dy=3),
        dict(out, phase=5, head_dy=3),
        dict(out, phase=6, head_dy=3, eyes="hush"),
    ]


def waiting():
    """He got all tangled up: could you help?"""
    return [dict(phase=i, dx=3, path=KNOT, wave=0.5, fire=1, droop=0.6, eyes="plead" if i != 4 else "hush", paws=(None, None),
                 head_dx=[0, -1, -1, 0, 1, 1][i], pearl=(42, 12 + (i in (2, 3)), 1), fx=[("sweat", i % 3)] if i % 3 else [])
            for i in range(6)]


def running_work():
    """The pearl circles around his head, he tries to catch it."""
    poses = []
    for i in range(6):
        def at(a):
            return 20 + 15 * math.cos(a), 21 + 14 * math.sin(a)

        a = i * math.pi / 3
        x, y = at(a)
        behind = math.sin(a) < -0.1
        poses.append(dict(phase=i, wave=1.8, fire=3 if i % 2 else 2, pearl=(round(x), round(y), 1), pearl_behind=behind,
                          trail=[at(a - 0.35 - k * 0.09) for k in range(12)], eye_dx=round(math.cos(a)), head_dx=round(math.cos(a)),
                          eyes="happy" if math.sin(a) > 0.1 else "open",
                          paws=((-10, 12), (8, 14)) if i % 2 else ((-8, 14), (10, 12))))
    return poses


def review():
    """Caught it! The pearl blazes in his paw."""
    poses = []
    for i in range(6):
        up = i % 2
        sparks = [(x + (i + k) % 2, 2 + (y + i * 7) % 42) for k, (x, y) in enumerate(
            ((3, 0), (44, 21), (5, 14), (44, 35), (3, 28), (12, 35), (31, 7), (8, 5)))]
        poses.append(dict(phase=i, dy=-up, path=CHEER, wave=1.2, fire=3, eyes="happy", paws=((-14, 7 - up), (17, -1)), pearl=(38, 14 - up, 3, True),
                          sparks=sparks))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
