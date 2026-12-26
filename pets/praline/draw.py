# Praline, a chocolate-eared rabbit who paints Easter eggs, and hides behind the biggest one.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py praline
import math

from drawing import WHITE, Frame, Layer, fx

CREAM = (252, 234, 208, 255)
CREAM_D = (226, 194, 160, 255)
CREAM_L = (255, 249, 238, 255)
CHOC = (142, 90, 62, 255)
CHOC_D = (102, 62, 46, 255)
CHOC_L = (178, 122, 88, 255)
INNER = (246, 170, 176, 255)
FACE = (54, 34, 38, 255)
NOSE = (232, 112, 132, 255)
BLUSH = (250, 168, 168, 255)
BOW = (132, 112, 214, 255)
BOW_L = (178, 160, 244, 255)
SHELL = (255, 250, 236, 255)
SHELL_D = (222, 208, 194, 255)
PINK = (255, 128, 168, 255)
BLUE = (92, 184, 236, 255)
YELLOW = (255, 206, 72, 255)
GREEN = (112, 202, 122, 255)
CHICK = (255, 220, 84, 255)
CHICK_D = (240, 178, 48, 255)
BEAK = (244, 128, 44, 255)
WICKER = (206, 148, 86, 255)
WICKER_D = (150, 98, 56, 255)
YOLK = (255, 186, 40, 255)

# Ear tips, relative to the centre of the head and outwards.
REST, UP, TILT, LOW = (7, -14), (5, -15), (10, -12), (12, -7)
PAINT = (GREEN, YELLOW, BLUE, PINK)  # the bands of an egg, from the bottom up


def egg_width(oy, rx, ry):
    """Half the width of an egg, oy px below its middle: rounder at the bottom."""
    return rx * math.sqrt(1 - (oy / (ry + 0.4)) ** 2) * (1 + 0.14 * oy / ry)


def egg(x, y, rx, ry, painted=4, plain=SHELL, rows=None):
    """An egg centred on (x, y) with its first `painted` bands done; rows: (first, last) to keep a part of it."""
    L = Layer()
    first, last = rows or (-ry, ry)
    for oy in range(-ry, ry + 1):
        w = round(egg_width(oy, rx, ry))
        for ox in range(-w, w + 1):
            zig = abs((ox % 4) - 2) - 1  # a zigzag edge for the bands and the breaks
            if not first + (zig if rows and first > -ry else 0) <= oy <= last + (zig if rows and last < ry else 0):
                continue
            c = SHELL_D if ox > w * 0.62 and w > 3 else plain
            band, at = divmod((ry - oy) / (2 * ry + 1) * 5 - 0.35, 1)
            if 0 <= band < min(painted, 4):
                if band == 0 and at < 0.72 or band == 2 and 0.2 < at + zig * 0.22 < 0.72:
                    c = PAINT[int(band)]
                elif band == 1 and ox % 4 < 2 and 0.2 < at < 0.85 or band == 3 and at < 0.6:
                    c = PAINT[int(band)]
            L.px(x + ox, y + oy, c)
    if first == -ry:
        L.rect(x - round(rx * 0.4), y - round(ry * 0.55), x - round(rx * 0.4), y - round(ry * 0.35), WHITE)
    return L.outlined()


def chick(x, y, flap, ground):
    """A chick in the lower half of its shell, the other half for a hat."""
    F = Frame()
    L = Layer()
    for s in (-1, 1):
        L.line(x + s * 4, y + 2, x + s * 6, y + (0 if flap else 4), CHICK_D, width=2)
    F.put(L.outlined())
    L = Layer()
    L.ell(x, y + 1, 6.3, 6.6, CHICK_D)
    L.ell(x - 0.5, y + 0.5, 5.8, 6.1, CHICK)
    for s in (-1, 1):
        ex = x + (2 if s > 0 else -3)
        L.rect(ex, y - 1, ex + 1, y + 1, FACE)
        L.px(ex, y - 1, WHITE)
        L.px(x + s * 5, y + 2, BLUSH)
    L.rect(x - 1, y + 2, x + 1, y + 2, BEAK)
    L.px(x, y + 3, BEAK)
    F.put(L.outlined())
    F.put(egg(x, y - 2, 6, 8, rows=(-8, -5)))
    F.put(egg(x, ground - 8, 7, 8, rows=(2, 8)))
    return F.img


