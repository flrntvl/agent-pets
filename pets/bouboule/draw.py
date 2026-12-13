# Bouboule, a snowman in a top hat and a scarf.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py bouboule
import math

from drawing import INK, WATER, WATER_L, WHITE, Frame, Layer, fx

LINE = (52, 60, 94, 255)  # outline: a cool navy suits the snow better than the warm default
SNOW = (246, 249, 255, 255)
SNOW_S = (204, 218, 240, 255)
SNOW_D = (168, 186, 218, 255)
COAL = INK
COAL_L = (92, 96, 116, 255)
CARROT = (246, 140, 44, 255)
CARROT_D = (204, 96, 32, 255)
CARROT_L = (255, 196, 120, 255)
BLUSH = (250, 170, 190, 255)
HAT = (44, 44, 58, 255)
HAT_L = (84, 86, 108, 255)
SCARF = (40, 150, 160, 255)
SCARF_D = (24, 104, 120, 255)
SCARF_L = (160, 226, 224, 255)
TWIG = (126, 84, 52, 255)
TWIG_D = (92, 60, 38, 255)


def ball(L, x, y, rx, ry):
    """A snowball: shadow at the bottom right, light at the top left."""
    L.ell(x, y, rx, ry, SNOW_S)
    L.ell(x - 1, y - 1, rx - 1, ry - 1, SNOW)
    L.ell(x - rx * 0.45, y - ry * 0.5, rx * 0.25, ry * 0.18, WHITE)


def carrot(L, x, y, s=1):
    """The carrot nose on its own (flying off or lying on the ground), pointing to side s."""
    L.poly([(x - s * 3, y - 1), (x + s * 3, y), (x - s * 3, y + 1)], CARROT)
    L.px(x - s * 2, y - 1, CARROT_L)
    L.px(x, y + 1, CARROT_D)


def spray(L, pts):
    """Specks of snow kicked up, without outline (outlined, two puffs read as a dumbbell at 60 px)."""
    for (x, y) in pts:
        L.rect(x, y, x + 1, y, SNOW_D)
        L.px(x, y - 1, SNOW_S)


