# Valentin, a clumsy little Cupid who shoots heart arrows, and sometimes hits himself.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py valentin
import math

from drawing import WHITE, Frame, Layer, fx

SKIN = (255, 212, 182, 255)
SKIN_D = (232, 168, 140, 255)
SKIN_L = (255, 232, 212, 255)
HAIR = (250, 200, 98, 255)
HAIR_D = (210, 146, 60, 255)
HAIR_L = (255, 230, 158, 255)
FACE = (58, 36, 48, 255)
BLUSH = (250, 142, 150, 255)
MOUTH = (206, 66, 92, 255)
TUNIC = (254, 252, 250, 255)
TUNIC_D = (214, 208, 228, 255)
FEATHER = (246, 248, 255, 255)
FEATHER_D = (192, 202, 232, 255)
ROSE = (236, 60, 98, 255)
ROSE_D = (168, 28, 72, 255)
ROSE_L = (255, 122, 150, 255)
PINK = (255, 160, 188, 255)
BOW = (226, 160, 66, 255)
BOW_D = (170, 106, 44, 255)
STRING = (250, 244, 236, 255)
SHAFT = (196, 136, 84, 255)

HEART = ((-2, 0), (-1, 0), (1, 0), (2, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (-1, 2), (0, 2), (1, 2), (0, 3))
SMALL_HEART = ((-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2))


def heart(L, x, y, c, small=False):
    for ox, oy in SMALL_HEART if small else HEART:
        L.px(x + ox, y + oy, c)
    if not small:
        L.px(x - 1, y, WHITE)


def big_heart(x, y, size, crack=False):
    """A large glossy heart centred on (x, y); cracked down the middle if asked."""
    L = Layer()
    r = size * 0.5
    for c, ox in ((ROSE_D, 0), (ROSE, -1)):  # two lobes and a point, then the same shifted left for the shadow
        for side in (-1, 1):
            L.disc(x + side * r + ox * (side > 0), y - size * 0.35, r + 0.2, c)
        L.poly([(x - size, y - size * 0.1), (x + size + ox * 2, y - size * 0.1), (x + ox, y + size + ox)], c)
    L.rect(round(x - size * 0.55), round(y - size * 0.55), round(x - size * 0.3), round(y - size * 0.55), WHITE)
    L.px(round(x - size * 0.65), round(y - size * 0.35), ROSE_L)
    if crack:
        for i, oy in enumerate(range(int(-size * 0.6), int(size) + 1)):
            L.px(x + (0, 1, 0, -1)[i % 4], y + oy, (0, 0, 0, 0))
    return L.outlined(ROSE_D if not crack else FACE)


def arrow(x, y, length=13):
    """A heart-tipped arrow flying right, its tail at (x, y)."""
    L = Layer()
    L.rect(x, y, x + length, y, SHAFT)
    for i in (0, 2):
        L.px(x + i, y - 1, PINK)
        L.px(x + i, y + 1, PINK)
    for ox, oy in ((0, -2), (0, -1), (0, 1), (0, 2), (1, -2), (1, -1), (1, 0), (1, 1), (1, 2), (2, -1), (2, 0), (2, 1), (3, 0), (0, 0)):
        L.px(x + length + ox - 1, y + oy, ROSE)
    L.px(x + length - 1, y, SHAFT)
    return L.outlined()


def stuck_arrow(hx, hy, wobble):
    """His own arrow through his hair: feathers on one side, heart tip on the other. Drawn behind the head."""
    L = Layer()
    x0, y0, x1, y1 = hx - 15, hy - 3 + wobble, hx + 14, hy - 7 - wobble
    L.line(x0, y0, x1, y1, SHAFT)
    for i in range(4):
        for side in (-1, 1):
            L.px(x0 + i, y0 + side, PINK)
            L.px(x0 + i - 1, y0 + side * 2, ROSE_L)
    for ox, near, far in ((-2, 2, 2), (-1, 1, 3), (0, 1, 3), (1, 0, 3), (2, 0, 2), (3, 0, 1), (4, 0, 0)):  # a heart on its side
        for side in (-1, 1):
            for oy in range(near, far + 1):
                L.px(x1 + ox, y1 + side * oy, ROSE)
    L.px(x1 - 1, y1 - 2, WHITE)
    return L.outlined()


def bow(x, y, pull, broken=False):
    """The bow held at (x, y), aiming right, its string pulled back by `pull` px."""
    F = Frame()
    L = Layer()
    for i in range(-9, 10):
        t = i / 9
        L.rect(round(x - 4.5 * t * t - pull * 0.12 * t * t), y + i, round(x - 4.5 * t * t - pull * 0.12 * t * t) + 1, y + i, BOW if i < 3 else BOW_D)
    L.rect(x, y - 1, x + 1, y + 1, ROSE)
    F.put(L.outlined())
    L = Layer()
    top, bottom, nock = (x - 5, y - 8), (x - 5, y + 8), (x - 5 - pull, y)
    if broken:  # two loose ends
        for i in range(6):
            L.px(top[0] - round(math.sin(i) * 1.4), top[1] + i, STRING)
            L.px(bottom[0] - round(math.sin(i + 1) * 1.4), bottom[1] - i, STRING)
    else:
        L.line(*top, *nock, STRING)
        L.line(*bottom, *nock, STRING)
    F.put(L.outlined())
    return F.img


def wings(cx, y, flap):
    """Two feathered wings; flap: -1 (raised) to 1 (lowered)."""
    F = Frame()
    for s in (-1, 1):
        L = Layer()
        for k, length in enumerate((12, 11, 8)):
            a = math.radians(-38 + k * 27 + flap * 24)
            for i in range(length + 1):
                t = i / length
                L.disc(cx + s * (4 + math.cos(a) * i), y + math.sin(a) * i, 2.6 - 1.4 * abs(t - 0.45), FEATHER if k < 2 and t < 0.8 else FEATHER_D)
        F.put(L.outlined())
    return F.img


def face(L, x, y, expr, dx):
    """expr: open, shut, happy, wide, aim (one eye shut), love (hearts), sad, sob (sad, eyes shut), kiss."""
    for s in (-1, 1):
        ex, ey = x + s * 4 + dx, y
        kind = {"aim": "shut" if s < 0 else "open", "kiss": "shut", "sob": "shut"}.get(expr, expr)
        if kind == "open":
            L.rect(ex - 1, ey - 2, ex + 1, ey + 1, FACE)
            L.rect(ex - 1, ey - 2, ex - 1, ey - 1, WHITE)
        elif kind == "shut":
            L.rect(ex - 1, ey, ex + 1, ey, FACE)
            L.px(ex + s * 2, ey - 1, FACE)
        elif kind == "happy":
            L.rect(ex - 1, ey - 1, ex + 1, ey - 1, FACE)
            L.px(ex - 2, ey, FACE)
            L.px(ex + 2, ey, FACE)
        elif kind == "wide":
            L.rect(ex - 1, ey - 3, ex + 1, ey + 1, FACE)
            L.rect(ex - 1, ey - 3, ex, ey - 2, WHITE)
            L.rect(ex - 1, ey - 5, ex + 1, ey - 5, HAIR_D)
        elif kind == "love":
            for ox, oy in HEART:
                L.px(ex + ox, ey - 2 + oy, ROSE)
            L.px(ex - 1, ey - 2, WHITE)
        elif kind == "sad":
            L.rect(ex - 1, ey - 1, ex + 1, ey + 1, FACE)
            L.px(ex - s, ey - 2, FACE)
        L.rect(x + s * 7 - (s > 0), y + 3, x + s * 7 + (s < 0), y + 3, BLUSH)
    L.px(x, y + 2, SKIN_D)
    if expr in ("happy", "love"):
        L.rect(x - 2, y + 4, x + 2, y + 4, FACE)
        L.rect(x - 1, y + 5, x + 1, y + 5, MOUTH)
        L.px(x, y + 6, FACE)
    elif expr == "wide":
        L.rect(x - 1, y + 4, x + 1, y + 5, FACE)
    elif expr == "kiss":
        L.rect(x, y + 4, x + 1, y + 5, MOUTH)
    elif expr == "aim":
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
        L.px(x + 2, y + 5, ROSE)  # the tip of his tongue
    elif expr in ("sad", "sob"):
        L.rect(x - 1, y + 4, x + 1, y + 4, FACE)
        L.px(x - 2, y + 5, FACE)
        L.px(x + 2, y + 5, FACE)
    else:
        L.px(x - 2, y + 4, FACE)
        L.rect(x - 1, y + 5, x + 1, y + 5, FACE)
        L.px(x + 2, y + 4, FACE)


def fringe(x):
    """Where his side-swept fringe ends, x px from the middle of the face."""
    if abs(x) >= 8:
        return 1 if abs(x) > 8 else -1
    return -3 - (x + 7) * 0.32 if x < 5 else x - 10


def hair(hx, hy):
    """Smooth hair swept to the side, with a cowlick on top."""
    L = Layer()
    for oy in range(-10, 2):
        for ox in range(-9, 10):
            if (ox / 9.9) ** 2 + ((oy + 0.6) / 9.4) ** 2 <= 1 and oy < fringe(ox):
                L.px(hx + ox, hy + oy, HAIR_D if oy >= fringe(ox) - 1 or ox > 6 else HAIR)
    for ox, oy in ((-7, -5), (-6, -6), (-5, -7), (-4, -8), (-3, -8), (-2, -9)):
        L.px(hx + ox, hy + oy, HAIR_L)
    L.rect(hx + 1, hy - 11, hx + 2, hy - 10, HAIR)
    L.rect(hx + 2, hy - 12, hx + 4, hy - 12, HAIR)
    L.px(hx + 4, hy - 11, HAIR_D)
    return L.outlined()


def render(p):
    F = Frame()
    cx = 19 + p.get("dx", 0)
    dy = p.get("dy", 0)
    by = 36 + dy
    hx = cx + p.get("head_dx", 0)
    hy = 21 + dy + p.get("head_dy", 0)
    F.put(wings(cx, by - 4, p.get("flap", 0)))
    # --- dangling legs, tunic with a rose sash
    L = Layer()
    for s, kick in zip((-1, 1), p.get("kick", (0, 0))):
        x = cx + s * 3
        L.line(x, by + 5, x + kick, by + 9, SKIN if s < 0 else SKIN_D, width=3)
        L.disc(x + kick + s * 0.5, by + 10, 1.4, SKIN if s < 0 else SKIN_D)
    F.put(L.outlined())
    L = Layer()
    L.poly([(cx - 4, by - 8), (cx + 4, by - 8), (cx + 8, by + 6), (cx - 8, by + 6)], TUNIC)
    for ox in (-5, -1, 3, 6):
        L.line(cx + ox * 0.7, by + 1, cx + ox, by + 6, TUNIC_D)
    for ox in range(-7, 8, 3):
        L.rect(cx + ox, by + 7, cx + ox + 1, by + 7, TUNIC)
    L.line(cx - 4, by - 7, cx + 5, by, ROSE, width=2)
    L.rect(cx - 6, by, cx + 6, by + 1, ROSE)
    L.px(cx + 6, by, ROSE_D)
    F.put(L.outlined())

    # --- head and hair
    if p.get("stuck") is not None:
        F.put(stuck_arrow(hx, hy, p["stuck"]))
    L = Layer()
    for s in (-1, 1):
        L.disc(hx + s * 9, hy + 1, 1.7, SKIN if s < 0 else SKIN_D)
    F.put(L.outlined())
    L = Layer()
    L.ell(hx, hy, 9.2, 8.2, SKIN_D)
    L.ell(hx - 0.4, hy - 0.4, 8.8, 7.8, SKIN)
    L.ell(hx - 2, hy + 4, 4, 2, SKIN_L)
    face(L, hx, hy + 1, p.get("eyes", "open"), p.get("eye_dx", 0))
    F.put(L.outlined())
    F.put(hair(hx, hy))

    # --- bow and arrow, then arms: hand positions relative to the body
    arms = p.get("arms", ((-9, 1), (14, -2)))
    (lx, ly), (rx, ry) = [(round(cx + ox), round(by + oy)) for ox, oy in arms]
    pull = p.get("pull", 0)
    if p.get("bow", True):
        F.put(bow(rx + 1, ry, pull, p.get("broken", False)))
        if p.get("nocked", True):
            F.put(arrow(rx - 4 - pull, ry))
        if pull:
            lx, ly = rx - 4 - pull, ry
    if p.get("shot") is not None:
        F.put(arrow(p["shot"], ry))
    L = Layer()
    for s, (x, y) in zip((-1, 1), ((lx, ly), (rx, ry))):
        L.line(cx + s * 5, by - 5, x, y, SKIN if s < 0 else SKIN_D, width=2)
        L.disc(x, y, 1.4, SKIN)
    F.put(L.outlined())

    if p.get("target"):  # the big heart, his arrow through it
        L = Layer()
        L.line(31, 31, 44, 7, SHAFT)
        for ox, oy in ((-1, -1), (-1, 0), (0, 1), (1, 1), (-2, 1), (-1, 2)):
            L.px(31 + ox, 31 + oy, PINK)
        L.poly([(45, 5), (45, 11), (39, 5)], ROSE)
        F.put(L.outlined())
        F.put(big_heart(38, 21, p["target"]))
    if p.get("broken_heart"):
        x, y, size = p["broken_heart"]
        F.put(big_heart(x, y, size, crack=True))
    for x, y, kind in p.get("hearts", []):  # kind: 0 rose, 1 pink, 2 and 3 the same but small
        L = Layer()
        heart(L, x, y, (ROSE, PINK)[kind % 2], kind > 1)
        F.put(L.outlined(ROSE_D))
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    """He hovers, wings fluttering."""
    return [dict(dy=(0, 1, 1, 0, -1, -1)[i], flap=(-0.6, 0.2, 0.8, 0.2, -0.6, 0)[i], eyes="shut" if i == 3 else "open",
                 eye_dx=1 if i == 5 else 0) for i in range(6)]


def fly(i):
    """He flies off, small hearts in his wake."""
    wake = [(3 + (k * 2 + i) % 3, 17 + k * 11 + (i + k) % 3, 2 + k % 2) for k in range(2)]
    return dict(dx=1, dy=(0, -1, -2, -2, -1, 0, 1, 1)[i], flap=(-1, -0.4, 0.4, 1, 1, 0.4, -0.2, -0.8)[i], kick=(-2, -3), eye_dx=1,
                eyes="happy" if i >= 4 else "open", hearts=wake)


def run_right():
    return [fly(i) for i in range(8)]


def run_left():
    return [dict(fly(i), flip=True) for i in range(8)]


def waving():
    """He blows you a kiss."""
    base = dict(bow=False)
    return [
        dict(base, eyes="kiss", arms=((-9, 1), (4, -8)), flap=-0.5),
        dict(base, eyes="kiss", arms=((-9, 1), (10, -7)), flap=0.4, hearts=[(34, 25, 2)]),
        dict(base, eyes="happy", arms=((-9, 1), (14, -7)), flap=-0.5, hearts=[(38, 19, 0)]),
        dict(base, eyes="happy", arms=((-9, 1), (14, -7)), flap=0.4, hearts=[(40, 11, 0)]),
    ]


def jumping():
    """Startled, he shoots up with a beat of his wings."""
    return [
        dict(dy=1, eyes="wide", flap=-1),
        dict(dy=-3, eyes="wide", flap=1, kick=(-2, 2)),
        dict(dy=-5, eyes="wide", flap=-0.6, kick=(-3, 3)),
        dict(dy=-3, eyes="happy", flap=0.8, kick=(-1, 1)),
        dict(dy=0, eyes="happy", flap=-0.3),
    ]


def failed():
    """Twang! The string snaps, and a heart breaks."""
    down = dict(broken=True, nocked=False, eyes="sad", flap=1, arms=((-9, 3), (13, 2)))
    return [
        dict(eyes="aim", pull=5),
        dict(eyes="aim", pull=7, dx=1),
        dict(broken=True, nocked=False, eyes="wide", flap=-1, fx=[("impact", 28, 34)]),
        dict(down, eyes="wide", broken_heart=(38, 13, 6)),
        dict(down, broken_heart=(38, 13, 6), dy=1),
        dict(down, broken_heart=(38, 14, 6), dy=1, head_dy=1),
        dict(down, broken_heart=(38, 14, 6), dy=1, head_dy=1),
        dict(down, broken_heart=(38, 15, 6), dy=1, head_dy=1, eyes="sob"),
    ]


def waiting():
    """He shot himself, and now he only has eyes for you."""
    poses = []
    for i in range(6):
        rising = [(42 + (i + k) % 2, 27 - ((i + k * 3) % 6) * 4, 2 if k else 0) for k in range(2)]
        poses.append(dict(bow=False, eyes="love", stuck=(0, 1, 0, 0, 1, 0)[i], head_dy=2, head_dx=(0, 0, 1, 1, 1, 0)[i], dy=(0, 0, 1, 1, 1, 0)[i],
                          flap=(-0.4, 0, 0.5, 0.8, 0.4, 0)[i], arms=((-3, -5), (3, -5)), hearts=rising))
    return poses


def running_work():
    """He aims, one eye shut, and lets a heart arrow fly."""
    return [
        dict(eyes="open", eye_dx=1, flap=-0.5),
        dict(eyes="aim", pull=3, flap=0.2),
        dict(eyes="aim", pull=7, flap=0.8, dy=1),
        dict(eyes="open", nocked=False, shot=29, flap=-0.8, arms=((-6, -3), (14, -2)), eye_dx=1),
        dict(eyes="happy", nocked=False, flap=0, arms=((-9, 0), (14, -2)), hearts=[(41, 22, 0)]),
        dict(eyes="happy", nocked=False, flap=0.6, arms=((-9, -4), (14, -2)), hearts=[(41, 15, 0), (37, 9, 3)]),
    ]


def review():
    """Bull's-eye! A big heart beats, his arrow through it."""
    poses = []
    paths = [(3, 0, 2), (44, 1, 3), (3, 3, 3), (42, 4, 2)]
    for i in range(6):
        up = i % 2
        hearts = [(x, 38 - ((i + start) % 6) * 6 if x < 20 else 44 - ((i + start) % 6) * 2, kind) for x, start, kind in paths]
        poses.append(dict(bow=False, eyes="happy", dy=-up, flap=-0.9 if up else 0.6, target=7 if up else 6,
                          arms=((-12, -11) if up else (-12, -8), (11, 0 if up else 1)), kick=(-1, 1) if up else (0, 0), hearts=hearts))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