def basket(x, y):
    """A wicker basket of eggs centred on (x, y)."""
    F = Frame()
    L = Layer()
    for i in range(-20, 21):
        a = i / 20 * math.pi / 2
        L.px(x + math.sin(a) * 6, y - 1 - math.cos(a) * 10, WICKER_D)
    F.put(L.outlined())
    L = Layer()
    for ox, c in ((-4, PINK), (4, YELLOW), (0, BLUE)):
        L.ell(x + ox, y - 3, 2.4, 3.4, c)
        L.px(x + ox - 1, y - 5, WHITE)
    F.put(L.outlined())
    L = Layer()
    L.poly([(x - 7, y), (x + 7, y), (x + 5, y + 6), (x - 5, y + 6)], WICKER)
    L.rect(x - 7, y - 1, x + 7, y, WICKER_D)
    for row in range(2, 6):
        for ox in range(-4 + row % 2 * 2, 6, 4):
            L.px(x + ox, y + row, WICKER_D)
    F.put(L.outlined())
    return F.img


def splat(x, y):
    """An egg broken on the ground."""
    F = Frame()
    L = Layer()
    L.ell(x, y - 1, 7, 1.6, WHITE)
    L.ell(x - 1, y - 2, 3, 2, YOLK)
    L.px(x - 2, y - 3, WHITE)
    F.put(L.outlined())
    L = Layer()
    for ox, h in ((3, 2), (4, 4), (5, 3), (6, 4), (7, 2)):
        L.rect(x + ox, y - h, x + ox, y, PINK if ox % 2 else SHELL)
    F.put(L.outlined())
    return F.img


def ear(s, hx, hy, tip):
    """One short ear, from the top of the head to its tip."""
    L = Layer()
    pts = [(i / 14, hx + s * (5 + (tip[0] - 5) * i / 14), hy - 6 + (tip[1] + 6) * i / 14) for i in range(15)]
    for t, x, y in pts:
        L.disc(x, y, 2.6 - 1.4 * abs(t - 0.45), CHOC if s < 0 else CHOC_D)
    for t, x, y in pts:
        if 0.25 < t < 0.8:
            L.disc(x, y, 0.7, INNER)
    return L.outlined()


def face(L, x, y, expr, dx, nose):
    """expr: open, shut, happy, wide, sad, focus."""
    L.ell(x, y + 4, 4.6, 2.8, CREAM_L)
    for s in (-1, 1):
        ex, ey = x + s * 5 + dx, y
        if expr in ("open", "focus"):
            L.rect(ex - 1, ey - 2, ex + 1, ey + 1, FACE)
            L.rect(ex - 1, ey - 2, ex - 1, ey - 1, WHITE)
        elif expr == "wide":
            L.rect(ex - 1, ey - 3, ex + 1, ey + 1, FACE)
            L.rect(ex - 1, ey - 3, ex, ey - 2, WHITE)
        elif expr == "shut":
            L.rect(ex - 1, ey, ex + 1, ey, FACE)
            L.px(ex + s * 2, ey - 1, FACE)
        elif expr == "happy":
            L.rect(ex - 1, ey - 1, ex + 1, ey - 1, FACE)
            L.px(ex - 2, ey, FACE)
            L.px(ex + 2, ey, FACE)
        elif expr == "sad":
            L.rect(ex - 1, ey - 1, ex + 1, ey + 1, FACE)
            L.px(ex - s, ey - 2, FACE)
            L.px(ex - 1, ey - 1, WHITE)
        L.rect(x + s * 7 - (s > 0), y + 3, x + s * 7 + (s < 0), y + 3, BLUSH)
    ny = y + 2 - nose
    L.rect(x - 1, ny, x + 1, ny, NOSE)
    L.px(x, ny + 1, NOSE)
    if expr == "happy":
        L.rect(x - 2, y + 4, x + 2, y + 4, FACE)
        L.rect(x - 1, y + 5, x + 1, y + 5, NOSE)
        L.px(x, y + 5, WHITE)
    elif expr == "wide":
        L.rect(x, y + 5, x + 1, y + 6, FACE)
    elif expr == "sad":
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
        L.px(x - 2, y + 6, FACE)
        L.px(x + 2, y + 6, FACE)
    elif expr == "focus":
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
        L.px(x + 2, y + 5, NOSE)  # the tip of her tongue
    else:
        L.px(x, y + 4, FACE)
        for s in (-1, 1):
            L.px(x + s, y + 5, FACE)
            L.px(x + s * 2, y + 4, FACE)


