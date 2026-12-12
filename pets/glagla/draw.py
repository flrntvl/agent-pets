# Glagla, a small penguin in a scarf who slides on his belly at full speed.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py glagla
from drawing import WHITE, Frame, Layer, fx

PEN = (40, 48, 76, 255)
PEN_L = (72, 84, 120, 255)
PEN_D = (26, 30, 52, 255)
BELLY = (248, 248, 244, 255)
BELLY_S = (214, 220, 232, 255)
BEAK = (250, 170, 60, 255)
BEAK_D = (214, 120, 40, 255)
MOUTH_IN = (180, 60, 60, 255)
FEET = (250, 160, 60, 255)
EYE = (20, 20, 30, 255)
BLUSH = (250, 160, 180, 255)
SCARF = (220, 60, 70, 255)
SCARF_D = (160, 36, 52, 255)
SCARF_L = (250, 236, 236, 255)
SNOW = (235, 245, 255, 255)
SNOW_B = (170, 210, 245, 255)
ICE = (190, 226, 250, 255)


def snow(L, pts):
    """Snowflakes: a white centre and four pale blue points."""
    for (x, y) in pts:
        L.px(x, y, SNOW)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            L.px(x + ox, y + oy, SNOW_B)


def render_slide(p):
    """Lying on his belly, sliding to the right."""
    F = Frame()
    cx, gy = 22, 44 + p.get("dy", 0)
    L = Layer()
    # feet at the back
    L.ell(cx - 14, gy - 1, 2.2, 1.4, FEET)
    L.ell(cx - 14, gy + 1, 2.2, 1.4, FEET)
    F.put(L.outlined())
    L = Layer()
    L.ell(cx, gy - 2, 14, 6, PEN)
    L.ell(cx + 1, gy + 1, 12, 3, BELLY)
    L.ell(cx - 4, gy - 6, 6, 1.2, PEN_L)
    # head on the right
    hx, hy = cx + 11, gy - 4
    L.ell(hx, hy, 6, 5, PEN)
    L.ell(hx + 2, hy + 1, 3.5, 3, BELLY)
    L.rect(hx + 1, hy - 1, hx + 2, hy, EYE)
    L.px(hx + 1, hy - 1, WHITE)
    L.px(hx + 4, hy + 2, BLUSH)
    # scarf around the neck…
    L.rect(hx - 6, hy - 1, hx - 4, hy + 4, SCARF)
    L.px(hx - 5, hy + 1, SCARF_L)
    F.put(L.outlined())
    # …and its end flapping behind
    L = Layer()
    ph = p.get("phase", 0)
    L.poly([(hx - 6, hy - 1), (hx - 13, hy - 5 + ph), (hx - 14, hy - 3 + ph), (hx - 6, hy + 1)], SCARF)
    L.px(hx - 10, hy - 3 + ph, SCARF_L)
    L.px(hx - 11, hy - 3 + ph, SCARF_L)
    F.put(L.outlined())
    # beak
    L = Layer()
    L.poly([(hx + 5, hy), (hx + 9, hy + 1), (hx + 5, hy + 2)], BEAK)
    L.px(hx + 6, hy + 2, BEAK_D)
    F.put(L.outlined())
    # flipper pressed against the body
    L = Layer()
    L.poly([(cx - 2, gy - 4), (cx - 11, gy - 6 + ph), (cx - 3, gy - 1)], PEN_D)
    F.put(L.outlined())
    # ice
    L = Layer()
    L.rect(4, gy + 4, 44, gy + 4, ICE)
    F.put(L.img)
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


