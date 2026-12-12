# Bloup, a small pink axolotl who swims on the spot, blowing bubbles.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py bloup
import math

from drawing import WHITE, Frame, Layer, fx

LINE = (96, 44, 74, 255)  # outline of every body part
SKIN = (248, 176, 200, 255)
SKIN_D = (220, 134, 168, 255)
SKIN_L = (255, 216, 228, 255)
BELLY = (255, 232, 238, 255)
GILL = (232, 92, 146, 255)
GILL_D = (184, 58, 112, 255)
FIN = (255, 200, 218, 255)
EYE = (36, 22, 36, 255)
BLUSH = (244, 120, 150, 255)
BLUSH_S = (236, 76, 110, 255)
SPOT = (226, 150, 182, 255)
MOUTH = (150, 60, 90, 255)


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 40 + dy + min(crouch, 2)
    hcx = cx + p.get("head_dx", 0)
    hcy = 25 + dy + crouch + p.get("head_dy", 0)

    # --- finned tail (on the right, curling up)
    sw = p.get("tail", 0)
    pts = []
    for i in range(9):
        t = i / 8
        pts.append((cx + 5 + t * 9 + sw * 0.8 * t * t, by + 5 - t * 6 - math.sin(t * math.pi) * 2 + sw * 0.3 * t))
    L = Layer()
    for i, (x, y) in enumerate(pts[1:], 1):
        L.disc(x, y - 1.6, 2.3 - i * 0.18, FIN)
        L.disc(x, y + 1.0, 1.8 - i * 0.15, FIN)
    for i, (x, y) in enumerate(pts):
        L.disc(x, y, 2.2 - i * 0.2, SKIN if i % 3 else SKIN_D)
    F.put(L.outlined(LINE))

    # --- hind legs
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        L.ell(cx + s * 4, ground - 1.5 - lift, 2.6, 1.6, SKIN)
        L.px(cx + s * 4 - 1, ground - 1 - lift, SKIN_D)
        L.px(cx + s * 4 + 1, ground - 1 - lift, SKIN_D)
    F.put(L.outlined(LINE))

    # --- body
    L = Layer()
    L.ell(cx, by, 7, 7.5, SKIN)
    L.ell(cx, by + 1, 4.5, 5.5, BELLY)
    L.px(cx - 6, by - 2, SPOT)
    L.px(cx + 5, by + 3, SPOT)
    L.px(cx - 5, by + 4, SPOT)
    F.put(L.outlined(LINE))

    # --- arms: hand positions relative to the body
    arms = p.get("arms", ((-8, 2), (8, 2)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 5, by - 3
        hx, hy = cx + ox, by + oy
        A.line(sx, sy, hx, hy, SKIN, width=2)
        A.disc(hx, hy, 1.4, SKIN)
        A.px(hx + s, hy - 1, SKIN_L)
        A.px(hx + s * 2, hy, SKIN)
    arm_img = A.outlined(LINE)

    # --- gills, 3 on each side; "gills" wiggles them, "droop" lowers them
    wig = p.get("gills", 0)
    droop = p.get("droop", 0)
    L = Layer()
    for s in (-1, 1):
        for k, base_ang in enumerate((-55, -20, 15)):
            ang = math.radians(base_ang + droop * 25 + wig * (6 if k % 2 == 0 else -6))
            x0, y0 = hcx + s * 9, hcy - 4 + k * 3
            x1 = x0 + s * math.cos(ang) * 6
            y1 = y0 + math.sin(ang) * 6
            L.line(x0, y0, x1, y1, GILL, width=2)
            for j in (2, 4):
                t = j / 6
                xx, yy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                L.px(xx + s * 0.5, yy - 1.5, GILL_D)
                L.px(xx - s * 0.5, yy + 1.5, GILL_D)
            L.disc(x1, y1, 1.1, GILL)
    F.put(L.outlined(LINE))

    # --- head
    L = Layer()
    L.ell(hcx, hcy, 12, 8.5, SKIN)
    L.ell(hcx - 3, hcy - 5, 5, 1.6, SKIN_L)
    L.ell(hcx, hcy + 4, 8, 2.6, SKIN_L)
    # eyes: open, wide, blink, happy, sad; eye_dx moves the pupils
    eyes = p.get("eyes", "open")
    edx = p.get("eye_dx", 0)
    for s in (-1, 1):
        ex, ey = hcx + s * 6, hcy - 1
        if eyes in ("open", "wide"):
            L.rect(ex - 1 + edx, ey - 1, ex + edx, ey + 1 if eyes == "wide" else ey, EYE)
            L.px(ex - 1 + edx, ey - 1, WHITE)
        elif eyes == "blink":
            L.rect(ex - 1, ey, ex + 1, ey, EYE)
        elif eyes == "happy":
            L.px(ex - 1, ey, EYE)
            L.px(ex, ey - 1, EYE)
            L.px(ex + 1, ey, EYE)
        elif eyes == "sad":
            L.rect(ex - 1, ey, ex, ey, EYE)
            L.line(ex - 2, ey - 2 + (1 if s > 0 else 0), ex + 1, ey - 2 + (0 if s > 0 else 1), EYE)  # brow
        # cheeks: 0 none, 1 pink, 2 blushing
        blush = p.get("blush", 1)
        if blush:
            bx = hcx + s * 9
            L.rect(bx - 1, hcy + 2, bx + 1, hcy + 2, BLUSH if blush == 1 else BLUSH_S)
            if blush > 1:
                L.rect(bx - 2, hcy + 3, bx + 1, hcy + 3, BLUSH)
                L.px(bx - 1, hcy + 1, BLUSH)
    # mouth: smile, open, o, frown
    mouth = p.get("mouth", "smile")
    my = hcy + 3
    if mouth == "smile":
        L.px(hcx - 4, my - 1, MOUTH)
        L.rect(hcx - 3, my, hcx + 3, my, MOUTH)
        L.px(hcx + 4, my - 1, MOUTH)
    elif mouth == "open":
        L.px(hcx - 4, my - 1, MOUTH)
        L.rect(hcx - 3, my, hcx + 3, my, MOUTH)
        L.px(hcx + 4, my - 1, MOUTH)
        L.rect(hcx - 1, my + 1, hcx + 1, my + 1, MOUTH)
    elif mouth == "o":
        L.rect(hcx - 1, my - 1, hcx + 1, my + 1, MOUTH)
        L.px(hcx, my, SKIN_D)
    elif mouth == "frown":
        L.px(hcx - 3, my + 1, MOUTH)
        L.rect(hcx - 2, my, hcx + 2, my, MOUTH)
        L.px(hcx + 3, my + 1, MOUTH)
    head_img = L.outlined(LINE)

    # arms in front of the head by default
    if p.get("arms_front", True):
        F.put(head_img)
        F.put(arm_img)
    else:
        F.put(arm_img)
        F.put(head_img)
    if p.get("fx"):
        F.put(fx(p["fx"], hcx, hcy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(gills=0, tail=0),
        dict(gills=1, tail=1, crouch=1),
        dict(gills=-1, tail=2, crouch=1),
        dict(gills=0, tail=1, eyes="blink"),
        dict(gills=1, tail=0),
        dict(gills=0, tail=-1, eye_dx=1),
    ]


def swim(i):
    pad = [3, 1, -2, -3, -2, 1, 3, 2][i]
    trail = [(8 - (i % 3), 30 - (i % 4), 2), (5, 37 - (i % 3), 1), (10, 22 + (i % 2), 1)]
    return dict(rot=-12, dy=-2 + (1 if i % 4 in (1, 2) else 0), eye_dx=1, gills=(-1) ** i, tail=-2 + (i % 2) * 2,
                arms=((-9, 1 + pad), (9, 1 - pad)), mouth="o", fx=[("wbubbles", trail)])


def run_right():
    return [swim(i) for i in range(8)]


def run_left():
    return [dict(swim(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(arms=((-8, 2), (11, -8)), eyes="happy", mouth="open", gills=1),
        dict(arms=((-8, 2), (13, -5)), eyes="happy", mouth="open", gills=-1),
        dict(arms=((-8, 2), (11, -8)), eyes="happy", mouth="open", gills=1, fx=[("heart", 37, 6)]),
        dict(arms=((-8, 2), (13, -5)), eyes="happy", mouth="open", gills=-1, fx=[("heart", 38, 4)]),
    ]


def jumping():
    return [
        dict(crouch=3, gills=-1, droop=0.5, arms=((-7, 4), (7, 4))),
        dict(dy=-4, gills=1, droop=-0.6, eyes="wide", mouth="o", arms=((-10, -5), (10, -5)), lift=(1, 1)),
        dict(dy=-5, gills=-1, droop=-0.8, eyes="happy", mouth="open", arms=((-10, -6), (10, -6)), lift=(2, 2)),
        dict(dy=-2, gills=1, droop=-0.3, arms=((-10, -2), (10, -2))),
        dict(crouch=2, eyes="happy", fx=[("wbubbles", [(15, 44, 1), (33, 45, 1)])]),
    ]


def failed():
    """A sweat drop, then he droops under a rain cloud."""
    return [
        dict(eyes="wide", mouth="o", fx=[("sweat", 0)]),
        dict(eyes="sad", mouth="frown", droop=0.5, fx=[("sweat", 1)]),
        dict(eyes="sad", mouth="frown", droop=1, crouch=1, blush=0),
        dict(eyes="sad", mouth="frown", droop=1.4, crouch=2, head_dy=1, blush=0, fx=[("cloud", 0)]),
        dict(eyes="sad", mouth="frown", droop=1.6, crouch=3, head_dy=1, blush=0, fx=[("cloud", 1)]),
        dict(eyes="blink", mouth="frown", droop=1.6, crouch=3, head_dy=1, blush=0, fx=[("cloud", 0)]),
        dict(eyes="sad", mouth="frown", droop=1.6, crouch=3, head_dy=1, blush=0, fx=[("cloud", 1)]),
        dict(eyes="blink", mouth="frown", droop=1.6, crouch=3, head_dy=1, blush=0, fx=[("cloud", 0)]),
    ]


def waiting():
    """He floats, swaying, while waiting for your answer."""
    rot = [0, 5, 8, 5, 0, -4]
    return [
        dict(rot=rot[i], dx=-1, dy=-1 - (i % 2), eye_dx=[-1, -1, 0, 1, 1, 0][i], gills=(-1) ** i, tail=(i % 3) - 1,
             arms=((-9, -1), (9, -1)), fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He swims on the spot, blowing bubbles."""
    out = []
    for i in range(6):
        pad = [3, 0, -3, 3, 0, -3][i]
        b = [(24, 13 - k * 4 - i % 2 * 2, 1 + (k + i) % 2) for k in range(3) if 13 - k * 4 - i % 2 * 2 > 1]
        out.append(dict(dy=-1 if i % 3 == 1 else 0, gills=(-1) ** i, tail=[-2, 0, 2, -2, 0, 2][i], mouth="o",
                        eye_dx=0, arms=((-10, pad), (10, -pad)), lift=(1, 0) if i % 2 else (0, 1),
                        fx=[("wbubbles", b)]))
    return out


def review():
    """Task done: he blushes with pride."""
    base = dict(blush=2, eyes="happy", mouth="open")
    return [
        dict(base, blush=1, arms=((-8, 2), (8, 2))),
        dict(base, arms=((-6, -1), (6, -1)), fx=[("stars_burst", [(9, 16, False)])]),
        dict(base, dy=-2, gills=1, arms=((-10, -5), (10, -5)), fx=[("stars_burst", [(9, 14, True), (40, 15, False)])]),
        dict(base, gills=-1, arms=((-6, -1), (6, -1)), fx=[("stars_burst", [(40, 13, True), (10, 20, False)]), ("heart", 36, 5)]),
        dict(base, dy=-1, gills=1, arms=((-10, -5), (10, -5)), fx=[("stars_burst", [(39, 18, False)]), ("heart", 37, 3)]),
        dict(base, arms=((-6, -1), (6, -1))),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
