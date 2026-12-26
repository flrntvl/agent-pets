# Dring, a round alarm clock whose minute hand races around while your agents work.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py dring
import math

from drawing import WHITE, Frame, Layer, fx

NIGHT = (52, 70, 134, 255)
NIGHT_D = (34, 46, 96, 255)
NIGHT_L = (92, 116, 188, 255)
BRASS = (240, 190, 76, 255)
BRASS_D = (186, 128, 44, 255)
BRASS_L = (255, 228, 142, 255)
DIAL = (255, 246, 222, 255)
DIAL_D = (232, 214, 178, 255)
TICK = (190, 164, 124, 255)
FACE = (38, 34, 58, 255)
CHEEK = (250, 164, 150, 255)
MOUTH = (206, 74, 88, 255)
HAND = (196, 124, 40, 255)  # clock hands
HAT = (226, 66, 104, 255)
HAT_D = (168, 40, 80, 255)
HAT_L = (255, 214, 92, 255)
SPRING = (176, 188, 206, 255)


def tip(x, y, minutes, length):
    """Where a clock hand of that length ends, for a position in minutes (0 is 12 o'clock)."""
    a = math.radians(minutes * 6)
    return x + math.sin(a) * length, y - math.cos(a) * length


def face(L, x, y, expr, dx):
    """Eyes, cheeks and mouth on the dial. expr: open, blink, happy, wide, stare, x, sad, sob, blow."""
    ey = y - 1
    for s in (-1, 1):
        ex = x + s * 6 + dx
        if expr in ("open", "stare", "blow"):
            x0 = ex - 2 if s < 0 else ex - 1  # 4 px wide, rounded, with the glint inside
            L.rect(x0 + 1, ey - 2, x0 + 2, ey + 2, FACE)
            L.rect(x0, ey - 1, x0 + 3, ey + 1, FACE)
            L.rect(x0 + 1, ey - 1, x0 + 1, ey, WHITE)
            if expr == "stare":  # raised eyebrows: well?
                L.rect(x0 + 1, ey - 5, x0 + 2, ey - 5, FACE)
                L.px(x0 + (0 if s < 0 else 3), ey - 4, FACE)
        elif expr in ("blink", "sob"):
            L.rect(ex - 1, ey + 1, ex + 1, ey + 1, FACE)
        elif expr == "happy":
            L.rect(ex - 1, ey - 1, ex + 1, ey - 1, FACE)
            for ox in (-2, 2):
                L.rect(ex + ox, ey, ex + ox, ey + 1, FACE)
        elif expr == "wide":
            L.rect(ex - 1, ey - 3, ex + 1, ey + 2, FACE)
            L.rect(ex - 2, ey - 2, ex + 2, ey + 1, FACE)
            L.rect(ex - 1, ey - 2, ex, ey - 1, WHITE)
        elif expr == "x":
            for ox, oy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
                L.px(ex + ox, ey + oy, FACE)
        elif expr == "sad":
            L.rect(ex - 1, ey, ex + 1, ey + 2, FACE)
            L.px(ex - s, ey - 1, FACE)
        if expr not in ("x", "sad", "sob"):
            L.rect(x + s * 8 - (s > 0), y + 3, x + s * 8 + (s < 0), y + 3, CHEEK)
    my = y + 5
    if expr in ("open", "blink"):
        L.px(x - 2, my, FACE)
        L.rect(x - 1, my + 1, x + 1, my + 1, FACE)
        L.px(x + 2, my, FACE)
    elif expr == "happy":
        L.rect(x - 3, my - 1, x + 3, my - 1, FACE)
        L.rect(x - 2, my, x + 2, my + 1, FACE)
        L.rect(x - 1, my + 2, x + 1, my + 2, FACE)
        L.rect(x - 1, my + 1, x + 1, my + 1, MOUTH)
    elif expr == "wide":
        L.rect(x - 1, my, x + 1, my + 2, FACE)
        L.px(x, my + 1, MOUTH)
    elif expr == "blow":
        L.rect(x, my, x + 1, my + 2, FACE)
    elif expr == "stare":
        L.rect(x - 1, my + 1, x + 1, my + 1, FACE)
    else:
        L.px(x - 2, my + 2, FACE)
        L.rect(x - 1, my + 1, x + 1, my + 1, FACE)
        L.px(x + 2, my + 2, FACE)


