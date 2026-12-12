# Bambou, a small panda in a kimono who kicks and punches bugs while your agents work.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py bambou
import math

from PIL import Image

from drawing import GOLD, INK, SPEED, TRANSPARENT, YELLOW, H, W, Layer, fx, recolor_rows

BLK = (40, 38, 46, 255)
BLK_H = (74, 72, 84, 255)
PATCH = (66, 62, 74, 255)
PUPIL = (14, 12, 18, 255)
WHT = (246, 244, 238, 255)
WHT_S = (214, 210, 204, 255)
KIM = (42, 128, 138, 255)
KIM_D = (26, 86, 96, 255)
KIM_L = (96, 180, 182, 255)
BELT = (214, 64, 70, 255)
BELT_D = (150, 36, 48, 255)
PINK = (236, 160, 166, 255)
MOUTH = (150, 70, 80, 255)
FACE_LINE = INK  # nose, mouth, sad pupils

# Effects drawn by Bambou himself, on one layer without outline; the others come from drawing.fx.
OWN_EFFECTS = ("speed", "dust", "impact")


# ------------------------------------------------------------------ eyes, inside the black patches
def draw_eye(L, ex, ey, mode, dx):
    """ex, ey: top-left corner of a 3 x 3 area in the middle of the black patch.
    Modes: open, wide, blink, happy, calm, sad, x."""
    if mode in ("open", "wide"):
        # shiny chibi pupil: a dark square and two highlights
        x0 = ex + dx
        L.rect(x0, ey, x0 + 2, ey + 2, PUPIL)
        if mode == "wide":
            L.rect(x0 - 1, ey + 1, x0 + 3, ey + 1, PUPIL)
            L.rect(x0 + 1, ey - 1, x0 + 1, ey + 3, PUPIL)
        L.px(x0, ey, WHT)
        L.px(x0 + 1, ey, WHT)
        L.px(x0, ey + 1, WHT)
        L.px(x0 + 2, ey + 2, WHT_S)
    elif mode == "blink":
        L.rect(ex, ey + 2, ex + 2, ey + 2, WHT_S)
    elif mode == "happy":
        L.px(ex, ey + 2, WHT)
        L.px(ex + 1, ey + 1, WHT)
        L.px(ex + 2, ey + 2, WHT)
    elif mode == "calm":
        L.px(ex, ey + 1, WHT_S)
        L.px(ex + 1, ey + 2, WHT_S)
        L.px(ex + 2, ey + 1, WHT_S)
    elif mode == "sad":
        L.rect(ex, ey + 1, ex + 2, ey + 2, WHT)
        L.px(ex + 1 + dx, ey + 2, FACE_LINE)
    elif mode == "x":
        for (ox, oy) in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)):
            L.px(ex + ox, ey + oy, WHT)