def render(p):
    if p.get("slide"):
        return render_slide(p)
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 35 + dy + min(crouch, 2)

    # --- feet; lift raises each foot
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        L.ell(cx + s * 4 + s * 0.5, ground - 1.2 - lift, 3, 1.4, FEET)
        L.px(cx + s * 4 + s * 2, ground - 1 - lift, BEAK_D)
    F.put(L.outlined())

    # --- flippers: tip positions relative to the body (behind unless flippers_front)
    flips = p.get("flippers", ((-12, 4), (12, 4)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), flips):
        sx, sy = cx + s * 8, by - 4
        tx, ty = cx + ox, by + oy
        A.poly([(sx, sy - 1), (tx, ty), (sx - s * 1, sy + 6)], PEN)
        A.line(sx, sy + 1, tx, ty, PEN_L)
    flip_img = A.outlined()
    if not p.get("flippers_front"):
        F.put(flip_img)

    # --- body
    L = Layer()
    L.ell(cx, by, 10, 12, PEN)
    L.ell(cx - 5, by - 8, 3, 2, PEN_L)
    L.ell(cx, by + 3, 7, 8.5, BELLY)
    L.ell(cx + 4, by + 6, 2.5, 4, BELLY_S)
    # white face mask
    L.ell(cx, by - 6, 7.5, 4.5, BELLY)
    L.rect(cx - 1, by - 11, cx + 1, by - 9, PEN)
    L.px(cx, by - 8, PEN)
    # eyes: open, wide, blink, happy, squeeze, sad, x
    eyes = p.get("eyes", "open")
    edx = p.get("eye_dx", 0)
    for s in (-1, 1):
        ex, ey = cx + s * 3 + edx, by - 7
        if eyes in ("open", "wide"):
            L.rect(ex - 1, ey - 1, ex, ey + (2 if eyes == "wide" else 1), EYE)
            L.px(ex - 1, ey - 1, WHITE)
        elif eyes == "blink":
            L.rect(ex - 1, ey, ex, ey, EYE)
        elif eyes in ("happy", "squeeze"):
            L.px(ex - 2, ey, EYE)
            L.px(ex - 1, ey - 1, EYE)
            L.px(ex, ey - 1, EYE)
            L.px(ex + 1, ey, EYE)
            if eyes == "squeeze":
                L.px(ex - 2 if s > 0 else ex + 1, ey - 1, EYE)
        elif eyes == "sad":
            L.rect(ex - 1, ey, ex, ey, EYE)
            L.line(ex - 2, ey - 2 + (1 if s > 0 else 0), ex + 1, ey - 2 + (0 if s > 0 else 1), EYE)
        elif eyes == "x":
            for ox, oy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
                L.px(ex + ox, ey + oy, EYE)
        L.rect(cx + s * 6 - 1, by - 5, cx + s * 6, by - 5, BLUSH)
    # beak: closed, open, chatter (teeth chattering from the cold)
    beak = p.get("beak", "closed")
    L.poly([(cx - 2, by - 5), (cx + 2, by - 5), (cx, by - 2)], BEAK)
    if beak == "open":
        L.rect(cx - 2, by - 4, cx + 2, by - 4, BEAK_D)
        L.px(cx, by - 3, MOUTH_IN)
    elif beak == "chatter":
        L.rect(cx - 2, by - 4, cx + 2, by - 4, WHITE)
    # scarf
    L.rect(cx - 8, by - 2, cx + 8, by, SCARF)
    for x in range(cx - 7, cx + 8, 3):
        L.px(x, by - 1, SCARF_L)
    L.rect(cx - 8, by, cx + 8, by, SCARF_D)
    F.put(L.outlined())
    # end of the scarf, swaying with "scarf"
    L = Layer()
    sw = p.get("scarf", 0)
    L.poly([(cx + 3, by), (cx + 7, by), (cx + 8 + sw, by + 7), (cx + 4 + sw, by + 7)], SCARF)
    L.rect(cx + 4 + sw, by + 5, cx + 8 + sw, by + 5, SCARF_L)
    L.px(cx + 5 + sw, by + 8, SCARF_D)
    L.px(cx + 7 + sw, by + 8, SCARF_D)
    F.put(L.outlined())

    if p.get("flippers_front"):
        F.put(flip_img)
    if p.get("snow"):
        L = Layer()
        snow(L, p["snow"])
        F.put(L.img)
    if p.get("fx"):
        F.put(fx(p["fx"], cx, by - 7))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(),
        dict(crouch=1, flippers=((-12, 5), (12, 5))),
        dict(crouch=1, flippers=((-13, 3), (13, 3)), scarf=1),
        dict(eyes="blink"),
        dict(flippers=((-12, 5), (12, 5)), scarf=-1),
        dict(eye_dx=1),
    ]


