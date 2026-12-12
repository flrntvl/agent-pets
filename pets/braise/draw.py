# Braise, a small purple dragon who warms up his coffee with a breath of fire.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py braise
import math

from drawing import GOLD, GOLD_D, INK, ORANGE, RED, WHITE, YELLOW, Frame, Layer, fx

BODY = (138, 96, 200, 255)
BODY_D = (96, 62, 150, 255)
BODY_L = (176, 140, 230, 255)
BELLY = (250, 226, 176, 255)
BELLY_D = (220, 186, 130, 255)
WING = (240, 150, 110, 255)
WING_D = (200, 100, 80, 255)
HORN = (252, 240, 210, 255)
HORN_D = (220, 206, 170, 255)
EYE_W = (255, 255, 255, 255)
PUPIL = (30, 20, 40, 255)
CHEEK = (240, 140, 170, 255)
MOUTH_IN = (120, 40, 60, 255)
MUG = (236, 236, 240, 255)
MUG_D = (190, 190, 204, 255)
MUG_HEART = (230, 90, 110, 255)
COFFEE = (110, 66, 40, 255)
FACE_LINE = INK  # closed eyes, mouth


def flame(L, x0, y0, x1, y1, n=6):
    """A breath of fire from (x0, y0) to (x1, y1), widening and reddening towards the end."""
    for i in range(n + 1):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        r = 0.8 + t * 1.8
        L.disc(x, y, r, RED if t > 0.6 else ORANGE)
        L.disc(x, y, max(0.4, r - 1), ORANGE if t > 0.6 else YELLOW)


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 38 + dy + crouch
    hcx = cx + p.get("head_dx", 0)
    hcy = 21 + dy + crouch + p.get("head_dy", 0)

    # --- wings (behind)
    flap = p.get("wings", 0)  # -3 (down) .. 3 (up)
    L = Layer()
    if not p.get("wings_folded"):
        for s in (-1, 1):
            rx, ry = cx + s * 6, by - 6
            tip = (cx + s * 16, by - 11 - flap)
            mid = (cx + s * 15, by - 4 - flap * 0.4)
            low = (cx + s * 10, by - 1)
            L.poly([(rx, ry), tip, mid, low], WING)
            L.line(rx, ry, tip[0], tip[1], BODY_D)
            L.line(rx, ry + 1, mid[0], mid[1], WING_D)
            L.px(tip[0], tip[1] - 1, BODY_D)
    else:
        for s in (-1, 1):
            L.poly([(cx + s * 6, by - 6), (cx + s * 11, by - 9), (cx + s * 10, by - 1)], WING)
            L.line(cx + s * 6, by - 6, cx + s * 11, by - 9, BODY_D)
    F.put(L.outlined())

    # --- tail (on the right, arrow tip)
    sw = p.get("tail", 0)
    L = Layer()
    pts = []
    for i in range(8):
        t = i / 7
        pts.append((cx + 7 + t * 8 + sw * 0.7 * t * t, by + 6 - t * 7 - math.sin(t * math.pi) * 2))
    for i, (x, y) in enumerate(pts):
        L.disc(x, y, 2.3 - i * 0.2, BODY if i % 2 else BODY_D)
    tx, ty = pts[-1]
    L.poly([(tx - 1, ty), (tx + 2, ty - 4), (tx + 4, ty + 1), (tx + 1, ty + 2)], WING)
    F.put(L.outlined())

    # --- legs
    legs = p.get("legs", "stand")  # stand, sit, tuck (flying)
    L = Layer()
    if legs == "tuck":
        for s in (-1, 1):
            L.ell(cx + s * 4, by + 7, 2.6, 2.2, BODY)
    else:
        spread = 7 if legs == "sit" else 5
        for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
            x = cx + s * spread
            L.ell(x, ground - 2 - lift, 3.4, 2.6, BODY)
            for k in (-1, 0, 1):  # claws
                L.px(x + k * 1.5 + s * 0.5, ground - 1 - lift, HORN)
    F.put(L.outlined())

    # --- body and scaled belly
    L = Layer()
    L.ell(cx, by, 9, 8, BODY)
    L.ell(cx - 5, by + 2, 3, 5, BODY_D)
    L.ell(cx, by + 1, 5.2, 6.5, BELLY)
    for y in range(by - 4, by + 7, 2):
        L.line(cx - 4, y, cx + 4, y, BELLY_D)
    F.put(L.outlined())

    # --- pile of coins (waiting)
    if p.get("coins"):
        L = Layer()
        for (x, y, r) in [(cx - 9, ground - 1, 3), (cx - 3, ground - 2, 3.2), (cx + 4, ground - 1, 3), (cx + 10, ground - 1, 2.6),
                          (cx - 6, ground - 4, 2.6), (cx + 1, ground - 5, 2.8), (cx + 7, ground - 4, 2.4)]:
            L.ell(x, y, r, r * 0.7, GOLD)
            L.px(x - 1, y - 1, YELLOW)
            L.px(x + 1, y, GOLD_D)
        F.put(L.outlined())

    # --- arms: hand positions relative to the body, and the mug
    arms = p.get("arms", ((-9, 0), (9, 0)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 6, by - 4
        hx, hy = cx + ox, by + oy
        A.line(sx, sy, hx, hy, BODY, width=3)
        A.disc(hx, hy, 1.6, BODY_L)
        A.px(hx + s, hy + 1, HORN)
    mug = p.get("mug")
    if mug:
        mx, my = cx + mug[0], by + mug[1]
        A.rect(mx - 2, my - 2, mx + 2, my + 2, MUG)
        A.rect(mx - 2, my + 2, mx + 2, my + 2, MUG_D)
        A.rect(mx - 1, my - 2, mx + 1, my - 2, COFFEE)
        A.px(mx + 3, my - 1, MUG)  # handle
        A.px(mx + 4, my, MUG)
        A.px(mx + 3, my + 1, MUG)
        A.px(mx, my, MUG_HEART)
    arm_img = A.outlined()

    # --- head
    L = Layer()
    for s in (-1, 1):  # horns
        L.poly([(hcx + s * 3, hcy - 6), (hcx + s * 6, hcy - 7), (hcx + s * 7, hcy - 13)], HORN)
        L.px(hcx + s * 5, hcy - 8, HORN_D)
    for s in (-1, 1):  # fin-shaped ears
        L.poly([(hcx + s * 9, hcy - 3), (hcx + s * 9, hcy + 2), (hcx + s * 14, hcy - 5)], WING)
        L.line(hcx + s * 9, hcy - 1, hcx + s * 13, hcy - 4, WING_D)
    L.ell(hcx, hcy, 10, 8, BODY)
    L.ell(hcx - 4, hcy - 4, 3, 1.5, BODY_L)
    L.poly([(hcx - 1, hcy - 8), (hcx + 1, hcy - 8), (hcx, hcy - 11)], WING)  # crest
    # snout and nostrils
    L.ell(hcx, hcy + 4, 6, 3.4, BODY_L)
    L.px(hcx - 2, hcy + 3, BODY_D)
    L.px(hcx + 2, hcy + 3, BODY_D)
    # eyes: open, wide, blink, closed, happy, sad; eye_dx moves the pupils
    eyes = p.get("eyes", "open")
    edx = p.get("eye_dx", 0)
    for s in (-1, 1):
        ex, ey = hcx + s * 5, hcy - 1
        if eyes in ("open", "wide"):
            L.ell(ex, ey, 2.3, 2.7 if eyes == "open" else 3, EYE_W)
            L.rect(ex - 1 + edx, ey - 1, ex + edx, ey + 1, PUPIL)
            L.px(ex - 1 + edx, ey - 1, EYE_W)
        elif eyes == "blink" or eyes == "closed":
            L.line(ex - 2, ey + 1, ex + 2, ey + 1, FACE_LINE)
            if eyes == "closed":
                L.px(ex - 2, ey, FACE_LINE)
                L.px(ex + 2, ey, FACE_LINE)
        elif eyes == "happy":
            L.px(ex - 2, ey + 1, FACE_LINE)
            L.px(ex - 1, ey, FACE_LINE)
            L.px(ex, ey - 1, FACE_LINE)
            L.px(ex + 1, ey, FACE_LINE)
            L.px(ex + 2, ey + 1, FACE_LINE)
        elif eyes == "sad":
            L.ell(ex, ey + 1, 2.2, 1.6, EYE_W)
            L.rect(ex - 0 + edx, ey + 1, ex + 1 + edx, ey + 2, PUPIL)
            L.line(ex - 2, ey - 1 + (1 if s < 0 else 0), ex + 2, ey - 1 + (0 if s < 0 else 1), FACE_LINE)
        L.px(ex + s * 3, hcy + 2, CHEEK)
        L.px(ex + s * 2, hcy + 2, CHEEK)
    # mouth: smile, open, fire, puff, frown
    mouth = p.get("mouth", "smile")
    if mouth == "smile":
        L.px(hcx - 2, hcy + 5, FACE_LINE)
        L.rect(hcx - 1, hcy + 6, hcx + 1, hcy + 6, FACE_LINE)
        L.px(hcx + 2, hcy + 5, FACE_LINE)
        L.px(hcx + 1, hcy + 7, WHITE)  # fang
    elif mouth in ("open", "fire"):
        L.rect(hcx - 2, hcy + 5, hcx + 2, hcy + 7, MOUTH_IN)
        L.px(hcx - 2, hcy + 5, WHITE)
        L.px(hcx + 2, hcy + 5, WHITE)
        if mouth == "fire":
            L.rect(hcx - 1, hcy + 6, hcx + 1, hcy + 6, ORANGE)
    elif mouth == "puff":
        L.rect(hcx - 1, hcy + 6, hcx + 1, hcy + 6, FACE_LINE)
        for s in (-1, 1):
            L.ell(hcx + s * 6, hcy + 4, 2, 1.6, BODY_L)
    elif mouth == "frown":
        L.px(hcx - 2, hcy + 7, FACE_LINE)
        L.rect(hcx - 1, hcy + 6, hcx + 1, hcy + 6, FACE_LINE)
        L.px(hcx + 2, hcy + 7, FACE_LINE)
    head_img = L.outlined()

    if p.get("arms_front"):
        F.put(head_img)
        F.put(arm_img)
    else:
        F.put(arm_img)
        F.put(head_img)

    # --- breath of fire, relative to the head: (x0, y0, x1, y1)
    fl = p.get("flame")
    if fl:
        L = Layer()
        flame(L, hcx + fl[0], hcy + fl[1], hcx + fl[2], hcy + fl[3])
        F.put(L.outlined())

    if p.get("fx"):
        F.put(fx(p["fx"], hcx, hcy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(wings=0, tail=0),
        dict(wings=1, tail=1, crouch=1),
        dict(wings=1, tail=2, crouch=1),
        dict(wings=0, tail=1, eyes="blink"),
        dict(wings=-1, tail=0),
        dict(wings=0, tail=-1, eye_dx=1),
    ]


def fly(i):
    flap = [3, 1, -2, -3, -2, 1, 3, 2][i]
    return dict(dy=-3 + (1 if flap < 0 else 0), legs="tuck", wings=flap, head_dx=1, eye_dx=1, tail=-2,
                arms=((-8, 2), (8, 2)), mouth="smile",
                fx=[("speed", [(1, 24 + (i % 2), 4), (2, 33, 3), (1, 40 - (i % 2), 4)])])


def run_right():
    return [fly(i) for i in range(8)]


def run_left():
    return [dict(fly(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(arms=((-9, 0), (12, -12)), eyes="happy", mouth="open", wings=1),
        dict(arms=((-9, 0), (14, -9)), eyes="happy", mouth="open", wings=2),
        dict(arms=((-9, 0), (12, -12)), eyes="happy", mouth="open", wings=1, fx=[("heart", 38, 5)]),
        dict(arms=((-9, 0), (14, -9)), eyes="happy", mouth="open", wings=2, fx=[("heart", 39, 3)]),
    ]


def jumping():
    return [
        dict(crouch=3, wings=-2, arms=((-8, 3), (8, 3))),
        dict(dy=-4, wings=3, legs="tuck", eyes="wide", mouth="open", arms=((-11, -5), (11, -5))),
        dict(dy=-5, wings=-2, legs="tuck", eyes="happy", mouth="open", arms=((-11, -6), (11, -6))),
        dict(dy=-2, wings=2, arms=((-10, -2), (10, -2))),
        dict(crouch=2, wings=0, eyes="happy", fx=[("dust", [(15, 47), (33, 47)])]),
    ]


def failed():
    """A puff of smoke, then he sits down sulking under a rain cloud."""
    def smoke(k):
        return ("smoke", [(38 + k, 15 - k * 2, 1.5 + k * 0.4), (11 - k, 16 - k * 2, 1.3 + k * 0.4)])

    sulk = dict(eyes="sad", mouth="frown", crouch=3, legs="sit", wings_folded=True, head_dy=1, arms=((-8, 4), (8, 4)))
    return [
        dict(eyes="wide", mouth="puff", arms=((-8, 2), (8, 2))),
        dict(eyes="closed", mouth="open", arms=((-8, 2), (8, 2)), fx=[smoke(0)]),
        dict(eyes="sad", mouth="frown", arms=((-8, 3), (8, 3)), fx=[smoke(1), ("sweat", 0)]),
        dict(eyes="sad", mouth="frown", crouch=2, legs="sit", wings_folded=True, arms=((-8, 4), (8, 4)), fx=[smoke(2)]),
        dict(sulk, fx=[("cloud", 0)]),
        dict(sulk, fx=[("cloud", 1)]),
        dict(sulk, eyes="blink", fx=[("cloud", 0)]),
        dict(sulk, eyes="blink", fx=[("cloud", 1)]),
    ]


def waiting():
    """He dozes on his pile of coins while waiting for your answer."""
    return [
        dict(crouch=2, legs="sit", coins=True, wings_folded=True, eyes="closed", mouth="smile",
             head_dy=(i % 2), tail=(i % 3) - 1, arms=((-6, 4), (6, 4)),
             fx=[("zzz", (i % 3)), ("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He warms up his coffee with a small breath of fire."""
    base = dict(arms=((-9, 1), (11, -3)), mug=(12, -4), head_dx=1, eye_dx=1)
    return [
        dict(base, mouth="smile"),
        dict(base, mouth="puff", eyes="closed", wings=1),
        dict(base, mouth="fire", eyes="closed", flame=(6, 5, 11, 9), wings=2),
        dict(base, mouth="fire", eyes="wide", flame=(6, 5, 12, 10), wings=2),
        dict(base, mouth="smile", eyes="happy", fx=[("steam", 36, 28, 0)]),
        dict(base, mouth="smile", eyes="happy", fx=[("steam", 36, 28, 1)]),
    ]


def review():
    """Task done: fireworks."""
    C1, C2, C3 = (255, 90, 110, 255), (90, 200, 255, 255), (255, 210, 70, 255)
    base = dict(arms=((-12, -8), (12, -8)), eyes="happy", mouth="open", wings=2)
    return [
        dict(base, mouth="puff", eyes="closed", arms=((-9, 0), (9, 0)), wings=0),
        dict(base, fx=[("burst", 9, 10, 1, C1)]),
        dict(base, wings=3, fx=[("burst", 9, 10, 3, C1), ("burst", 39, 8, 1, C2)]),
        dict(base, wings=1, fx=[("burst", 9, 10, 5, C1), ("burst", 39, 8, 3, C2), ("burst", 24, 5, 1, C3)]),
        dict(base, wings=3, fx=[("burst", 39, 8, 5, C2), ("burst", 24, 5, 3, C3)]),
        dict(base, wings=1, fx=[("burst", 24, 5, 4, C3)]),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