def head(hx, hy, p):
    """Head, ears and bow."""
    F = Frame()
    for s, tip in zip((-1, 1), p.get("ears", (REST, REST))):
        F.put(ear(s, hx, hy, tip))
    L = Layer()
    L.ell(hx, hy, 9.6, 8.4, CREAM_D)
    L.ell(hx - 0.4, hy - 0.4, 9.2, 8, CREAM)
    face(L, hx, hy + 1, p.get("eyes", "open"), p.get("eye_dx", 0), p.get("nose", 0))
    F.put(L.outlined())
    L = Layer()
    x, y = hx + 4, hy - 7
    for s in (-1, 1):
        L.poly([(x, y), (x + s * 3, y - 2), (x + s * 3, y + 2)], BOW if s > 0 else BOW_L)
    L.rect(x, y - 1, x, y + 1, BOW)
    F.put(L.outlined())
    return F.img


def render(p):
    F = Frame()
    cx = 17 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 39 + dy + crouch
    hx = cx + p.get("head_dx", 0)
    hy = 25 + dy + crouch + p.get("head_dy", 0)

    if p.get("hide") is not None:  # behind the big egg, only what sticks out of it
        x = 24
        F.put(head(x + p.get("head_dx", 0), p["hide"], p))
        F.put(egg(x, 37, 13, 11))
        if p.get("paws", True):
            L = Layer()
            for s in (-1, 1):
                L.ell(x + s * 9, 29, 2, 1.7, CREAM if s < 0 else CREAM_D)
            F.put(L.outlined())
        return F.img

    # --- tail, body, feet
    L = Layer()
    L.disc(cx - 8, by + 4, 2.6, CREAM_L)
    F.put(L.outlined())
    L = Layer()
    squash = crouch / 2
    L.ell(cx, by - squash, 8, 8.7 - squash, CREAM_D)
    L.ell(cx - 0.6, by - squash - 0.6, 7.4, 8.1 - squash, CREAM)
    L.ell(cx, by - squash + 2, 4.6, 5.6 - squash, CREAM_L)
    F.put(L.outlined())
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        L.ell(cx + s * 5, ground - 1 - lift, 3.6, 1.7, CREAM if s < 0 else CREAM_D)
        L.px(cx + s * 5 - 1, ground - 2 - lift, CREAM_L)
    F.put(L.outlined())

    F.put(head(hx, hy, p))

    # --- what stands on the ground, what she holds, then her arms (hands relative to the body)
    if p.get("egg") is not None:
        F.put(egg(38, 39, 7, 9, p["egg"]))
    if p.get("chick"):
        F.put(chick(38, 36 - p["chick"][0], p["chick"][1], 48))
    if p.get("splat"):
        F.put(splat(37, 48))
    arms = p.get("arms", ((-3, 1), (3, 1)))
    hands = [(round(cx + ox), round(by + oy)) for ox, oy in arms]
    x, y = hands[1]
    if p.get("basket"):
        F.put(basket(x + 5, y + 5))
    if p.get("held"):
        F.put(egg(x + 4 + p["held"][0], y - 4 + p["held"][1], 5, 6))
    L = Layer()
    for s, (ax, ay) in zip((-1, 1), hands):
        L.line(cx + s * 6, by - 4, ax, ay, CREAM if s < 0 else CREAM_D, width=2)
        L.disc(ax, ay, 1.5, CREAM if s < 0 else CREAM_D)
    F.put(L.outlined())
    if p.get("brush"):
        L = Layer()
        L.line(x - 2, y - 8, x + 3, y - 1, BOW_L, width=2)
        L.disc(x + 4, y + 1, 1.5, p["brush"])
        F.put(L.outlined())
        L = Layer()
        L.disc(x, y - 2, 1.5, CREAM_D)
        F.put(L.outlined())
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    """Her nose twitches, and an ear turns."""
    return [
        dict(),
        dict(crouch=1, nose=1),
        dict(crouch=1),
        dict(eyes="shut"),
        dict(ears=(REST, TILT), eye_dx=1, nose=1),
        dict(ears=(REST, UP), eye_dx=1),
    ]