def waddle(i):
    tilt = [6, 3, 0, -3, -6, -3, 0, 3][i]
    lift = [(0, 2), (0, 1), (0, 0), (1, 0), (2, 0), (1, 0), (0, 0), (0, 1)][i]
    return dict(rot=tilt, lift=lift, eye_dx=1, flippers=((-14, -1), (14, -1)), scarf=-2,
                fx=[("speed", [(2, 24 + (i % 2), 4), (3, 33, 3), (2, 40 - (i % 2), 4)])])


def run_right():
    return [waddle(i) for i in range(8)]


def run_left():
    return [dict(waddle(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(flippers=((-12, 4), (14, -10 if i % 2 == 0 else -7)), flippers_front=True, eyes="happy", beak="open",
             fx=[("heart", 36, 8 - i)] if i >= 2 else None)
        for i in range(4)
    ]


def jumping():
    return [
        dict(crouch=3, flippers=((-12, 6), (12, 6))),
        dict(dy=-4, lift=(1, 1), eyes="wide", beak="open", flippers=((-14, -6), (14, -6))),
        dict(dy=-5, lift=(2, 2), eyes="happy", beak="open", flippers=((-14, -8), (14, -8))),
        dict(dy=-2, flippers=((-14, -2), (14, -2))),
        dict(crouch=2, eyes="happy", fx=[("dust", [(15, 47), (33, 47)])]),
    ]


def failed():
    """He slips on the ice and lands on his bottom."""
    return [
        dict(eyes="wide", beak="open", flippers=((-14, -6), (14, -6)), lift=(0, 3)),
        dict(rot=-20, eyes="x", beak="open", flippers=((-14, -8), (14, -4)), lift=(3, 0)),
        dict(crouch=3, eyes="x", flippers=((-13, 2), (13, 2)), fx=[("stars", 0.0)]),
        dict(crouch=3, eyes="x", flippers=((-13, 2), (13, 2)), fx=[("stars", 1.0)]),
        dict(crouch=3, eyes="sad", flippers=((-12, 5), (12, 5)), fx=[("cloud", 0)]),
        dict(crouch=3, eyes="sad", flippers=((-12, 5), (12, 5)), fx=[("cloud", 1)]),
        dict(crouch=3, eyes="blink", flippers=((-12, 5), (12, 5)), fx=[("cloud", 0)]),
        dict(crouch=3, eyes="sad", flippers=((-12, 5), (12, 5)), fx=[("cloud", 1)]),
    ]


def waiting():
    """He shivers in the falling snow while waiting for your answer."""
    flakes = [[(8, 6), (38, 14)], [(9, 10), (37, 18), (20, 3)], [(10, 14), (36, 22), (21, 7)],
              [(9, 18), (37, 26), (20, 11), (40, 5)], [(8, 22), (38, 30), (21, 15), (39, 9)], [(9, 26), (20, 19), (40, 13), (12, 4)]]
    return [
        dict(dx=-1 + (-1) ** i,  # shivering: 0, -2, 0, -2…
             flippers=((-9, 2), (9, 2)), flippers_front=True, eyes="squeeze" if i % 3 == 2 else "open",
             beak="chatter" if i % 2 else "closed", snow=flakes[i], fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He zooms along, sliding on his belly."""
    return [
        dict(slide=True, phase=i % 2, dy=-(i % 2),
             fx=[("speed", [(3, 34 + (i % 2), 4), (3, 39, 5), (3, 43 - (i % 2), 3)]),
                 ("dust", [(7 - (i % 3), 46), (10, 47 - (i % 2))])])
        for i in range(6)
    ]


def review():
    """Task done: a little dance."""
    dance = dict(eyes="happy", beak="open", flippers_front=True)
    return [
        dict(dance, rot=6, lift=(0, 2), flippers=((-14, -8), (12, 5)), fx=[("note", 36, 8)]),
        dict(dance, dy=-2, flippers=((-14, -6), (14, -6)), fx=[("note", 37, 6)]),
        dict(dance, rot=-6, lift=(2, 0), flippers=((-12, 5), (14, -8)), fx=[("note", 10, 8)]),
        dict(dance, dy=-2, flippers=((-14, -6), (14, -6)), fx=[("note", 11, 6)]),
        dict(dance, rot=6, lift=(0, 2), flippers=((-14, -8), (12, 5)), fx=[("note", 37, 7)]),
        dict(eyes="happy", flippers=((-12, 4), (12, 4))),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