def juggle(F, p, front):
    """The snowballs he juggles: (x, y, in_front) each; those going back are hidden behind him."""
    L = Layer()
    for (x, y, in_front) in p.get("juggle", ()):
        if in_front == front:
            ball(L, x, y, 2.4, 2.4)
    F.put(L.outlined(LINE))


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)  # squash on landing: the head sinks into the body
    melt = p.get("melt", 0)      # waiting: he slumps and a puddle spreads
    ground = 48 + dy
    rx, ry = 10 + crouch * 0.5 + melt * 0.7, 8 - crouch * 0.5 - melt * 0.6
    by = ground - ry                            # centre of the body
    hx, hy = cx, ground - 25 + crouch + melt    # centre of the head

    # --- puddle under a melting snowman
    if melt:
        L = Layer()
        L.ell(cx, ground, 11 + melt * 2, 1.6, WATER)
        L.rect(cx + 5, ground, cx + 8 + melt, ground, WATER_L)
        F.put(L.outlined(LINE))

    # --- twig arms, behind the body: tip positions relative to the centre of the body
    arms = p.get("arms", ((-13, -4), (13, -4)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 7, by - 3
        tx, ty = cx + ox, by + oy
        A.line(sx, sy, tx, ty, TWIG)
        # a small fork near the tip, pointing away from the body
        mx, my = sx + (tx - sx) * 0.7, sy + (ty - sy) * 0.7
        fs = 1 if tx >= sx else -1
        A.line(mx, my, mx + fs, my - 2, TWIG)
    F.put(A.outlined(LINE))
    juggle(F, p, front=False)

    # --- body
    L = Layer()
    ball(L, cx, by, rx, ry)
    for y in (round(by) - 3, round(by) + 1):  # two coal buttons
        L.rect(cx, y, cx + 1, y + 1, COAL)
        L.px(cx, y, COAL_L)
    if p.get("drip") is not None:              # melting water running down the body
        y = round(by) - 3 + p["drip"]
        L.px(cx + rx - 2, y, WATER)
        L.rect(cx + rx - 2, y + 1, cx + rx - 1, y + 1, WATER)
    F.put(L.outlined(LINE))

    # --- head
    L = Layer()
    ball(L, hx, hy, 10.5, 10)
    eyes = p.get("eyes", "open")
    edx, edy = p.get("eye_dx", 0), p.get("eye_dy", 0)
    for s in (-1, 1):
        ex, ey = hx + s * 4 + (0 if s < 0 else -1) + edx, hy - 2 + edy
        if eyes in ("open", "wide"):
            L.rect(ex, ey - (1 if eyes == "wide" else 0), ex + 1, ey + 1, COAL)
            L.px(ex, ey - (1 if eyes == "wide" else 0), COAL_L)
        elif eyes == "blink":
            L.rect(ex, ey + 1, ex + 1, ey + 1, COAL)
        elif eyes == "happy":
            L.px(ex - 1, ey + 1, COAL)
            L.rect(ex, ey, ex + 1, ey, COAL)
            L.px(ex + 2, ey + 1, COAL)
        elif eyes == "sad":  # half-closed, drooping to the outside
            L.rect(ex, ey + 1, ex + 1, ey + 1, COAL)
            L.px(ex + (0 if s < 0 else 1), ey + 2, COAL)
        L.rect(hx + s * 7 - (1 if s < 0 else 0), hy + 3, hx + s * 7 + (0 if s < 0 else 1), hy + 3, BLUSH)
    # mouth: coal dots
    mouth = {
        "smile": ((-4, 5), (-2, 6), (0, 6), (2, 5)),
        "flat": ((-3, 6), (-1, 6), (1, 6)),
        "sad": ((-4, 7), (-2, 6), (0, 6), (2, 7)),
    }.get(p.get("mouth", "smile"))
    if mouth:
        for mx, my in mouth:
            L.px(hx + mx, hy + my, COAL)
    elif p.get("mouth") == "open":
        L.rect(hx - 3, hy + 5, hx + 1, hy + 6, COAL)
        L.rect(hx - 2, hy + 7, hx, hy + 7, COAL)
    elif p.get("mouth") == "o":
        L.rect(hx - 2, hy + 5, hx - 1, hy + 6, COAL)
    # carrot nose, pointing right
    if p.get("nose", True):
        L.poly([(hx - 1, hy + 1), (hx + 6, hy + 3), (hx - 1, hy + 3)], CARROT)
        L.px(hx, hy + 1, CARROT_L)
        L.px(hx + 2, hy + 3, CARROT_D)
        L.px(hx + 4, hy + 3, CARROT_D)
    F.put(L.outlined(LINE))

    # --- scarf around the neck, its end hanging on the left (sw: swing, negative = blown back)
    L = Layer()
    L.rect(hx - 9, hy + 9, hx + 9, hy + 11, SCARF)
    for x in range(hx - 8, hx + 9, 3):
        L.px(x, hy + 10, SCARF_L)
    L.rect(hx - 9, hy + 11, hx + 9, hy + 11, SCARF_D)
    sw = p.get("scarf", 0)
    lift = max(0, -sw - 1)  # blown back far enough, the end also lifts
    L.poly([(hx - 7, hy + 11), (hx - 3, hy + 11), (hx - 4 + sw, hy + 18 - lift), (hx - 8 + sw, hy + 18 - lift)], SCARF)
    L.rect(hx - 8 + sw, hy + 16 - lift, hx - 4 + sw, hy + 16 - lift, SCARF_L)
    L.px(hx - 7 + sw, hy + 19 - lift, SCARF_D)
    L.px(hx - 5 + sw, hy + 19 - lift, SCARF_D)
    F.put(L.outlined(LINE))

    # --- top hat
    L = Layer()
    tx, ty = hx + p.get("hat_dx", 0), hy - 9 + p.get("hat_dy", 0)
    L.rect(tx - 9, ty, tx + 9, ty + 1, HAT)
    L.rect(tx - 8, ty, tx + 8, ty, HAT_L)  # lit edge of the brim, so the hat reads on dark backgrounds
    L.rect(tx - 6, ty - 8, tx + 6, ty - 1, HAT)
    L.rect(tx - 6, ty - 3, tx + 6, ty - 2, SCARF)
    L.rect(tx - 5, ty - 7, tx - 4, ty - 4, HAT_L)
    F.put(L.outlined(LINE))

    juggle(F, p, front=True)

    # --- the fallen carrot, snow kicked up
    if p.get("carrot"):
        L = Layer()
        carrot(L, *p["carrot"])
        F.put(L.outlined(LINE))
    if p.get("spray"):
        L = Layer()
        spray(L, p["spray"])
        F.put(L.img)

    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(),
        dict(crouch=1, arms=((-13, -3), (13, -3))),
        dict(crouch=1, arms=((-13, -5), (13, -5)), scarf=1),
        dict(eyes="blink"),
        dict(arms=((-13, -3), (13, -3)), scarf=-1),
        dict(eye_dx=1),
    ]


def glide(i):
    """Dragged: he glides on his base, leaning forward, scarf blown back."""
    return dict(rot=-7, dy=-(i % 2), eye_dx=1, eyes="wide" if i % 4 == 0 else "open", mouth="o",
                arms=((-14, -7 + (i % 2)), (13, -1)), scarf=-3 - (i % 2), hat_dx=-1,
                spray=[(10 - (i % 3), 47), (6 + (i % 2), 45 - (i % 2)), (3, 47 - (i % 2))],
                fx=[("speed", [(2, 24 + (i % 2), 4), (3, 32, 3), (2, 39 - (i % 2), 4)])])


def run_right():
    return [glide(i) for i in range(8)]


def run_left():
    return [dict(glide(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(eyes="happy", mouth="open", arms=((-13, -3), (13 + (i % 2) * 2, -15 + (i % 2) * 2)),
             fx=[("heart", 38, 12 - i)] if i >= 2 else None)
        for i in range(4)
    ]


def jumping():
    return [
        dict(crouch=3, arms=((-13, 0), (13, 0))),
        dict(dy=-3, eyes="wide", mouth="o", arms=((-14, -10), (14, -10)), scarf=1),
        dict(dy=-4, eyes="happy", mouth="open", arms=((-14, -12), (14, -12)), scarf=1),
        dict(dy=-2, arms=((-14, -6), (14, -6))),
        dict(crouch=2, eyes="happy", spray=[(10, 47), (12, 45), (36, 45), (38, 47)]),
    ]


def failed():
    """His carrot nose pops off and lands on the ground; he looks at it, glum."""
    glum = dict(eyes="sad", mouth="sad", nose=False, eye_dy=1, eye_dx=1, arms=((-12, 3), (12, 3)), carrot=(37, 46))
    return [
        dict(eyes="wide", mouth="o", nose=False, carrot=(33, 25), arms=((-14, -8), (14, -8))),
        dict(eyes="wide", mouth="o", nose=False, eye_dx=1, carrot=(37, 34), arms=((-14, -6), (14, -6))),
        dict(eyes="wide", mouth="flat", nose=False, eye_dx=1, eye_dy=1, carrot=(37, 46), spray=[(41, 46), (34, 45)]),
        dict(glum),
        dict(glum, fx=[("sweat", 0)]),
        dict(glum, fx=[("sweat", 2)]),
        dict(glum, eyes="blink"),
        dict(glum),
    ]


def waiting():
    """He melts a little while waiting for your answer."""
    return [
        dict(melt=2, mouth="flat", hat_dx=1, drip=i, arms=((-12, 1), (12, 1)),
             eyes="blink" if i == 4 else "open", fx=[("sweat", i % 3), ("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def juggle_path(t):
    """Where a juggled ball is at time t (0 to 1): up from the left twig, over his head, down into the right
    one (the first three quarters), then back to the left behind him."""
    if t < 0.75:
        a = math.pi * (1 - t / 0.75)
        return (round(24 + 15 * math.cos(a)), round(27 - 21 * math.sin(a)), True)
    return (round(39 - 30 * (t - 0.75) / 0.25), 30, False)


def running_work():
    """He juggles three snowballs, a third of the way apart. Each frame moves them a ninth of the way round, a third
    of the gap between two balls, so the eye follows them forward (a step of 1/6, half the gap, reads as a jitter)."""
    return [
        dict(juggle=[juggle_path((i / 9 + k / 3) % 1) for k in range(3)],
             arms=((-15, -13 + 2 * (i % 2)), (15, -13 + 2 * ((i + 1) % 2))),
             eye_dy=-1, eye_dx=(-1, 0, 1, 1, 0, -1)[i], mouth="o" if i % 3 == 1 else "smile", scarf=(0, 1, 0, -1, 0, 1)[i])
        for i in range(6)
    ]


def review():
    """Task done: his hat pops up in a burst of stars."""
    cheer = dict(eyes="happy", mouth="open", arms=((-14, -12), (14, -12)))
    return [
        dict(cheer, crouch=1, arms=((-14, -8), (14, -8))),
        dict(cheer, hat_dy=-3, fx=[("stars_burst", [(8, 14, True), (40, 22, False)])]),
        dict(cheer, hat_dy=-4, fx=[("stars_burst", [(6, 22, False), (41, 12, True)])]),
        dict(cheer, hat_dy=-2, fx=[("stars_burst", [(9, 11, False), (39, 26, True)])]),
        dict(cheer, crouch=2, arms=((-14, -8), (14, -8))),
        dict(eyes="happy", arms=((-14, -6), (14, -6))),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
