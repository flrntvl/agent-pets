# Brume, a small ghost who types frantically on a tiny computer.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py brume
import math

from PIL import Image

from drawing import TRANSPARENT, WHITE, H, W, Frame, Layer, fx

GH = (244, 246, 255, 255)
GH_S = (208, 214, 240, 255)
GH_L = (255, 255, 255, 255)
LINE = (72, 76, 124, 255)  # outline colour of the ghost and its computer
EYE = (34, 34, 56, 255)
BLUSH = (250, 170, 192, 255)
MOUTH = (120, 70, 100, 255)
MOUTH_IN = (200, 110, 140, 255)
TONGUE = (230, 120, 150, 255)
SHADOW = (180, 184, 204, 140)
KEYB = (92, 98, 124, 255)
KEYB_L = (150, 158, 186, 255)
KEY = (220, 226, 240, 255)
SCREEN = (40, 46, 70, 255)
CODE = [(120, 232, 160, 255), (110, 200, 255, 255), (255, 200, 90, 255)]


def fade(img, a):
    """The image with its opacity multiplied by a (0..1)."""
    if a >= 1:
        return img
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return out


def shade(L, by):
    """Shade the sheet: the 2 rightmost pixels of each row (below the top of the dome) and the
    bottom pixel of each column."""
    pixels = L.img.load()
    for y in range(H):
        xs = [x for x in range(W) if pixels[x, y][3] > 0]
        if len(xs) > 4 and y > by - 8:
            for x in xs[-2:]:
                pixels[x, y] = GH_S
    for x in range(W):
        ys = [y for y in range(H) if pixels[x, y][3] > 0]
        if ys:
            pixels[x, ys[-1]] = GH_S


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    by = 29 + dy
    squash = p.get("squash", 0)
    alpha = p.get("alpha", 1.0)

    # --- shadow on the ground (smaller when he floats up)
    if not p.get("no_shadow"):
        L = Layer()
        w = max(3, 8 + dy)
        L.ell(cx, 47, w, 1.2, SHADOW)
        F.put(L.img)

    # --- arms (behind, unless arms_front)
    arms = p.get("arms", ((-11, 4), (11, 4)))
    A = Layer()
    for (ox, oy) in arms:
        A.ell(cx + ox, by + oy, 2.4, 2.0, GH)
        A.px(cx + ox, by + oy + 1, GH_S)
    arm_img = A.outlined(LINE)

    # --- body: a dome and a wavy sheet
    L = Layer()
    top_r = 11 + squash * 0.5
    L.ell(cx, by - 2 + squash, top_r, 11 - squash, GH)
    ph = p.get("wave", 0)
    bottom = by + 10
    for x in range(int(cx - top_r), int(cx + top_r) + 1):
        wy = bottom + round(1.6 * math.sin((x - cx) / 1.8 + ph))
        L.rect(x, by - 2 + squash, x, wy, GH)
    shade(L, by)
    L.ell(cx - 5, by - 8 + squash, 2.5, 1.5, GH_L)
    # eyes: open, wide, blink, happy, sad, x; eye_dx / eye_dy move them
    eyes = p.get("eyes", "open")
    edx, edy = p.get("eye_dx", 0), p.get("eye_dy", 0)
    for s in (-1, 1):
        ex, ey = cx + s * 4 + edx, by - 3 + edy + squash
        if eyes in ("open", "wide"):
            L.rect(ex - 1, ey - 2, ex, ey + 1 + (1 if eyes == "wide" else 0), EYE)
            if eyes == "wide":
                L.rect(ex - 2, ey - 1, ex + 1, ey + 1, EYE)
            L.px(ex - 1, ey - 2, WHITE)
        elif eyes == "blink":
            L.rect(ex - 1, ey, ex, ey, EYE)
        elif eyes == "happy":
            L.px(ex - 2, ey, EYE)
            L.px(ex - 1, ey - 1, EYE)
            L.px(ex, ey - 1, EYE)
            L.px(ex + 1, ey, EYE)
        elif eyes == "sad":
            L.rect(ex - 1, ey - 1, ex, ey + 1, EYE)
            L.line(ex - 2, ey - 3 + (1 if s > 0 else 0), ex + 1, ey - 3 + (0 if s > 0 else 1), EYE)
        elif eyes == "x":
            for ox, oy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
                L.px(ex + ox, ey + oy, EYE)
        L.rect(cx + s * 7 - 1, by + 1 + squash, cx + s * 7, by + 1 + squash, BLUSH)
    # mouth: smile, o, big, frown, flat
    mouth = p.get("mouth", "smile")
    my = by + 2 + squash
    if mouth == "smile":
        L.px(cx - 1, my, MOUTH)
        L.px(cx, my + 1, MOUTH)
        L.px(cx + 1, my, MOUTH)
    elif mouth == "o":
        L.rect(cx - 1, my, cx + 1, my + 2, MOUTH)
        L.px(cx, my + 1, MOUTH_IN)
    elif mouth == "big":
        L.ell(cx, my + 2, 2.6, 2.6, MOUTH)
        L.ell(cx, my + 3, 1.4, 1.0, TONGUE)
    elif mouth == "frown":
        L.px(cx - 1, my + 1, MOUTH)
        L.px(cx, my, MOUTH)
        L.px(cx + 1, my + 1, MOUTH)
    elif mouth == "flat":
        L.rect(cx - 1, my, cx + 1, my, MOUTH)
    body_img = L.outlined(LINE)

    # body and arms fade together (alpha < 1 when he turns translucent)
    ghost = Image.new("RGBA", body_img.size, TRANSPARENT)
    if p.get("arms_front"):
        ghost = Image.alpha_composite(ghost, body_img)
        ghost = Image.alpha_composite(ghost, arm_img)
    else:
        ghost = Image.alpha_composite(ghost, arm_img)
        ghost = Image.alpha_composite(ghost, body_img)
    F.put(fade(ghost, alpha))

    # --- tiny computer in front of him, screen facing us
    if p.get("laptop"):
        L = Layer()
        kx, ky = cx, by + 9
        L.rect(kx - 8, ky - 7, kx + 8, ky - 1, KEYB)
        L.rect(kx - 7, ky - 6, kx + 7, ky - 2, SCREEN)
        lines = p.get("code", 0)  # scrolls the lines of code
        for i in range(3):
            ln = [9, 6, 11, 7, 10][(i + lines) % 5]
            L.rect(kx - 6, ky - 6 + i * 2, kx - 6 + ln - 1, ky - 6 + i * 2, CODE[(i + lines) % 3])
        L.rect(kx - 10, ky, kx + 10, ky + 2, KEYB_L)
        for x in range(kx - 9, kx + 10, 2):
            L.px(x, ky + 1, KEY)
        F.put(L.outlined(LINE))
        # hands on the keyboard
        HL = Layer()
        for (ox, oy) in p.get("hands", ((-5, 9), (5, 9))):
            HL.ell(cx + ox, by + oy, 2.2, 1.6, GH)
        F.put(fade(HL.outlined(LINE), alpha))

    if p.get("fx"):
        F.put(fx(p["fx"], cx, by - 2))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(wave=0, dy=0),
        dict(wave=0.8, dy=-1),
        dict(wave=1.6, dy=-2),
        dict(wave=2.4, dy=-1, eyes="blink"),
        dict(wave=3.2, dy=0),
        dict(wave=4.0, dy=0, eye_dx=1),
    ]


