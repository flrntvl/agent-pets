# Sire Commit, a pixel-art knight with a big helm and glowing eyes who slays bugs.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py sire-commit
import math

from drawing import Frame, Layer as BaseLayer

# ---------------------------------------------------------------- palette
OUT = (24, 22, 38, 255)  # his own outline colour, bluer than the toolkit's
STEEL_D = (74, 84, 108, 255)
STEEL_M = (134, 150, 174, 255)
STEEL_L = (196, 208, 222, 255)
STEEL_H = (240, 245, 250, 255)
GOLD = (236, 184, 64, 255)
GOLD_D = (168, 112, 30, 255)
GOLD_L = (255, 226, 130, 255)
RED = (214, 52, 74, 255)
RED_D = (140, 28, 52, 255)
RED_L = (246, 108, 118, 255)
BLUE = (48, 82, 168, 255)
BLUE_D = (28, 46, 104, 255)
BLUE_L = (86, 128, 214, 255)
SLIT = (12, 12, 22, 255)
EYE = (120, 236, 255, 255)
EYE_C = (230, 255, 255, 255)
EYE_DIM = (40, 70, 110, 255)
BROWN = (110, 66, 36, 255)
BLADE = (226, 234, 242, 255)
BLADE_D = (150, 164, 184, 255)
WHITE = (255, 255, 255, 255)
GREY = (170, 170, 184, 255)
GREY_D = (110, 110, 128, 255)
YELLOW = (255, 230, 90, 255)
CYAN_T = (150, 240, 255, 255)


class Layer(BaseLayer):
    """The toolkit's Layer as the knight was first drawn: pixels truncated rather than rounded,
    slightly different discs, and his own outline colour."""

    def px(self, x, y, c):
        if 0 <= x < self.img.width and 0 <= y < self.img.height:
            self.img.putpixel((int(x), int(y)), c)

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.3:
                    self.px(x, y, c)

    def outlined(self, color=OUT):
        return super().outlined(color)


# ---------------------------------------------------------------- body parts
def draw_cape(cx, top, hip, sway, lift):
    L = Layer()
    bottom = hip + 7 - lift
    pts = [(cx - 7, top + 1), (cx + 7, top + 1), (cx + 8 + sway, bottom), (cx - 8 + sway, bottom)]
    L.poly(pts, BLUE_D)
    L.poly([(cx - 4, top + 2), (cx + 4, top + 2), (cx + 5 + sway, bottom - 1), (cx - 5 + sway, bottom - 1)], BLUE)
    # golden hem
    L.line(cx - 8 + sway, bottom, cx + 8 + sway, bottom, GOLD_D)
    return L.outlined()