def streamer(L, x, y, phase):
    """A paper streamer flying behind the hand that holds it, at (x, y)."""
    for i in range(9):
        yy = y + round(math.sin((i + phase) * 0.9) * 1.6)
        L.rect(x - i, yy, x - i, yy + 1, HAT_L if (i // 2) % 2 else HAT)


def party_horn(L, x, y, length):
    """A party horn blown to the right from (x, y): the further it unrolls, the smaller its curl."""
    L.rect(x, y, x + 2, y + 1, HAT_L)
    for i in range(3, length):
        L.rect(x + i, y, x + i, y + 1, HAT_L if i % 4 == 3 else HAT)
    r = 1.2 if length > 14 else 2.2
    L.disc(x + length, y + 1 - r, r, HAT)
    L.px(x + length, y + 1 - r, HAT_L)


def ding(L, cx, cy):
    """Three short strokes on the outer side of each bell: it rings."""
    for s in (-1, 1):
        for x0, y0, x1, y1 in ((12, -21, 13, -22), (16, -17, 18, -18), (16, -13, 18, -13)):
            L.line(cx + s * x0, cy + y0, cx + s * x1, cy + y1, HAT_L)


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    ground = 48 + dy
    cy = 29 + dy + p.get("crouch", 0)

    # --- legs
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        x, foot = cx + s * 7, ground - lift
        L.rect(x - 1, cy + 10, x + 1, foot - 2, BRASS_D)
        L.rect(x - 2 - (s < 0), foot - 2, x + 2 + (s > 0), foot - 1, BRASS)
        L.rect(x - 2 - (s < 0), foot - 1, x + 2 + (s > 0), foot - 1, BRASS_D)
    F.put(L.outlined())

    # --- bells and hammer (or the party hat when it's done, or a broken spring)
    ring = p.get("ring", 0)  # -1 or 1: the bells shake to one side
    L = Layer()
    for s in (-1, 1):
        bx, by = cx + s * 9 + ring, cy - 14 - (ring == s)
        L.line(cx + s * 7, cy - 9, bx, by, BRASS_D, width=2)
        L.disc(bx, by, 4.6, BRASS_D)
        L.disc(bx, by - 0.6, 4, BRASS)
        L.rect(bx - 2, by - 3, bx - 1, by - 2, BRASS_L)
        L.px(bx, by - 3, BRASS_L)
    F.put(L.outlined())
    L = Layer()
    if p.get("hat"):
        for i in range(11):
            half = i // 2
            L.rect(cx - half, cy - 25 + i, cx + half, cy - 25 + i, HAT_L if i % 4 == 3 else HAT)
            L.px(cx + half, cy - 25 + i, HAT_D)
        L.disc(cx, cy - 26, 1, HAT_L)
    elif p.get("spring"):  # (height, sway of the top)
        height, sway = p["spring"]
        for i in range(height):
            x = cx + round(sway * i / height)
            L.rect(x - 1, cy - 14 - i, x + 1, cy - 14 - i, SPRING if i % 2 else NIGHT_D)
        L.rect(cx + sway - 1, cy - 15 - height, cx + sway + 1, cy - 14 - height, BRASS)
    else:
        L.rect(cx, cy - 17, cx, cy - 13, BRASS_D)
        L.rect(cx - 1 + ring * 2, cy - 18, cx + 1 + ring * 2, cy - 17, BRASS)
    F.put(L.outlined())
    if p.get("ding"):
        L = Layer()
        ding(L, cx, cy)
        F.put(L.outlined())

    # --- arms, behind the body: hand positions relative to its centre
    arms = p.get("arms", ((-17, 7), (17, 7)))
    if "streamer" in p:
        L = Layer()
        streamer(L, cx + arms[0][0] - 1, cy + arms[0][1], p["streamer"])
        F.put(L.outlined())
    L = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        L.line(cx + s * 13, cy + 2, cx + ox, cy + oy, BRASS_D, width=2)
        L.disc(cx + ox, cy + oy, 1.3, WHITE)
    F.put(L.outlined())

    # --- body and dial
    L = Layer()
    L.disc(cx, cy, 14, NIGHT_D)
    L.disc(cx - 0.6, cy - 0.8, 13.2, NIGHT)
    for deg in range(195, 262, 5):  # a gleam on the top left of the rim
        a = math.radians(deg)
        L.px(cx + math.cos(a) * 13, cy + math.sin(a) * 13, NIGHT_L)
    L.disc(cx, cy, 11.4, BRASS_D)
    L.disc(cx, cy, 10.6, DIAL_D)
    L.disc(cx, cy - 0.5, 9.9, DIAL)
    for ox, oy in ((0, -9), (9, 0), (0, 9), (-9, 0)):
        L.px(cx + ox, cy + oy, TICK)
    hour, minute = p.get("time", (59, 55))
    for minutes, length in ((hour, 5), (minute, 7.5)):
        L.line(cx, cy, *[round(v) for v in tip(cx, cy, minutes, length)], HAND)
    L.rect(cx - 1, cy, cx + 1, cy, HAND)
    L.rect(cx, cy - 1, cx, cy + 1, HAND)
    face(L, cx, cy, p.get("eyes", "open"), p.get("eye_dx", 0))
    F.put(L.outlined())

    if p.get("horn"):
        L = Layer()
        party_horn(L, cx + 2, cy + 6, p["horn"])
        F.put(L.outlined())
    if p.get("fx"):
        F.put(fx(p["fx"], cx, cy - 8))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    """Tick, tock: the minute hand hesitates, five minutes before twelve."""
    return [
        dict(),
        dict(crouch=1, time=(59, 56)),
        dict(crouch=1),
        dict(eyes="blink", time=(59, 56)),
        dict(),
        dict(time=(59, 56), eye_dx=1),
    ]


def dash(i):
    lift = [(0, 3), (0, 2), (0, 0), (2, 0), (3, 0), (2, 0), (0, 0), (0, 2)][i]
    swing = [3, 2, 0, -2, -3, -2, 0, 2][i]
    return dict(dx=3, lift=lift, dy=-1 if i % 4 in (1, 3) else 0, eye_dx=1, eyes="happy" if i >= 4 else "open",
                arms=((-16, 1 - swing // 2), (15, 5 + swing)), time=(59, 55 + i % 2), streamer=i * 7 / 8,
                fx=[("speed", [(3, 18 + i % 2, 4), (2, 40 - i % 2, 5)])])


def run_right():
    return [dash(i) for i in range(8)]


def run_left():
    return [dict(dash(i), flip=True) for i in range(8)]


def waving():
    """He waves and blows a party horn."""
    return [
        dict(eyes="blow", horn=9, arms=((-17, -5), (17, 9))),
        dict(eyes="blow", horn=12, arms=((-18, -8), (17, 9))),
        dict(eyes="blow", horn=18, arms=((-17, -5), (17, 9)), fx=[("note", 41, 14)]),
        dict(eyes="blow", horn=12, arms=((-18, -8), (17, 9)), fx=[("note", 42, 11)]),
    ]


def jumping():
    """Startled, he rings."""
    return [
        dict(crouch=2, eyes="wide"),
        dict(dy=-3, eyes="wide", ring=-1, ding=True, arms=((-17, -5), (17, -5)), lift=(0, 1)),
        dict(dy=-5, eyes="wide", ring=1, arms=((-17, -8), (17, -8)), lift=(1, 0)),
        dict(dy=-2, eyes="happy", ring=-1, ding=True, arms=((-17, -3), (17, -3))),
        dict(crouch=2, eyes="happy", fx=[("dust", [(11, 47), (37, 47)])]),
    ]


def failed():
    """His spring pops out and his hands droop."""
    down = dict(time=(38, 22), arms=((-16, 10), (16, 10)))
    return [
        dict(eyes="wide", ring=1, dx=1),
        dict(eyes="wide", dy=-1, spring=(9, 0), arms=((-17, -4), (17, -4)), fx=[("spark", [(17, 6), (31, 6)])]),
        dict(down, eyes="x", crouch=1, spring=(5, 2)),
        dict(down, eyes="x", crouch=2, spring=(8, -2)),
        dict(down, eyes="sad", crouch=2, spring=(6, 2)),
        dict(down, eyes="sad", crouch=2, spring=(7, -1)),
        dict(down, eyes="sad", crouch=3, spring=(6, 1)),
        dict(down, eyes="sob", crouch=3, spring=(6, 0)),
    ]


def waiting():
    """Stuck at one minute to twelve, he taps his foot: well?"""
    return [
        dict(eyes="stare", time=(0, 59 if i % 2 else 58), lift=(0, 0 if i % 2 else 3),
             eye_dx=[0, 0, 0, 1, 1, 0][i], fx=[("bubble", 1 + i // 2)])
        for i in range(6)
    ]


def running_work():
    """He trots on the spot while his minute hand races around; his eyes follow it."""
    poses = []
    for i in range(6):
        left = i % 2 == 0
        poses.append(dict(time=(59, i * 10), eye_dx=[0, 1, 1, 0, -1, -1][i], lift=(3, 0) if left else (0, 3),
                          crouch=0 if left else 1, arms=((-17, 2), (17, 7)) if left else ((-17, 7), (17, 2)),
                          fx=[("dust", [(36 if left else 12, 47)])] if i % 3 == 0 else []))
    return poses


def review():
    """Twelve o'clock! The bells ring, the party hat is on, confetti falls."""
    twelve = dict(time=(0, 0), hat=True, eyes="happy")
    poses = []
    for i in range(6):
        up = i % 2 == 1
        # each piece falls 7 px per frame, on both sides of the clock, and starts again from the top
        pieces = [(x + (i + k) % 2, 3 + (y + i * 7) % 42) for k, (x, y) in enumerate(
            ((3, 0), (43, 7), (8, 14), (38, 21), (4, 28), (42, 35), (12, 35), (34, 0)))]
        poses.append(dict(twelve, crouch=0 if up else 1, ring=1 if up else -1, ding=up,
                          arms=((-17, -8), (17, -8)) if up else ((-18, -4), (18, -4)), fx=[("confetti", pieces)]))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
