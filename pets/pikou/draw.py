# Pikou, a small hedgehog who waters his potted plant while your agents work.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py pikou
import math

from drawing import INK, WATER, WATER_L, WHITE, YELLOW, Frame, Layer, fx

SPINE = (132, 92, 64, 255)
SPINE_D = (90, 60, 44, 255)
SPINE_L = (190, 148, 106, 255)
FACE = (252, 230, 196, 255)
FACE_D = (226, 192, 150, 255)
SNOUT = (255, 242, 222, 255)
SKIN = (232, 166, 136, 255)  # ears, hands, feet
SKIN_D = (196, 124, 104, 255)
EYE = (34, 24, 30, 255)
NOSE = (44, 30, 34, 255)
CHEEK = (244, 146, 164, 255)
CAN = (92, 174, 204, 255)
CAN_D = (56, 124, 162, 255)
CAN_L = (168, 222, 240, 255)
POT = (206, 112, 72, 255)
POT_D = (158, 78, 50, 255)
POT_L = (236, 152, 106, 255)
SOIL = (92, 62, 46, 255)
LEAF = (112, 188, 92, 255)
LEAF_D = (70, 140, 66, 255)
LEAF_DRY = (176, 160, 92, 255)  # wilted leaves
PETAL = (250, 128, 168, 255)
PETAL_L = (255, 190, 210, 255)
FACE_LINE = INK  # closed eyes, mouth

POT_X = 40  # the potted plant stands on the right, its centre here


def spines(L, cx, cy, rx, ry, a0=150, a1=390, n=12, depth=5, grooves=True):
    """A fan of spines around (cx, cy), from angle a0 to a1 (degrees, 0 = right, 90 = down), light-tipped."""
    pts = [(cx, cy)]
    tips = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        tip = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        pts.append(tip)
        tips.append(tip)
        if i < n:
            b = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
            pts.append((cx + (rx - depth) * math.cos(b), cy + (ry - depth) * math.sin(b)))
    L.poly(pts, SPINE)
    for i, (x, y) in enumerate(tips):  # a dark groove towards every other tip, a light tip on each
        if grooves and i % 2:
            L.line(cx + (x - cx) * 0.62, cy + (y - cy) * 0.62, cx + (x - cx) * 0.86, cy + (y - cy) * 0.86, SPINE_D)
        L.px(cx + (x - cx) * 0.93, cy + (y - cy) * 0.93, SPINE_L)


def can(L, x, y, mode="level", s=1):
    """Watering can held by its handle at (x, y); its spout points to side s. mode: level, pour, empty (upside down)."""
    if mode == "empty":  # turned upside down, shaken: body above the hand, spout pointing down
        L.rect(x - 2, y - 7, x + 5, y - 2, CAN)
        L.rect(x - 1, y - 6, x - 1, y - 3, CAN_L)
        L.rect(x + 5, y - 7, x + 5, y - 2, CAN_D)
        L.line(x + 5, y - 4, x + 8, y, CAN, width=2)
        L.rect(x + 7, y, x + 9, y + 1, CAN_D)  # the rose, pointing down
        L.line(x - 1, y - 1, x + 4, y - 1, CAN_D)  # handle
        return (x + 8, y + 1)
    bx0, by0 = x - 2, y + 1
    L.rect(bx0, by0, bx0 + 7, by0 + 6, CAN)
    L.rect(bx0 + 1, by0 + 1, bx0 + 1, by0 + 4, CAN_L)
    L.rect(bx0, by0 + 6, bx0 + 7, by0 + 6, CAN_D)
    L.rect(bx0 + 7, by0, bx0 + 7, by0 + 6, CAN_D)
    L.line(bx0 + 1, by0 - 1, bx0 + 6, by0 - 1, CAN_D)  # handle, under the hand
    sx = bx0 + 7 if s > 0 else bx0
    tip = (sx + 4 * s, by0 - 1) if mode == "level" else (sx + 4 * s, by0 + 5)
    L.line(sx, by0 + 3, tip[0], tip[1], CAN, width=2)
    L.rect(tip[0] - 1, tip[1] - 1, tip[0] + 1, tip[1] + 1, CAN_D)  # the rose
    return tip