def draw_legs(cx, hip, ground, legs):
    """legs: ((dx, lift), (dx, lift)) for the left and right leg."""
    L = Layer()
    for side, (ldx, lift) in zip((-1, 1), legs):
        x0 = cx - 5 + ldx if side < 0 else cx + 1 + ldx
        foot = ground - lift
        L.rect(x0, hip, x0 + 3, foot - 2, STEEL_M)
        L.rect(x0, hip, x0, foot - 2, STEEL_L)
        L.rect(x0 + 3, hip, x0 + 3, foot - 2, STEEL_D)
        # knee guard
        knee = hip + max(2, (foot - hip) // 2 - 1)
        L.rect(x0, knee, x0 + 3, knee + 1, STEEL_L)
        L.px(x0 + 1, knee, STEEL_H)
        # armoured shoe
        foot_x = x0 - 1 if side < 0 else x0
        L.rect(foot_x, foot - 1, foot_x + 4, foot, STEEL_D)
        L.rect(foot_x, foot - 2, foot_x + 3, foot - 2, STEEL_M)
    return L.outlined()


def draw_torso(cx, top, hip):
    L = Layer()
    # breastplate
    L.rect(cx - 6, top, cx + 6, hip, STEEL_M)
    L.rect(cx - 6, top, cx - 5, hip, STEEL_L)
    L.rect(cx + 5, top, cx + 6, hip, STEEL_D)
    # tabard
    L.rect(cx - 3, top + 1, cx + 3, hip + 3, BLUE)
    L.rect(cx - 3, top + 1, cx - 3, hip + 3, GOLD)
    L.rect(cx + 3, top + 1, cx + 3, hip + 3, GOLD)
    L.poly([(cx - 3, hip + 3), (cx + 3, hip + 3), (cx, hip + 5)], BLUE)
    # emblem: an invented four-pointed star
    ey = top + 5
    L.px(cx, ey - 2, GOLD_L)
    L.rect(cx - 1, ey - 1, cx + 1, ey + 1, GOLD)
    L.px(cx, ey, GOLD_L)
    L.px(cx - 2, ey, GOLD)
    L.px(cx + 2, ey, GOLD)
    L.px(cx, ey + 2, GOLD)
    # belt
    L.rect(cx - 6, hip - 1, cx + 6, hip, BROWN)
    L.rect(cx - 1, hip - 1, cx + 1, hip, GOLD)
    # pauldrons
    for s in (-1, 1):
        px0 = cx + s * 7
        L.disc(px0, top + 2, 2.6, STEEL_M)
        L.px(px0 - 1, top + 1, STEEL_H)
        L.px(px0, top + 1, STEEL_L)
    return L.outlined()


def draw_helm(cx, top, eyes, eye_dx, plume_sway):
    """The big helm (his trademark look) and its red plume. Returns (plume, helm) images.
    eyes: on, off (blink), x (knocked out), happy."""
    plume = Layer()
    # plume: a chain of discs from the top of the helm, falling backwards (to the left)
    pts = [(0, -1, 2.4), (-2, -3, 2.4), (-5, -4, 2.2), (-8, -3, 2.0), (-10, -1, 1.6), (-11, 1, 1.2)]
    for i, (x, y, r) in enumerate(pts):
        sw = plume_sway * (i / (len(pts) - 1))
        plume.disc(cx + x + 1, top + y + sw * 0.6, r, RED if i % 2 == 0 else RED_D)
    for i, (x, y, r) in enumerate(pts[:-2]):
        sw = plume_sway * (i / (len(pts) - 1))
        plume.px(cx + x + 1, top + y - 1 + sw * 0.6, RED_L)
    plume_img = plume.outlined()

    L = Layer()
    widths = [10, 14, 16, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 16, 16, 14]
    for i, w in enumerate(widths):
        y = top + i
        x0 = cx - w // 2
        x1 = cx + w // 2 - 1
        L.rect(x0, y, x1, y, STEEL_M)
        L.rect(x0, y, x0 + 1, y, STEEL_L)
        L.rect(x1 - 1, y, x1, y, STEEL_D)
    # highlight
    L.rect(cx - 6, top + 2, cx - 5, top + 5, STEEL_H)
    L.px(cx - 4, top + 2, STEEL_H)
    # golden crest
    L.rect(cx - 1, top, cx, top + 7, GOLD)
    L.rect(cx - 1, top, cx - 1, top + 7, GOLD_L)
    # visor slit
    sy = top + 8
    L.rect(cx - 7, sy, cx + 6, sy + 1, SLIT)
    L.rect(cx - 8, sy + 2, cx + 7, sy + 2, STEEL_D)
    # golden nose guard
    L.rect(cx - 1, sy, cx, sy + 5, GOLD)
    L.rect(cx, sy, cx, sy + 5, GOLD_D)
    # glowing eyes
    ex = eye_dx
    if eyes == "on":
        for x in (cx - 5 + ex, cx + 2 + ex):
            L.rect(x, sy, x + 2, sy + 1, EYE)
            L.px(x + 1, sy, EYE_C)
    elif eyes == "off":  # blink
        for x in (cx - 5 + ex, cx + 2 + ex):
            L.rect(x, sy + 1, x + 2, sy + 1, EYE_DIM)
    elif eyes == "x":
        for x in (cx - 5, cx + 2):
            L.px(x, sy, RED)
            L.px(x + 2, sy, RED)
            L.px(x + 1, sy + 1, RED)
    elif eyes == "happy":
        for x in (cx - 5 + ex, cx + 2 + ex):
            L.px(x, sy + 1, EYE)
            L.px(x + 1, sy, EYE_C)
            L.px(x + 2, sy + 1, EYE)
    # breathing holes
    for i in range(3):
        L.px(cx + 3 + i * 2, sy + 4, SLIT)
        L.px(cx - 5 - i * 2 + 1, sy + 4, SLIT)
    # golden bottom rim
    L.rect(cx - 7, top + 16, cx + 6, top + 16, GOLD_D)
    helm_img = L.outlined()
    return plume_img, helm_img


def draw_shield(x, y):
    """Almond-shaped shield, centred horizontally on x, its top at y."""
    L = Layer()
    L.poly([(x - 5, y), (x + 5, y), (x + 5, y + 7), (x, y + 12), (x - 5, y + 7)], GOLD_D)
    L.poly([(x - 4, y + 1), (x + 4, y + 1), (x + 4, y + 7), (x, y + 11), (x - 4, y + 7)], BLUE)
    L.poly([(x - 4, y + 1), (x, y + 1), (x, y + 11), (x - 4, y + 7)], BLUE_L)
    # golden chevron
    L.line(x - 3, y + 7, x, y + 4, GOLD)
    L.line(x, y + 4, x + 3, y + 7, GOLD)
    L.px(x, y + 3, GOLD_L)
    return L.outlined()


def draw_arm(sx, sy, hx, hy):
    """An arm from the shoulder (sx, sy) to the hand (hx, hy)."""
    L = Layer()
    L.line(sx, sy, hx, hy, STEEL_M, width=3)
    L.line(sx, sy, hx, hy, STEEL_L, width=1)
    L.rect(hx - 1, hy - 1, hx + 1, hy + 1, STEEL_D)
    L.px(hx - 1, hy - 1, STEEL_M)
    return L.outlined()


def draw_sword(hx, hy, angle_deg, length=15):
    """A sword held at (hx, hy). Angle 0 points right, -90 points up."""
    L = Layer()
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    px_, py_ = -uy, ux
    # blade and cross-guard
    gx, gy = hx + ux * 2, hy + uy * 2
    tx, ty = gx + ux * length, gy + uy * length
    L.line(round(gx), round(gy), round(tx), round(ty), BLADE, width=2)
    L.line(round(gx + px_ * 0.6), round(gy + py_ * 0.6), round(tx + px_ * 0.6), round(ty + py_ * 0.6), BLADE_D, width=1)
    L.line(round(gx - px_ * 3), round(gy - py_ * 3), round(gx + px_ * 3), round(gy + py_ * 3), GOLD, width=2)
    # grip and pommel
    bx, by = hx - ux * 2, hy - uy * 2
    L.line(round(hx), round(hy), round(bx), round(by), BROWN, width=2)
    L.disc(round(bx - ux), round(by - uy), 1.2, GOLD)
    return L.outlined()


# ---------------------------------------------------------------- effects
def effects(fx, cx, helm_top):
    """His own effects, placed relative to the helm (cx, helm_top) or at fixed positions:
    ("bubble", n), ("slash", [(x, y), …]), ("spark", [(x, y), …]), ("stars", phase),
    ("smoke", [(x, y, r), …]), ("cloud", dy), ("sweat", dy), ("dust", [(x, y), …]), ("heart", dy)."""
    L = Layer()
    FY = -2  # vertical shift of the effects given in absolute coordinates
    for e in fx:
        kind = e[0]
        if kind == "bubble":
            n = e[1]
            bx, by = cx + 9, helm_top - 6
            L.rect(bx, by, bx + 12, by + 6, WHITE)
            L.px(bx + 1, by + 7, WHITE)
            L.px(bx, by + 8, WHITE)
            for i in range(n):
                L.rect(bx + 2 + i * 4, by + 3, bx + 3 + i * 4, by + 4, OUT)
        elif kind == "slash":
            for i, (x, y) in enumerate(e[1]):
                L.px(x, y + FY, WHITE if i % 2 else CYAN_T)
                L.px(x + 1, y + FY, CYAN_T)
        elif kind == "spark":
            for (x, y) in e[1]:
                y += FY
                L.px(x, y, YELLOW)
                L.px(x - 1, y, GOLD)
                L.px(x + 1, y, GOLD)
                L.px(x, y - 1, GOLD)
                L.px(x, y + 1, GOLD)
        elif kind == "stars":
            phase = e[1]
            for k in range(3):
                ang = phase + k * 2 * math.pi / 3
                x = cx + math.cos(ang) * 9
                y = helm_top - 3 + math.sin(ang) * 2.5
                L.px(round(x), round(y), YELLOW)
                L.px(round(x) + 1, round(y), YELLOW)
                L.px(round(x), round(y) - 1, WHITE)
        elif kind == "smoke":
            for (x, y, r) in e[1]:
                y += FY
                L.disc(x, y, r, GREY)
                L.px(round(x - r / 2), round(y - r / 2), WHITE)
        elif kind == "cloud":
            x, y = cx - 1, helm_top - 8 + e[1]
            for ox, r in ((-4, 2.5), (0, 3.2), (4, 2.5)):
                L.disc(x + ox, y, r, GREY_D)
            L.px(x - 2, y + 4, CYAN_T)
            L.px(x + 2, y + 5, CYAN_T)
        elif kind == "sweat":
            x, y = cx + 10, helm_top + 3 + e[1]
            L.px(x, y, CYAN_T)
            L.rect(x - 1, y + 1, x + 1, y + 2, CYAN_T)
        elif kind == "dust":
            for (x, y) in e[1]:
                L.px(x, y + FY, GREY)
                L.px(x + 1, y + FY, GREY)
        elif kind == "heart":
            x, y = cx + 11, helm_top - 2 + e[1]
            for (ox, oy) in [(0, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (1, 3)]:
                L.px(x + ox, y + oy, RED)
        else:
            raise ValueError(f"unknown effect: {kind}")
    return L.outlined()


# ---------------------------------------------------------------- one pose
def render(p):
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    hip = 38 + dy + crouch
    ttop = hip - 11
    helm_top = ttop - 16 + p.get("helm_dy", 0)
    hcx = cx + p.get("helm_dx", 0)

    F = Frame()

    F.put(draw_cape(cx, ttop, hip, p.get("cape", 0), p.get("cape_lift", 0)))
    F.put(draw_legs(cx, hip, ground, p.get("legs", ((0, 0), (0, 0)))))
    F.put(draw_torso(cx, ttop, hip))

    # shield arm (left of the screen): shield=(dx, dy)
    sx, sy = p.get("shield", (0, 0))
    F.put(draw_arm(cx - 7, ttop + 3, cx - 9 + sx, ttop + 8 + sy))
    F.put(draw_shield(cx - 10 + sx, ttop + 3 + sy))

    # sword arm: ("hand", hand dx, hand dy, angle[, blade length])
    _, hx, hy, ang, *rest = p.get("sword", ("hand", 9, 9, -80))
    hx, hy = cx + hx, ttop + hy
    arm = draw_arm(cx + 7, ttop + 3, hx, hy)
    blade = draw_sword(hx, hy, ang, length=rest[0] if rest else 15)
    sword_front = None
    if p.get("sword_behind_helm"):
        F.put(blade)
        F.put(arm)
    else:
        sword_front = (arm, blade)

    plume, helm = draw_helm(hcx, helm_top, p.get("eyes", "on"), p.get("eye_dx", 0), p.get("plume", 0))
    F.put(plume)
    F.put(helm)

    if sword_front:
        F.put(sword_front[1])
        F.put(sword_front[0])

    if p.get("fx"):
        F.put(effects(p["fx"], hcx, helm_top))
    return F.img


# ---------------------------------------------------------------- animations
REST = ("hand", 9, 10, -95)  # sword held upright, tip up
PLANT = ("hand", 9, 9, 95, 11)  # tip planted in the ground


def idle():
    base = dict(sword=PLANT, shield=(0, 1))
    return [
        dict(base),
        dict(base, helm_dy=1, plume=1, cape=0),
        dict(base, helm_dy=1, plume=2, cape=1),
        dict(base, eyes="off", plume=1),
        dict(base, plume=0, cape=0),
        dict(base, eyes="on", eye_dx=1, plume=-1),
    ]


def run_right():
    frames = []
    cycle = [
        ((-2, 0), (2, 2)), ((-1, 0), (1, 3)), ((0, 1), (0, 2)), ((1, 2), (-1, 0)),
        ((2, 2), (-2, 0)), ((1, 3), (-1, 0)), ((0, 2), (0, 1)), ((-1, 0), (1, 2)),
    ]
    for i, legs in enumerate(cycle):
        bob = -1 if i % 4 in (1, 2) else 0
        frames.append(dict(
            legs=legs, dy=bob, eye_dx=1, cape=-3 - (i % 2), cape_lift=2,
            plume=-1 - (i % 2), sword=("hand", 9, 10, -50 + (i % 2) * 6, 12),
            shield=(1, 0), helm_dy=1 if bob == 0 else 0,
            fx=[("dust", [(14 - (i % 4), 49)])] if i % 4 == 0 else None,
        ))
    return frames


def run_left():
    return [dict(f, flip=True) for f in run_right()]


def waving():
    angles = [-60, -110, -60, -110]
    return [
        dict(sword=("hand", 10, -2 + (i % 2), a), shield=(0, 1), eyes="happy",
             plume=(-1) ** i, fx=[("heart", -i)] if i >= 2 else None)
        for i, a in enumerate(angles)
    ]


def jumping():
    return [
        dict(crouch=3, sword=REST, shield=(0, 2), helm_dy=1, cape=0),
        dict(dy=-4, legs=((0, 2), (0, 2)), sword=("hand", 10, 6, -100), shield=(0, -1), plume=3, cape=2, cape_lift=2, eyes="happy"),
        dict(dy=-4, legs=((-1, 3), (1, 3)), sword=("hand", 10, 4, -105), shield=(0, -2), plume=4, cape=2, cape_lift=3, eyes="happy"),
        dict(dy=-2, legs=((0, 1), (0, 1)), sword=("hand", 10, 7, -95), shield=(0, 0), plume=1, cape=1, cape_lift=1),
        dict(crouch=2, sword=REST, shield=(0, 2), helm_dy=1, fx=[("dust", [(16, 49), (31, 49)])]),
    ]


def failed():
    """He staggers, drops to his knees seeing stars, then sulks under a rain cloud."""
    down = dict(crouch=5, cape_lift=3, sword=("hand", 9, 13, 8, 9), shield=(0, 1), helm_dy=3)
    return [
        dict(sword=REST, shield=(0, 1), eyes="off", fx=[("sweat", 0)]),
        dict(dx=-1, sword=("hand", 9, 10, -60), shield=(-1, 1), helm_dx=-1, fx=[("sweat", 1)]),
        dict(dx=1, sword=("hand", 9, 11, -30, 10), shield=(1, 2), helm_dx=1, eyes="x"),
        dict(crouch=3, cape_lift=1, sword=("hand", 9, 12, 25, 9), shield=(0, 2), helm_dy=2, eyes="x", fx=[("stars", 0.0)]),
        dict(down, eyes="x", plume=3, fx=[("stars", 1.0), ("smoke", [(36, 47, 1.5)])]),
        dict(down, eyes="x", plume=3, fx=[("stars", 2.0), ("smoke", [(37, 45, 2.0)])]),
        dict(down, eyes="off", plume=4, fx=[("cloud", 0), ("stars", 3.0)]),
        dict(down, eyes="off", plume=4, fx=[("cloud", 1)]),
    ]


def waiting():
    """He taps his foot while waiting for your answer."""
    frames = []
    for i in range(6):
        tap = 2 if i % 2 == 0 else 0
        frames.append(dict(
            sword=PLANT, shield=(0, 1), legs=((0, 0), (1, tap)),
            eye_dx=(-1 if i < 3 else 1), plume=(i % 2),
            fx=[("bubble", 1 + i // 2 if i < 5 else 3)],
        ))
    return frames


def running_work():
    """Hard at work: he slays bugs."""
    return [
        dict(sword=("hand", 8, 2, -135), shield=(1, 0), crouch=1, sword_behind_helm=True, plume=-1),
        dict(sword=("hand", 6, -1, -165), shield=(1, -1), sword_behind_helm=True, plume=-2),
        dict(sword=("hand", 9, 5, -35, 10), shield=(1, 0), dx=1, plume=1,
             fx=[("slash", [(29, 10), (33, 12), (36, 15), (38, 19), (39, 23)])]),
        dict(sword=("hand", 9, 11, 25, 9), shield=(1, 1), dx=1, crouch=1, plume=2, cape=-1,
             fx=[("slash", [(35, 15), (38, 20), (39, 25), (38, 30), (36, 34)]), ("spark", [(42, 38)])]),
        dict(sword=("hand", 9, 11, 30, 8), shield=(0, 1), crouch=2, plume=2, fx=[("spark", [(42, 42), (37, 45)])]),
        dict(sword=("hand", 10, 8, -60), shield=(0, 0), crouch=1, plume=0),
    ]


def review():
    """Task done: victory pose, sword raised, golden sparks."""
    UP = ("hand", 10, -1, -80)
    return [
        dict(sword=REST, shield=(0, 1), eyes="happy"),
        dict(sword=UP, shield=(0, 0), eyes="happy", plume=1),
        dict(sword=UP, shield=(0, -1), eyes="happy", dy=-1, plume=2, cape=1, fx=[("spark", [(38, 11)])]),
        dict(sword=UP, shield=(0, 0), eyes="happy", plume=1, fx=[("spark", [(36, 8), (41, 14)])]),
        dict(sword=UP, shield=(0, 0), eyes="happy", fx=[("spark", [(39, 10)])]),
        dict(sword=REST, shield=(0, 1), eyes="happy"),
    ]


ANIMS = [
    ("idle", idle()),
    ("running-right", run_right()),
    ("running-left", run_left()),
    ("waving", waving()),
    ("jumping", jumping()),
    ("failed", failed()),
    ("waiting", waiting()),
    ("running", running_work()),
    ("review", review()),
]
