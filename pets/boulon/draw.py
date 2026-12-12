# Boulon, a small maintenance robot with a screen for a face.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py boulon
from drawing import TRANSPARENT, WHITE, Frame, Layer, fx

STEEL = (150, 168, 190, 255)
STEEL_D = (96, 112, 136, 255)
STEEL_L = (204, 218, 232, 255)
ACCENT = (250, 196, 60, 255)
ACCENT_D = (200, 140, 30, 255)
SCREEN = (22, 34, 48, 255)
SCREEN_GLARE = (60, 80, 100, 255)
PANEL = (60, 72, 90, 255)
JOINT = (70, 80, 98, 255)
# Colour of the face on the screen, set by the pose's "tint" (and of the antenna light, "antenna").
TINTS = {"cyan": (110, 232, 255, 255), "orange": (255, 168, 60, 255), "green": (120, 240, 140, 255), "red": (255, 90, 90, 255)}
BTN_R = (240, 80, 90, 255)
BTN_G = (110, 220, 130, 255)
BTN_G_OFF = (80, 120, 90, 255)
WRENCH = (186, 196, 210, 255)
CRATE = (176, 120, 70, 255)
CRATE_D = (126, 82, 46, 255)
CRATE_L = (200, 150, 96, 255)


def face(L, hcx, hcy, expr, tint, dx):
    """Eyes and mouth on the screen. expr: open, blink, happy, x, sad, wide, question."""
    c = TINTS[tint]
    y = hcy - 1
    for s in (-1, 1):
        x = hcx + s * 4 - 1 + dx
        if expr == "open":
            L.rect(x, y - 2, x + 2, y + 1, c)
            L.px(x, y - 2, WHITE)
        elif expr == "blink":
            L.rect(x, y + 1, x + 2, y + 1, c)
        elif expr == "happy":
            L.px(x, y, c)
            L.px(x + 1, y - 1, c)
            L.px(x + 2, y, c)
        elif expr == "x":
            for ox, oy in ((0, -2), (2, -2), (1, -1), (0, 0), (2, 0)):
                L.px(x + ox, y + oy, c)
        elif expr == "sad":
            L.rect(x, y, x + 2, y + 1, c)
            L.px(x + (2 if s < 0 else 0), y - 1, c)
        elif expr == "wide":
            L.rect(x - 1, y - 2, x + 3, y + 1, c)
            L.rect(x + 1, y - 1, x + 2, y, SCREEN)
        elif expr == "question":  # a "?" for the left eye, an open right eye
            if s < 0:
                L.rect(x, y - 2, x + 2, y - 2, c)
                L.px(x + 2, y - 1, c)
                L.px(x + 1, y, c)
                L.px(x + 1, y + 2, c)
            else:
                L.rect(x, y - 2, x + 2, y + 1, c)
                L.px(x, y - 2, WHITE)
    mouth = {"open": "smile", "blink": "smile", "happy": "big", "x": "zig", "sad": "flat", "wide": "o", "question": "flat"}[expr]
    my = hcy + 3
    if mouth == "smile":
        L.px(hcx - 2, my, c)
        L.rect(hcx - 1, my + 1, hcx + 1, my + 1, c)
        L.px(hcx + 2, my, c)
    elif mouth == "big":
        L.rect(hcx - 2, my, hcx + 2, my, c)
        L.rect(hcx - 1, my + 1, hcx + 1, my + 1, c)
    elif mouth == "flat":
        L.rect(hcx - 1, my + 1, hcx + 1, my + 1, c)
    elif mouth == "o":
        L.rect(hcx - 1, my, hcx + 1, my + 1, c)
    elif mouth == "zig":
        for i, oy in enumerate((1, 0, 1, 0, 1)):
            L.px(hcx - 2 + i, my + oy, c)


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 37 + dy + crouch
    hcx = cx + p.get("head_dx", 0)
    hcy = 19 + dy + crouch + p.get("head_dy", 0)
    tint = p.get("tint", "cyan")
    lit = p.get("blink_on", True)  # antenna light and green button on

    # --- crate to repair (on the ground, on the right)
    if p.get("crate"):
        L = Layer()
        x0, y0 = cx + 12, ground - 7
        L.rect(x0, y0, x0 + 8, ground - 1, CRATE)
        L.rect(x0, y0, x0 + 8, y0, CRATE_L)
        L.line(x0, y0, x0 + 8, ground - 1, CRATE_D)
        L.rect(x0 + 3, y0 - 2, x0 + 5, y0 - 1, STEEL_D)  # bolt
        L.px(x0 + 4, y0 - 3, STEEL_L)
        F.put(L.outlined())

    # --- legs, as springs when "spring" is set
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        x = cx + s * 4
        top = by + 6
        foot = ground - lift
        if p.get("spring"):
            for yy in range(top, foot - 2):
                L.px(x - 1 + (yy % 2) * 2, yy, STEEL_L)
                L.px(x, yy, STEEL_D)
        else:
            L.rect(x - 1, top, x + 1, foot - 3, JOINT)
        L.rect(x - 3, foot - 3, x + 3, foot - 1, STEEL)
        L.rect(x - 3, foot - 3, x + 3, foot - 3, STEEL_L)
        L.rect(x - 3, foot - 1, x + 3, foot - 1, STEEL_D)
    F.put(L.outlined())

    # --- torso
    L = Layer()
    L.rect(cx - 8, by - 6, cx + 8, by + 6, STEEL)
    L.rect(cx - 8, by - 6, cx + 8, by - 5, STEEL_L)
    L.rect(cx - 8, by + 5, cx + 8, by + 6, STEEL_D)
    L.rect(cx - 8, by - 6, cx - 7, by + 6, STEEL_L)
    L.rect(cx + 7, by - 6, cx + 8, by + 6, STEEL_D)
    # panel, buttons and yellow stripe
    L.rect(cx - 5, by - 3, cx + 5, by + 3, STEEL_D)
    L.rect(cx - 4, by - 2, cx + 4, by + 2, PANEL)
    L.disc(cx - 2, by - 1, 0.8, BTN_R)
    L.disc(cx + 2, by - 1, 0.8, BTN_G if tint != "orange" or lit else BTN_G_OFF)
    L.rect(cx - 2, by + 1, cx + 2, by + 1, ACCENT)
    for k in range(-8, 9, 4):
        L.rect(cx + k, by + 4, cx + k + 1, by + 4, ACCENT)
    L.rect(cx - 3, by - 8, cx + 3, by - 7, JOINT)  # neck
    F.put(L.outlined())

    # --- arms (tubes and claws): hand positions relative to the body; wrench in the right hand
    arms = p.get("arms", ((-11, 3), (11, 3)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 9, by - 4
        hx, hy = cx + ox, by + oy
        A.line(sx, sy, hx, hy, STEEL_D, width=3)
        A.line(sx, sy, hx, hy, STEEL_L, width=1)
        A.disc(sx, sy, 1.6, ACCENT)
        A.rect(hx - 1, hy - 1, hx + 1, hy + 1, JOINT)
        A.px(hx - 1, hy + 2, JOINT)
        A.px(hx + 1, hy + 2, JOINT)
    wrench = p.get("wrench")  # (dx, dy): from the right hand to the wrench's head
    if wrench:
        wdx, wdy = wrench
        x0, y0 = cx + arms[1][0], by + arms[1][1]
        x1, y1 = x0 + wdx, y0 + wdy
        A.line(x0, y0, x1, y1, WRENCH, width=2)
        A.disc(x1, y1, 2.4, WRENCH)
        A.px(x1, y1, STEEL_D)
        A.px(x1 + (1 if wdx >= 0 else -1), y1 + (1 if wdy >= 0 else -1), TRANSPARENT)  # notch of the jaw
    arm_img = A.outlined()

    # --- screen head
    L = Layer()
    ant = TINTS[p.get("antenna", tint)] if lit else JOINT
    L.line(hcx, hcy - 7, hcx + 1, hcy - 11, JOINT)
    L.disc(hcx + 1, hcy - 12, 1.6, ant)
    L.px(hcx, hcy - 13, WHITE if lit else JOINT)
    L.rect(hcx - 10, hcy - 7, hcx + 10, hcy + 7, STEEL)
    for (x, y) in ((hcx - 10, hcy - 7), (hcx + 10, hcy - 7), (hcx - 10, hcy + 7), (hcx + 10, hcy + 7)):
        L.px(x, y, TRANSPARENT)  # rounded corners
    L.rect(hcx - 9, hcy - 7, hcx + 9, hcy - 6, STEEL_L)
    L.rect(hcx - 9, hcy + 6, hcx + 9, hcy + 6, STEEL_D)
    for s in (-1, 1):  # bolt-shaped ears
        L.rect(hcx + s * 11 - 1, hcy - 2, hcx + s * 11 + 1, hcy + 2, ACCENT)
        L.px(hcx + s * 11, hcy, ACCENT_D)
    L.rect(hcx - 8, hcy - 5, hcx + 8, hcy + 5, SCREEN)
    L.px(hcx - 8, hcy - 5, STEEL)
    L.px(hcx + 8, hcy - 5, STEEL)
    L.px(hcx - 8, hcy + 5, STEEL)
    L.px(hcx + 8, hcy + 5, STEEL)
    L.px(hcx - 7, hcy - 4, SCREEN_GLARE)
    L.px(hcx - 6, hcy - 4, SCREEN_GLARE)
    face(L, hcx, hcy, p.get("eyes", "open"), tint, p.get("eye_dx", 0))
    head_img = L.outlined()

    if p.get("arms_front"):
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
        dict(),
        dict(crouch=1, blink_on=False),
        dict(crouch=1),
        dict(eyes="blink"),
        dict(blink_on=False),
        dict(eye_dx=1),
    ]


def walk(i):
    lift = [(0, 2), (0, 1), (0, 0), (1, 0), (2, 0), (1, 0), (0, 0), (0, 1)][i]
    sw = [3, 2, 0, -2, -3, -2, 0, 2][i]
    return dict(lift=lift, dy=-1 if i % 4 in (1, 3) else 0, head_dx=1, eye_dx=1,
                arms=((-11, 3 + sw), (11, 3 - sw)),
                fx=[("speed", [(2, 22 + (i % 2), 4), (3, 31, 3), (2, 39 - (i % 2), 4)])]
                + ([("dust", [(14 - (i % 4), 47)])] if i % 4 == 0 else []))


def run_right():
    return [walk(i) for i in range(8)]


def run_left():
    return [dict(walk(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(arms=((-11, 3), (13, -11)), eyes="happy"),
        dict(arms=((-11, 3), (15, -8)), eyes="happy"),
        dict(arms=((-11, 3), (13, -11)), eyes="happy", fx=[("heart", 38, 4)]),
        dict(arms=((-11, 3), (15, -8)), eyes="happy", fx=[("heart", 39, 2)]),
    ]


def jumping():
    return [
        dict(crouch=3, spring=True, arms=((-10, 4), (10, 4))),
        dict(dy=-3, spring=True, eyes="wide", arms=((-12, -5), (12, -5)), lift=(1, 1)),
        dict(dy=-4, spring=True, eyes="happy", arms=((-12, -7), (12, -7)), lift=(2, 2)),
        dict(dy=-2, spring=True, arms=((-12, -2), (12, -2))),
        dict(crouch=2, spring=True, eyes="happy", fx=[("dust", [(15, 47), (33, 47)])]),
    ]


def failed():
    """A short circuit: red screen, smoke and sparks, then he slumps under a rain cloud."""
    def smoke(k):
        return ("smoke", [(35 + k, 9 - k, 2 + k * 0.3), (38 + k, 7 - k, 2.3 + k * 0.3), (36 + k, 5 - k, 1.6)])

    red = dict(tint="red", antenna="red")
    slump = dict(red, crouch=3, head_dy=1, arms=((-11, 6), (11, 6)))
    return [
        dict(red, eyes="wide", fx=[("impact", 38, 8)]),
        dict(red, eyes="x", dx=-1, arms=((-13, -4), (13, -4)), fx=[smoke(0), ("spark", [(37, 10)])]),
        dict(red, eyes="x", crouch=2, arms=((-11, 5), (11, 5)), fx=[smoke(1)]),
        dict(slump, eyes="x", fx=[smoke(2), ("spark", [(13, 14)])]),
        dict(slump, eyes="sad", blink_on=False, fx=[("cloud", 0)]),
        dict(slump, eyes="sad", fx=[("cloud", 1)]),
        dict(slump, eyes="sad", blink_on=False, fx=[("cloud", 0)]),
        dict(slump, eyes="blink", fx=[("cloud", 1)]),
    ]


def waiting():
    """Orange screen, blinking antenna: he waits for your answer."""
    return [
        dict(tint="orange", eyes="question" if i in (2, 3) else "open", eye_dx=[-1, 0, 0, 0, 1, 0][i],
             blink_on=(i % 2 == 0), fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He tightens a bolt with his wrench, sparks at every stroke."""
    base = dict(crate=True, head_dx=1, eye_dx=1, dx=-4, arms_front=True)
    up = ((-11, 3), (12, -9))
    mid = ((-11, 3), (14, -6))
    down = ((-11, 3), (14, -4))
    return [
        dict(base, arms=up, wrench=(3, -5)),
        dict(base, arms=mid, wrench=(5, 1)),
        dict(base, arms=down, wrench=(2, 5), eyes="wide", fx=[("impact", 36, 38), ("spark", [(40, 36)])]),
        dict(base, arms=up, wrench=(3, -5), fx=[("spark", [(41, 33)])]),
        dict(base, arms=down, wrench=(2, 5), eyes="wide", fx=[("impact", 36, 38), ("spark", [(32, 35), (41, 37)])]),
        dict(base, arms=mid, wrench=(5, 1), eyes="happy"),
    ]


def review():
    """Task done: green screen, arms up and confetti."""
    conf = [[(8, 10), (14, 4), (35, 6), (41, 12)], [(9, 14), (15, 8), (34, 10), (40, 16), (24, 3)],
            [(10, 18), (16, 12), (33, 14), (39, 20), (24, 7), (20, 2)], [(11, 22), (17, 16), (32, 18), (38, 24), (25, 11), (28, 4)]]
    base = dict(tint="green", antenna="green", eyes="happy")
    return [
        dict(base, arms=((-11, 3), (11, 3))),
        dict(base, arms=((-13, -9), (13, -9)), fx=[("confetti", conf[0])]),
        dict(base, dy=-2, arms=((-14, -11), (14, -11)), fx=[("confetti", conf[1])]),
        dict(base, arms=((-13, -9), (13, -9)), fx=[("confetti", conf[2])]),
        dict(base, dy=-1, arms=((-14, -11), (14, -11)), fx=[("confetti", conf[3])]),
        dict(base, arms=((-11, 3), (11, 3)), fx=[("confetti", conf[3][2:])]),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