# ------------------------------------------------------------------ rendering
def render(p):
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 36 + dy + crouch  # centre of the body
    hip = by + 6
    hcx = cx + p.get("head_dx", 0)
    hcy = 20 + dy + crouch + p.get("head_dy", 0)
    frame = Image.new("RGBA", (W, H), TRANSPARENT)

    def put(img):
        nonlocal frame
        frame = Image.alpha_composite(frame, img)

    # --- ends of the headband (behind the head, knotted on the left)
    sway = p.get("band", 0)
    L = Layer()
    kx, ky = hcx - 10, hcy - 5
    for k, (ln, off) in enumerate(((7, 0), (6, 2))):
        pts = []
        for i in range(ln + 1):
            t = i / ln
            x = kx - i
            y = ky + off + t * 3 + math.sin(t * math.pi * 1.5 + k) * 1.0 + sway * t
            pts.append((x, y))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L.line(x0, y0, x1, y1, BELT if k == 0 else BELT_D, width=2)
    put(L.outlined())

    # --- legs: "lotus", "sit", or per leg (dx, lift) or ("kick", x, y)
    legs = p.get("legs", ((0, 0), (0, 0)))
    L = Layer()
    if legs == "lotus":
        L.ell(cx, ground - 2, 9, 2.6, BLK)
        L.ell(cx - 5, ground - 3, 2.5, 1.2, BLK_H)
        L.ell(cx + 5, ground - 3, 2.5, 1.2, BLK_H)
    elif legs == "sit":
        for s in (-1, 1):
            L.line(cx + s * 4, hip, cx + s * 10, ground - 1, BLK, width=4)
            L.ell(cx + s * 11, ground - 2, 2.2, 2.4, BLK)
            L.ell(cx + s * 11, ground - 2, 1.0, 1.2, BLK_H)
    else:
        for s, leg in zip((-1, 1), legs):
            if leg[0] == "kick":
                _, fx_, fy_ = leg
                tx, ty = cx + fx_, hip + fy_
                L.line(cx + s * 4, hip, tx, ty, BLK, width=4)
                L.ell(tx, ty, 2.4, 2.0, BLK)
                L.px(tx + s, ty, BLK_H)
            else:
                ldx, lift = leg
                x = cx + s * 5 + ldx
                fy = ground - lift
                L.rect(x - 2, hip, x + 2, fy - 1, BLK)
                L.ell(x + s * 0.5, fy - 1, 3, 1.6, BLK)
                L.px(x - 1, hip + 1, BLK_H)
    put(L.outlined())

    # --- body in a kimono
    L = Layer()
    L.ell(cx, by, 10, 8, KIM)
    L.ell(cx - 6, by + 2, 3, 5, KIM_D)  # shadow on the left
    L.ell(cx + 6, by - 3, 2, 2, KIM_L)  # highlight
    recolor_rows(L, by + 4, by + 8, KIM_D)  # trousers, a bit darker
    recolor_rows(L, by + 1, by + 1, BELT)  # belt
    recolor_rows(L, by + 2, by + 2, BELT_D)
    # belt knot and its ends
    L.rect(cx + 2, by + 1, cx + 4, by + 2, BELT)
    L.line(cx + 3, by + 3, cx + 2, by + 6, BELT, width=1)
    L.line(cx + 4, by + 3, cx + 5, by + 6, BELT_D, width=1)
    # crossed collar: white fur in the V
    top = by - 8
    L.poly([(cx - 4, top), (cx + 4, top), (cx, top + 6)], WHT)
    L.line(cx - 5, top, cx + 1, top + 7, KIM_L)
    L.line(cx + 5, top, cx + 1, top + 6, KIM_L)
    put(L.outlined())

    # --- arms (kimono sleeve, then black forearm); hand positions relative to the body
    arms = p.get("arms", ((-11, 2), (11, 2)))
    L = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 8, by - 5
        hx, hy = cx + ox, by + oy
        mx, my = sx + (hx - sx) * 0.5, sy + (hy - sy) * 0.5
        L.line(sx, sy, mx, my, KIM, width=5)
        L.line(sx, sy, mx, my, KIM_L, width=1)
        L.line(mx, my, hx, hy, BLK, width=4)
        L.ell(hx, hy, 2.2, 2.2, BLK)
        L.px(hx - 1, hy - 1, BLK_H)
    arm_img = L.outlined()

    # --- head
    L = Layer()
    for s in (-1, 1):  # ears
        L.disc(hcx + s * 8, hcy - 7, 3.2, BLK)
        L.disc(hcx + s * 8, hcy - 7, 1.4, BLK_H)
    L.ell(hcx, hcy, 11, 9, WHT)
    L.ell(hcx, hcy + 6, 8, 2.5, WHT_S)
    L.ell(hcx, hcy + 5, 9, 2.5, WHT)
    # red headband across the forehead, over the white fur only
    for y, color in ((hcy - 6, BELT), (hcy - 5, BELT_D)):
        recolor_rows(L, y, y, color, only=WHT)
        recolor_rows(L, y, y, color, only=WHT_S)
    L.rect(hcx - 11, hcy - 7, hcx - 9, hcy - 4, BELT)  # knot
    # patches around the eyes, slanting outwards
    for s in (-1, 1):
        L.ell(hcx + s * 5, hcy + 0.5, 3.4, 3.6, PATCH)
        L.px(hcx + s * 8, hcy + 3, PATCH)
        L.px(hcx + s * 7, hcy + 4, PATCH)
    eyes = p.get("eyes", "open")
    edx = p.get("eye_dx", 0)
    draw_eye(L, hcx - 6, hcy - 1, eyes, edx)
    draw_eye(L, hcx + 4, hcy - 1, eyes, edx)
    # cheeks
    L.px(hcx - 8, hcy + 5, PINK)
    L.px(hcx + 8, hcy + 5, PINK)
    # nose and mouth: smile, open, shout, frown, flat
    L.rect(hcx - 1, hcy + 3, hcx + 1, hcy + 3, FACE_LINE)
    L.px(hcx, hcy + 4, FACE_LINE)
    mouth = p.get("mouth", "smile")
    if mouth == "open":
        L.rect(hcx - 1, hcy + 5, hcx + 1, hcy + 6, MOUTH)
    elif mouth == "shout":
        L.rect(hcx - 2, hcy + 5, hcx + 2, hcy + 7, MOUTH)
        L.rect(hcx - 1, hcy + 7, hcx + 1, hcy + 7, PINK)
    elif mouth == "frown":
        L.px(hcx - 1, hcy + 6, FACE_LINE)
        L.px(hcx, hcy + 5, FACE_LINE)
        L.px(hcx + 1, hcy + 6, FACE_LINE)
    elif mouth == "flat":
        L.rect(hcx - 1, hcy + 6, hcx + 1, hcy + 6, FACE_LINE)
    else:
        L.px(hcx - 1, hcy + 5, FACE_LINE)
        L.px(hcx + 1, hcy + 5, FACE_LINE)
        L.px(hcx - 2, hcy + 4, FACE_LINE)
        L.px(hcx + 2, hcy + 4, FACE_LINE)
    head_img = L.outlined()

    arms_front = p.get("arms_front", False)
    if not arms_front:
        put(arm_img)
    put(head_img)
    if arms_front:
        put(arm_img)

    # --- effects
    effects = p.get("fx") or []
    own = [e for e in effects if e[0] in OWN_EFFECTS]
    shared = [e for e in effects if e[0] not in OWN_EFFECTS]
    if shared:
        put(fx(shared, hcx, hcy))
    if own:
        L = Layer()
        for e in own:
            if e[0] == "speed":
                for (x, y, ln) in e[1]:
                    L.rect(x, y, x + ln, y, SPEED)
            elif e[0] == "dust":
                for (x, y) in e[1]:
                    L.disc(x, y, 1.2, SPEED)
            elif e[0] == "impact":  # a star-shaped hit with a gold centre
                x, y = e[1], e[2]
                for angle in range(0, 360, 45):
                    a = math.radians(angle)
                    L.line(x + math.cos(a) * 2, y + math.sin(a) * 2, x + math.cos(a) * 4, y + math.sin(a) * 4, YELLOW)
                L.px(x, y, GOLD)
        put(L.img)
    return frame


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(band=0),
        dict(band=1, crouch=1),
        dict(band=1, crouch=1),
        dict(band=0, eyes="blink"),
        dict(band=-1),
        dict(band=0, eye_dx=1),
    ]