def plant(L, ground, stage):
    """The potted plant on the right. stage: 0 sprout, 1 leaves, 2 bud, 3 open flower, "wilt"."""
    x = POT_X
    top = ground - 6
    L.poly([(x - 4, top + 1), (x + 4, top + 1), (x + 3, ground), (x - 3, ground)], POT)
    L.rect(x - 5, top - 1, x + 5, top, POT_L)  # rim
    L.rect(x - 5, top, x + 5, top, POT)
    L.line(x + 3, top + 2, x + 2, ground - 1, POT_D)
    L.line(x - 3, top - 1, x + 3, top - 1, SOIL)
    if stage == "wilt":
        L.line(x, top - 2, x + 1, top - 6, LEAF_DRY)
        L.line(x + 1, top - 6, x + 3, top - 5, LEAF_DRY)
        L.ell(x - 2, top - 3, 1.6, 1, LEAF_DRY)
        L.px(x + 4, top - 4, LEAF_DRY)
        return
    h = (3, 7, 10, 11)[stage]
    L.line(x, top - 1, x, top - h, LEAF_D)
    if stage >= 1:
        L.ell(x - 2.5, top - 4, 2.2, 1.2, LEAF)
        L.ell(x + 2.5, top - 6, 2.2, 1.2, LEAF)
        L.px(x - 3, top - 4, LEAF_D)
        L.px(x + 3, top - 6, LEAF_D)
    else:
        L.px(x - 1, top - 3, LEAF)
        L.px(x + 1, top - 3, LEAF)
    if stage == 2:
        L.ell(x, top - h - 1, 1.5, 2, PETAL)
        L.px(x, top - h, LEAF)
    elif stage == 3:
        fy = top - h - 2
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)):
            L.disc(x + ox, fy + oy, 1.3, PETAL)
        L.px(x - 1, fy - 2, PETAL_L)
        L.disc(x, fy, 1.1, YELLOW)


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 37 + dy + crouch
    hcx = cx + p.get("head_dx", 0)
    hcy = 23 + dy + crouch + p.get("head_dy", 0)

    # --- potted plant (on the ground, not moving with the jump)
    if "plant" in p:
        L = Layer()
        plant(L, 48, p["plant"])
        F.put(L.outlined())

    # --- spines: the back of the hedgehog, a crown around the head and shorter ones along the body
    puff = p.get("puff", 0)  # spines bristling, 0 .. 2
    L = Layer()
    spines(L, cx, by - 1, 10.5 + puff, 9 + puff, n=6, depth=3, grooves=False)
    spines(L, hcx, hcy + 3, 14 + puff, 14 + puff)
    F.put(L.outlined())

    # --- feet
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        L.ell(cx + s * 4, ground - 2 - lift, 2.8, 1.8, SKIN)
        L.px(cx + s * 4 + s, ground - 1 - lift, SKIN_D)
    F.put(L.outlined())

    # --- body: a light belly
    L = Layer()
    L.ell(cx, by, 7.5, 7, FACE_D)
    L.ell(cx, by + 1, 5.5, 5.5, FACE)
    F.put(L.outlined())

    # --- arms: hand positions relative to the body; the right hand may hold the can
    arms = p.get("arms", ((-8, 2), (8, 2)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 5, by - 3
        hx, hy = cx + ox, by + oy
        A.line(sx, sy, hx, hy, FACE_D, width=2)
        A.disc(hx, hy, 1.4, SKIN)
    tip = None
    held = p.get("can")
    if held:
        hx, hy = cx + arms[1][0], by + arms[1][1]
        tip = can(A, hx, hy, held)
        A.disc(hx, hy, 1.4, SKIN)  # the hand over the handle
    arm_img = A.outlined()

    # --- head
    L = Layer()
    L.ell(hcx, hcy, 9, 7.5, FACE)
    # spines over the top of the head, coming down in two points at the sides of the face
    cap = [(hcx - 9.5, hcy - 1), (hcx - 7, hcy - 2), (hcx - 4, hcy - 5), (hcx, hcy - 4), (hcx + 4, hcy - 5),
           (hcx + 7, hcy - 2), (hcx + 9.5, hcy - 1), (hcx + 9, hcy - 8), (hcx - 9, hcy - 8)]
    L.poly(cap, SPINE)
    for x in (-7, 7):
        L.px(hcx + x, hcy - 3, SPINE_L)
    L.line(hcx - 4, hcy - 7, hcx - 4, hcy - 6, SPINE_D)
    L.line(hcx + 4, hcy - 7, hcx + 4, hcy - 6, SPINE_D)
    for s in (-1, 1):  # small round ears, poking out of the spines
        L.disc(hcx + s * 8, hcy - 7, 2, SKIN)
        L.px(hcx + s * 8, hcy - 7, SKIN_D)
    # snout and nose
    L.ell(hcx, hcy + 3.5, 3.2, 2.2, SNOUT)
    nose_dy = p.get("nose", 0)
    L.rect(hcx - 1, hcy + 1 + nose_dy, hcx + 1, hcy + 2 + nose_dy, NOSE)
    L.px(hcx - 1, hcy + 1 + nose_dy, (120, 100, 110, 255))
    # eyes: open, wide, blink, closed, happy, sad; eye_dx moves the pupils
    eyes = p.get("eyes", "open")
    edx = p.get("eye_dx", 0)
    for s in (-1, 1):
        ex, ey = hcx + s * 4, hcy
        if eyes == "open":
            L.ell(ex + edx, ey, 1.4, 1.9, EYE)
            L.px(ex + edx - 1, ey - 1, WHITE)
        elif eyes == "wide":  # a little taller and rounder, two highlights
            L.rect(ex + edx - 1, ey - 2, ex + edx + 1, ey + 1, EYE)
            L.px(ex + edx - 1, ey - 2, WHITE)
            L.px(ex + edx, ey - 1, WHITE)
        elif eyes in ("blink", "closed"):
            L.line(ex - 1, ey + 1, ex + 1, ey + 1, FACE_LINE)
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
            L.ell(ex + edx, ey + 1, 1.3, 1.5, EYE)
            L.line(ex - 2, ey - 1 + (1 if s < 0 else 0), ex + 2, ey - 1 + (0 if s < 0 else 1), FACE_LINE)
        L.px(hcx + s * 6, hcy + 3, CHEEK)
        L.px(hcx + s * 7, hcy + 3, CHEEK)
    # mouth, under the nose: smile, open, frown
    mouth = p.get("mouth", "smile")
    if mouth == "smile":
        L.px(hcx - 1, hcy + 4, FACE_LINE)
        L.px(hcx, hcy + 5, FACE_LINE)
        L.px(hcx + 1, hcy + 4, FACE_LINE)
    elif mouth == "open":
        L.rect(hcx - 1, hcy + 4, hcx + 1, hcy + 5, (130, 50, 64, 255))
    elif mouth == "frown":
        L.px(hcx - 1, hcy + 5, FACE_LINE)
        L.px(hcx, hcy + 4, FACE_LINE)
        L.px(hcx + 1, hcy + 5, FACE_LINE)
    head_img = L.outlined()

    F.put(head_img)
    F.put(arm_img)

    # --- water drops from the can's spout
    if tip and p.get("drops"):
        L = Layer()
        for ox, oy in p["drops"]:
            L.px(tip[0] + ox, tip[1] + oy, WATER)
            L.px(tip[0] + ox, tip[1] + oy - 1, WATER_L)
        F.put(L.img)  # drops stay without outline, like the shared water effects

    if p.get("fx"):
        F.put(fx(p["fx"], hcx, hcy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(),
        dict(crouch=1),
        dict(crouch=1, nose=-1),
        dict(eyes="blink"),
        dict(),
        dict(eye_dx=1),
    ]


def run(i):
    """Trotting on his small feet, spines bouncing."""
    up = i % 4 in (1, 2)
    step = i % 4 < 2
    return dict(dy=-1 if up else 0, lift=(2, 0) if step else (0, 2), head_dx=1, eye_dx=1, mouth="open" if up else "smile",
                arms=((-7, 4), (8, 0)) if step else ((-8, 0), (7, 4)), puff=1 if up else 0,
                fx=[("speed", [(2, 26 + (i % 2), 4), (3, 34, 3), (2, 41 - (i % 2), 4)])])


def run_right():
    return [run(i) for i in range(8)]


def run_left():
    return [dict(run(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(arms=((-8, 2), (11, -11)), eyes="happy", mouth="open"),
        dict(arms=((-8, 2), (13, -8)), eyes="happy", mouth="open"),
        dict(arms=((-8, 2), (11, -11)), eyes="happy", mouth="open", fx=[("heart", 38, 8)]),
        dict(arms=((-8, 2), (13, -8)), eyes="happy", mouth="open", fx=[("heart", 39, 6)]),
    ]


def jumping():
    """A hop, spines bristling."""
    return [
        dict(crouch=3, arms=((-7, 4), (7, 4))),
        dict(dy=-4, puff=2, lift=(2, 2), eyes="wide", mouth="open", arms=((-10, -5), (10, -5))),
        dict(dy=-5, puff=2, lift=(2, 2), eyes="happy", mouth="open", arms=((-10, -6), (10, -6))),
        dict(dy=-2, puff=1, arms=((-9, -2), (9, -2))),
        dict(crouch=2, eyes="happy", fx=[("dust", [(14, 47), (34, 47)])]),
    ]


def failed():
    """His plant wilts: he stares at it, then sulks under a rain cloud."""
    look = dict(dx=-5, head_dx=1, eye_dx=1)
    sulk = dict(dx=-5, plant="wilt", eyes="sad", mouth="frown", crouch=2, head_dy=1, arms=((-6, 4), (6, 4)))
    return [
        dict(look, plant=1),
        dict(look, plant="wilt", eyes="wide", mouth="open"),
        dict(look, plant="wilt", eyes="wide", mouth="open", fx=[("sweat", 0)]),
        dict(look, plant="wilt", eyes="sad", mouth="frown", fx=[("sweat", 1)]),
        dict(sulk, fx=[("cloud", 0)]),
        dict(sulk, fx=[("cloud", 1)]),
        dict(sulk, eyes="blink", fx=[("cloud", 0)]),
        dict(sulk, eyes="blink", fx=[("cloud", 1)]),
    ]


def waiting():
    """The can is empty: he turns it upside down, shakes it, then waits for you."""
    base = dict(dx=-5, plant=1)
    hold = dict(base, arms=((-7, 3), (8, -1)), can="level")
    return [
        dict(base, arms=((-7, 3), (13, -7)), can="empty", head_dx=1, eye_dx=1, eyes="wide", mouth="open"),
        dict(base, arms=((-7, 3), (13, -9)), can="empty", head_dx=1, eye_dx=1, eyes="wide", mouth="open", drops=[(0, 2)]),
        dict(hold, mouth="frown", fx=[("bubble", 1)]),
        dict(hold, fx=[("bubble", 2)]),
        dict(hold, crouch=1, fx=[("bubble", 3)]),
        dict(hold, eyes="blink", fx=[("bubble", 3)]),
    ]


def running_work():
    """He waters his plant."""
    drops = [[(1, 2), (2, 4)], [(1, 3), (2, 5), (0, 1)], [(2, 4), (1, 2)], [(1, 2), (2, 4)], [(1, 3), (2, 5), (0, 1)],
             [(2, 4), (1, 2)]]
    return [dict(dx=-5, plant=1, arms=((-7, 3), (8, -7)), can="pour", drops=drops[i], head_dx=1, eye_dx=1,
                 eyes="happy" if i in (3, 4) else "open", crouch=i % 2)
            for i in range(6)]


def review():
    """Task done: his plant blooms, and he cheers with his free arm."""
    hold = dict(dx=-5, arms=((-7, 3), (8, -1)), can="level")
    cheer = dict(hold, plant=3, arms=((-11, -9), (8, -1)), eyes="happy", mouth="open")
    return [
        dict(hold, plant=2, head_dx=1, eye_dx=1, eyes="wide"),
        dict(hold, plant=3, head_dx=1, eye_dx=1, eyes="wide", mouth="open", fx=[("stars_burst", [(40, 24, True)])]),
        dict(cheer, dy=-1, arms=((-12, -6), (8, -1)), fx=[("stars_burst", [(35, 23, False), (43, 28, False)]), ("heart", 6, 10)]),
        dict(cheer, fx=[("stars_burst", [(42, 22, True)]), ("heart", 5, 8)]),
        dict(cheer, dy=-1, arms=((-12, -6), (8, -1)), fx=[("stars_burst", [(35, 23, False), (43, 28, False)]), ("heart", 6, 10)]),
        dict(cheer, fx=[("stars_burst", [(42, 22, True)]), ("heart", 5, 8)]),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