def hop(i):
    """She hops along with her basket, ears flying."""
    return dict(dy=(0, -2, -4, -5, -4, -2, 0, 0)[i], crouch=(1, 0, 0, 0, 0, 0, 1, 2)[i], basket=True, arms=((-7, 1), (11, -4 if i == 7 else -2)), eye_dx=1,
                eyes="happy" if 2 <= i <= 5 else "open", ears=[(e, e) for e in (REST, TILT, TILT, REST, UP, UP, REST, TILT)][i],
                lift=((0, 0), (-1, 0), (1, 1), (2, 2), (1, 1), (0, 0), (0, 0), (0, 0))[i])


def run_right():
    return [hop(i) for i in range(8)]


def run_left():
    return [dict(hop(i), flip=True) for i in range(8)]


def waving():
    """She waves with an ear, and a paw."""
    return [dict(eyes="happy", ears=(REST, (UP, (8, -14), (11, -11), (8, -14))[i]), arms=((-3, 1), ((12, -9), (14, -7))[i % 2])) for i in range(4)]


def jumping():
    """A great leap, both ears up."""
    return [
        dict(crouch=2, eyes="wide", ears=(UP, UP)),
        dict(dy=-3, eyes="wide", ears=(TILT, TILT), arms=((-10, -4), (10, -4)), lift=(-1, -1)),
        dict(dy=-7, eyes="happy", ears=(REST, REST), arms=((-11, -7), (11, -7)), lift=(1, 1)),
        dict(dy=-4, eyes="happy", ears=(UP, UP), arms=((-11, -7), (11, -7))),
        dict(crouch=2, eyes="happy", ears=(TILT, TILT)),
    ]


def failed():
    """Oops: the egg slips out of her paws."""
    sad = dict(eyes="sad", ears=(LOW, LOW), splat=True, crouch=2, arms=((-5, 4), (5, 4)))
    return [
        dict(eyes="happy", ears=(UP, UP), arms=((-3, 1), (13, -3)), held=(1, 0)),
        dict(eyes="wide", ears=(UP, UP), arms=((-3, 1), (13, -4)), held=(3, 3)),
        dict(eyes="wide", ears=(TILT, TILT), arms=((-3, 1), (12, -2)), held=(4, 7)),
        dict(eyes="wide", ears=(TILT, TILT), splat=True, arms=((-3, 1), (11, -2)), fx=[("impact", 37, 36)]),
        dict(sad),
        dict(sad, head_dy=1),
        dict(sad, head_dy=1),
        dict(sad, head_dy=1, eyes="shut"),
    ]


def waiting():
    """An egg hunt! She peeks over her egg to see if you are coming."""
    up, bent = (5, -14), TILT
    return [
        dict(hide=20, ears=(up, up)),
        dict(hide=20, ears=(up, bent), eye_dx=-1, nose=1),
        dict(hide=20, ears=(up, up), eye_dx=1),
        dict(hide=25, ears=(up, up), eyes="shut"),
        dict(hide=33, ears=(up, (8, -13)), eyes="shut", paws=False),
        dict(hide=25, ears=(up, up)),
    ]


def running_work():
    """She paints an egg, one band at a time."""
    poses = []
    for i in range(6):
        band = min(i, 4)
        up = i % 2
        hand = ((9, 5), (9, 3), (9, 0), (10, -2), (12, -4), (11, 1))[i]
        poses.append(dict(egg=band, brush=PAINT[min(band, 3)], arms=((-3, 1), hand), eyes="happy" if i == 5 else "focus", eye_dx=0 if i == 5 else 1,
                          crouch=up, ears=(UP, UP) if i == 5 else (REST, TILT if up else REST), fx=[("spark", [(44, 27), (35, 24)])] if i == 5 else []))
    return poses


def review():
    """Crack! A chick hatches from her masterpiece."""
    poses = []
    for i in range(6):
        up = i % 2
        poses.append(dict(eyes="happy", dy=-2 * up, crouch=1 - up, ears=(UP, UP) if up else (TILT, TILT), arms=((-11, -7), (10, -7)) if up else ((-10, -3), (10, -3)),
                          chick=((0, 1, 3, 3, 1, 0)[i], up), fx=[("spark", [((34, 42)[up], 18 + i % 3 * 2), ((44, 32)[up], 12 - i % 3)])]))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