def drift(i):
    return dict(rot=-12, wave=i * 0.8, dy=-2 + (i % 2), eye_dx=1, arms=((-12, 2), (10, 6)),
                fx=[("speed", [(2, 22 + (i % 2), 5), (3, 30, 4), (2, 38 - (i % 2), 5)])])


def run_right():
    return [drift(i) for i in range(8)]


def run_left():
    return [dict(drift(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(wave=i * 0.8, arms=((-11, 4), (13, -6 if i % 2 == 0 else -3)), arms_front=True, eyes="happy", mouth="smile",
             fx=[("heart", 36, 6 - i)] if i >= 2 else None)
        for i in range(4)
    ]


def jumping():
    return [
        dict(squash=2, dy=1, wave=0),
        dict(dy=-4, wave=0.8, eyes="wide", mouth="o", arms=((-12, -2), (12, -2))),
        dict(dy=-6, wave=1.6, eyes="happy", mouth="big", arms=((-12, -5), (12, -5))),
        dict(dy=-3, wave=2.4, arms=((-12, 0), (12, 0))),
        dict(squash=1, wave=3.2, eyes="happy"),
    ]


def failed():
    """He sags and fades under a rain cloud."""
    return [
        dict(eyes="wide", mouth="o", fx=[("sweat", 0)]),
        dict(eyes="x", mouth="frown", wave=1, squash=1, fx=[("sweat", 1)]),
        dict(eyes="sad", mouth="frown", wave=2, squash=2, dy=2, alpha=0.85),
        dict(eyes="sad", mouth="frown", wave=3, squash=3, dy=3, alpha=0.7, fx=[("cloud", 0)]),
        dict(eyes="sad", mouth="frown", wave=4, squash=3, dy=3, alpha=0.6, fx=[("cloud", 1)]),
        dict(eyes="blink", mouth="frown", wave=5, squash=3, dy=3, alpha=0.6, fx=[("cloud", 0)]),
        dict(eyes="sad", mouth="frown", wave=6, squash=3, dy=3, alpha=0.6, fx=[("cloud", 1)]),
        dict(eyes="blink", mouth="frown", wave=7, squash=3, dy=3, alpha=0.6, fx=[("cloud", 0)]),
    ]


def waiting():
    """He turns translucent as he floats, while waiting for you."""
    a = [0.9, 0.7, 0.55, 0.55, 0.7, 0.9]
    return [
        dict(alpha=a[i], wave=i * 0.6, dy=-[0, 1, 2, 2, 1, 0][i], eye_dx=[-1, -1, 0, 1, 1, 0][i],
             eyes="open", mouth="flat", fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He types frantically on his tiny computer."""
    hands = [((-5, 8), (5, 9)), ((-5, 9), (5, 8)), ((-4, 8), (6, 9)), ((-6, 9), (4, 8)), ((-5, 8), (5, 9)), ((-5, 9), (5, 8))]
    return [
        dict(laptop=True, hands=hands[i], code=i, eye_dy=1, eye_dx=i % 2, wave=i * 0.8, mouth="flat",
             arms=((-9, 6), (9, 6)), no_shadow=True,
             fx=[("sweat", i % 2)] if i in (3, 4) else None)
        for i in range(6)
    ]


def review():
    """Boo! Task done, confetti."""
    conf = [[], [(10, 12), (37, 10), (24, 4)], [(9, 16), (38, 14), (23, 8), (15, 6), (32, 5)],
            [(8, 20), (39, 18), (22, 12), (14, 10), (33, 9), (27, 3)],
            [(9, 24), (38, 22), (21, 16), (13, 14), (34, 13), (28, 7)], [(10, 28), (37, 26), (20, 20), (35, 17)]]
    return [
        dict(squash=1, eyes="happy", mouth="smile", arms=((-11, 4), (11, 4))),
        dict(dy=-2, eyes="wide", mouth="big", arms=((-14, -6), (14, -6)), arms_front=True, fx=[("confetti", conf[1])]),
        dict(dy=-3, eyes="wide", mouth="big", arms=((-15, -8), (15, -8)), arms_front=True, fx=[("confetti", conf[2])]),
        dict(dy=-2, eyes="happy", mouth="big", arms=((-14, -6), (14, -6)), arms_front=True, fx=[("confetti", conf[3])]),
        dict(dy=-1, eyes="happy", mouth="smile", arms=((-13, -3), (13, -3)), arms_front=True, fx=[("confetti", conf[4])]),
        dict(eyes="happy", mouth="smile", fx=[("confetti", conf[5])]),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