def run_right():
    frames = []
    for i in range(8):
        a = i / 8 * 2 * math.pi
        l_lift = max(0, round(math.sin(a) * 3))
        r_lift = max(0, round(-math.sin(a) * 3))
        sw = round(math.sin(a) * 4)
        frames.append(dict(
            legs=((-1, l_lift), (1, r_lift)), dy=-1 if i % 4 in (1, 2) else 0,
            head_dx=1, eye_dx=1, band=-2 - (i % 2), mouth="open",
            arms=((-11, 2 + sw), (11, 2 - sw)),
            fx=[("speed", [(2, 22 + (i % 2), 4), (1, 30, 5), (3, 38 - (i % 2), 3)])]
            + ([("dust", [(14 - (i % 4), 47)])] if i % 4 == 0 else []),
        ))
    return frames


def run_left():
    return [dict(f, flip=True) for f in run_right()]


def waving():
    return [
        dict(arms=((-11, 2), (12, -13)), eyes="happy", mouth="open", band=1),
        dict(arms=((-11, 2), (15, -10)), eyes="happy", mouth="open", band=0),
        dict(arms=((-11, 2), (12, -13)), eyes="happy", mouth="open", band=1, fx=[("heart", 38, 4)]),
        dict(arms=((-11, 2), (15, -10)), eyes="happy", mouth="open", band=0, fx=[("heart", 39, 2)]),
    ]


def jumping():
    return [
        dict(crouch=3, legs=((0, 0), (0, 0)), arms=((-10, 5), (10, 5))),
        dict(dy=-4, legs=((-1, 2), (1, 2)), arms=((-13, -6), (13, -6)), eyes="wide", mouth="open", band=-2),
        dict(dy=-5, legs=((-2, 3), (2, 3)), arms=((-12, -9), (12, -9)), eyes="happy", mouth="shout", band=-3),
        dict(dy=-2, legs=((0, 1), (0, 1)), arms=((-12, -2), (12, -2)), band=-1),
        dict(crouch=2, arms=((-11, 4), (11, 4)), eyes="happy", fx=[("dust", [(16, 47), (32, 47)])]),
    ]


def failed():
    """Knocked out: he sits down with stars around his head, then sulks under a rain cloud."""
    down = dict(crouch=4, legs="sit", mouth="frown", arms=((-12, 4), (12, 4)))
    return [
        dict(eyes="wide", mouth="open", arms=((-13, -2), (13, -2)), fx=[("sweat", 0)]),
        dict(dx=-1, eyes="x", mouth="open", arms=((-14, -6), (14, -6)), legs=((0, 2), (0, 0)), band=2),
        dict(down, eyes="x", fx=[("stars", 0.0)]),
        dict(down, eyes="x", fx=[("stars", 1.0)]),
        dict(down, eyes="x", fx=[("stars", 2.0)]),
        dict(down, eyes="sad", head_dy=1, fx=[("cloud", 0)]),
        dict(down, eyes="sad", head_dy=1, fx=[("cloud", 1)]),
        dict(down, eyes="blink", head_dy=1, fx=[("cloud", 0), ("sweat", 1)]),
    ]


def waiting():
    """He meditates, levitating, while waiting for your answer."""
    return [
        dict(crouch=3, legs="lotus", dy=-1 if i % 2 else -2, eyes="calm", mouth="flat",
             arms=((-10, 6), (10, 6)), band=(i % 2),
             fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """Hard at work: kicks and punches for the bugs."""
    return [
        dict(dx=-1, head_dx=-1, eye_dx=1, mouth="flat", arms=((-6, -2), (5, -3)), arms_front=True,
             fx=[("bug", 41, 30, 0)]),
        dict(dx=-2, head_dx=-1, eye_dx=1, mouth="shout", legs=((0, 0), ("kick", 14, -6)),
             arms=((-13, -4), (6, -3)), arms_front=True, band=2,
             fx=[("bug", 40, 34, 1), ("impact", 40, 34)]),
        dict(dx=-1, eye_dx=1, mouth="smile", arms=((-6, -2), (5, -3)), arms_front=True, band=1,
             fx=[("bug", 42, 15, 0)]),
        dict(dx=0, eye_dx=1, mouth="shout", arms=((-8, 0), (15, -12)), arms_front=True, band=-1,
             fx=[("bug", 40, 13, 1), ("impact", 40, 14)]),
        dict(dx=0, eye_dx=1, mouth="flat", arms=((-6, -2), (5, -3)), arms_front=True,
             fx=[("spark", [(42, 10), (38, 7)])]),
        dict(eyes="happy", mouth="smile", arms=((-11, 2), (11, 2))),
    ]


def review():
    """Task done: fist up, a little victory jump."""
    UP = (15, -14)
    HIP = (-9, 2)
    return [
        dict(arms=(HIP, (11, 2)), eyes="happy", mouth="smile"),
        dict(crouch=1, arms=(HIP, (10, -6)), eyes="happy", mouth="open"),
        dict(dy=-3, legs=((0, 1), (0, 1)), arms=(HIP, UP), arms_front=True, eyes="happy", mouth="shout", band=-2,
             fx=[("spark", [(42, 15)])]),
        dict(dy=-2, legs=((0, 1), (0, 1)), arms=(HIP, UP), arms_front=True, eyes="happy", mouth="shout", band=-1,
             fx=[("spark", [(43, 12), (36, 9)])]),
        dict(arms=(HIP, UP), arms_front=True, eyes="happy", mouth="open", fx=[("spark", [(42, 16)])]),
        dict(arms=(HIP, UP), arms_front=True, eyes="happy", mouth="smile"),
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
