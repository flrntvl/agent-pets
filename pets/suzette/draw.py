# Suzette, a bear who flips crêpes for Candlemas, a lucky coin in her paw.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py suzette
import math

from drawing import WHITE, Frame, Layer, fx

FUR = (172, 110, 68, 255)
FUR_D = (126, 76, 48, 255)
FUR_L = (206, 146, 98, 255)
CREAM = (248, 222, 186, 255)
EAR = (232, 160, 140, 255)
FACE = (42, 28, 30, 255)
BLUSH = (240, 140, 120, 255)
MOUTH = (200, 70, 80, 255)
APRON = (250, 248, 244, 255)
APRON_D = (214, 210, 216, 255)
RED = (220, 58, 70, 255)
RED_D = (164, 34, 54, 255)
PAN = (66, 70, 86, 255)
PAN_D = (44, 46, 60, 255)
PAN_L = (120, 126, 148, 255)
CREPE = (250, 206, 116, 255)
CREPE_D = (214, 150, 66, 255)
CREPE_L = (255, 232, 168, 255)
BURNT = (74, 54, 52, 255)
BURNT_D = (46, 34, 36, 255)
SYRUP = (176, 84, 34, 255)
BUTTER = (255, 244, 150, 255)
PLATE = (236, 240, 248, 255)
PLATE_D = (168, 180, 204, 255)
COIN = (255, 208, 64, 255)
COIN_D = (206, 144, 32, 255)


def face(L, x, y, expr, dx, dy):
    """Eyes, muzzle and mouth. expr: open, blink, happy, wide, plead, hush (plead, eyes shut), sad."""
    L.ell(x, y + 5, 5.6, 3.8, CREAM)
    for s in (-1, 1):
        ex, ey = x + s * 5 + dx, y - 1 + dy
        if expr == "open":
            L.rect(ex - 1, ey - 2, ex + 1, ey + 1, FACE)
            L.rect(ex - 1, ey - 2, ex - 1, ey - 1, WHITE)
        elif expr in ("blink", "hush"):
            L.rect(ex - 1, ey + 1, ex + 1, ey + 1, FACE)
        elif expr == "happy":
            L.rect(ex - 1, ey - 1, ex + 1, ey - 1, FACE)
            L.rect(ex - 2, ey, ex - 2, ey + 1, FACE)
            L.rect(ex + 2, ey, ex + 2, ey + 1, FACE)
        elif expr in ("wide", "plead"):
            L.rect(ex - 1, ey - 3, ex + 1, ey + 2, FACE)
            L.rect(ex - 2, ey - 2, ex + 2, ey + 1, FACE)
            L.rect(ex - 1, ey - 2, ex, ey - 1, WHITE)
            if expr == "plead":
                L.px(ex + 1, ey + 1, WHITE)
        elif expr == "sad":
            L.rect(ex - 1, ey, ex + 1, ey + 2, FACE)
            L.px(ex - s, ey - 1, FACE)
        L.rect(x + s * 8 - (s > 0), y + 3, x + s * 8 + (s < 0), y + 3, BLUSH)
    L.rect(x - 2, y + 2, x + 2, y + 3, FACE)
    L.rect(x - 1, y + 4, x + 1, y + 4, FACE)
    L.px(x - 1, y + 2, WHITE)
    if expr in ("open", "blink"):
        L.px(x - 2, y + 5, FACE)
        L.rect(x - 1, y + 6, x + 1, y + 6, FACE)
        L.px(x + 2, y + 5, FACE)
    elif expr == "happy":
        L.rect(x - 2, y + 6, x + 2, y + 6, FACE)
        L.rect(x - 1, y + 7, x + 1, y + 7, MOUTH)
        L.rect(x - 1, y + 8, x + 1, y + 8, FACE)
    elif expr == "wide":
        L.rect(x - 1, y + 6, x + 1, y + 7, FACE)
    elif expr in ("plead", "hush"):
        L.rect(x - 1, y + 6, x + 1, y + 6, FACE)
    else:
        L.rect(x - 1, y + 6, x + 1, y + 6, FACE)
        L.px(x - 2, y + 7, FACE)
        L.px(x + 2, y + 7, FACE)


def crepe(x, y, tilt=0, ry=1.4, burnt=False):
    """A crêpe in the air or in the pan: an ellipse leaning by `tilt` degrees, seen more or less from above."""
    L = Layer()
    base, edge, light = (BURNT, BURNT_D, BURNT) if burnt else (CREPE, CREPE_D, CREPE_L)
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    rx = 5.8
    for py in range(round(y) - 7, round(y) + 8):
        for px in range(round(x) - 7, round(x) + 8):
            u, v = (px - x) * c + (py - y) * s, -(px - x) * s + (py - y) * c
            d = (u / rx) ** 2 + (v / ry) ** 2
            if d <= 1.05:
                spot = ry > 2 and (round(u) * 3 + round(v) * 5) % 11 == 0
                L.px(px, py, edge if d > 0.72 and ry > 1.8 or spot else light if v < -ry * 0.2 and d < 0.6 else base)
    return L.outlined()


def pan(hx, hy, x, y):
    """The frying pan seen from the side, its handle from the hand (hx, hy) to the pan at (x, y)."""
    L = Layer()
    L.line(hx, hy, x - 5, y, PAN_D, width=2)
    L.ell(x, y, 6.6, 1.6, PAN_L)
    L.rect(x - 6, y, x + 6, y + 1, PAN)
    L.rect(x - 5, y + 2, x + 5, y + 2, PAN_D)
    L.rect(x - 4, y - 1, x + 4, y - 1, PAN_D)
    return L.outlined()


def stack(x, y, sway):
    """A tall stack of crêpes on a plate, with butter and syrup."""
    L = Layer()
    L.rect(x - 7, y, x + 7, y, PLATE)
    L.rect(x - 5, y + 1, x + 5, y + 1, PLATE_D)
    n = 8
    for i in range(n):
        ox = round(sway * i / n + (0, 1, 0, -1)[i % 4] * 0.6)
        yy = y - 2 - i * 2
        half = 6 if i % 3 else 5
        L.rect(x - half + ox, yy, x + half + ox, yy, CREPE_L if i == n - 1 else CREPE)
        L.rect(x - half + ox, yy + 1, x + half + ox, yy + 1, CREPE_D)
    top = y - 2 - (n - 1) * 2
    ox = round(sway)
    L.rect(x - 4 + ox, top - 1, x + 4 + ox, top - 1, SYRUP)
    for dx, length in ((-4, 4), (-1, 2), (3, 6)):
        L.rect(x + dx + ox, top, x + dx + ox, top + length, SYRUP)
    L.rect(x - 2 + ox, top - 3, x + 1 + ox, top - 2, BUTTER)
    return L.outlined()


def on_her_head(x, y, wobble):
    """The crêpe that landed on her head: flat, askew, lifted by her ears, its edges drooping."""
    L = Layer()
    for ox in range(-14, 15):
        t = abs(ox + 1) / 15
        ear = 2.2 * max(0, 1 - (abs(abs(ox) - 8) / 3.5) ** 2)
        lean = ox * 0.13
        top = y - 9.6 - 1.6 * math.sqrt(1 - t * t) - ear + lean
        bottom = y - 7 + lean + max(0, t - 0.62) * 9 + (math.sin(ox + wobble) * 0.6 if t > 0.6 else 0)
        y0, y1 = round(top), round(bottom)
        L.rect(x + ox, y0, x + ox, y1, CREPE)
        L.rect(x + ox, y0, x + ox, y0, CREPE_L)
        L.rect(x + ox, y1 - (t > 0.8), x + ox, y1, CREPE_D)
        if ox % 4 == 1 and t < 0.8:
            L.rect(x + ox, y0 + 2, x + ox + 1, y0 + 2, CREPE_D)
    return L.outlined()


def render(p):
    F = Frame()
    cx = 18 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 40 + dy + crouch
    hx = cx + p.get("head_dx", 0)
    hy = 25 + dy + crouch + p.get("head_dy", 0)

    # --- feet and body, with a red-striped apron
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        x, foot = cx + s * 5, ground - lift
        L.rect(x - 1, by + 3, x + 1, foot - 3, FUR_D)
        L.rect(x - 2 - (s < 0), foot - 3, x + 2 + (s > 0), foot - 1, FUR)
        L.rect(x - 2 - (s < 0), foot - 1, x + 2 + (s > 0), foot - 1, FUR_D)
    F.put(L.outlined())
    L = Layer()
    squash = crouch / 2
    L.ell(cx, by - squash, 8.4, 6.9 - squash, FUR_D)
    L.ell(cx - 0.6, by - squash - 0.6, 7.8, 6.4 - squash, FUR)
    L.rect(cx - 5, by - 3, cx + 5, by + 5 - crouch, APRON)
    for ox in (-4, -1, 2, 5):
        L.rect(cx + ox, by - 3, cx + ox, by + 4 - crouch, RED)
    L.rect(cx - 5, by + 5 - crouch, cx + 5, by + 5 - crouch, APRON_D)
    L.rect(cx - 3, by - 6, cx - 3, by - 4, APRON)
    L.rect(cx + 3, by - 6, cx + 3, by - 4, APRON)
    F.put(L.outlined())

    # --- ears and head
    L = Layer()
    for s in (-1, 1):
        ex, ey = hx + s * 8, hy - 7 + p.get("ears", 0)
        L.disc(ex, ey, 3.5, FUR if s < 0 else FUR_D)
        L.disc(ex, ey + 0.6, 2, EAR)
    F.put(L.outlined())
    L = Layer()
    L.ell(hx, hy, 11, 8.9, FUR_D)
    L.ell(hx - 0.4, hy - 0.5, 10.5, 8.4, FUR)
    L.ell(hx - 2, hy - 6, 5, 1.6, FUR_L)
    face(L, hx, hy, p.get("eyes", "open"), p.get("eye_dx", 0), p.get("eye_dy", 0))
    F.put(L.outlined())
    if p.get("covered") is not None:
        F.put(on_her_head(hx, hy, p["covered"]))
    else:  # a red bow by her left ear
        L = Layer()
        bx, by_ = hx - 4, hy - 9
        for s in (-1, 1):
            L.poly([(bx, by_), (bx + s * 3, by_ - 3), (bx + s * 5, by_ - 2), (bx + s * 5, by_ + 1), (bx + s * 3, by_ + 2)], RED)
        L.rect(bx - 1, by_ - 1, bx + 1, by_, RED_D)
        L.px(bx - 3, by_ - 1, WHITE)
        L.px(bx + 3, by_ - 1, WHITE)
        F.put(L.outlined())

    # --- arms: hand positions relative to the body; coin in the left paw, pan or plate in the right one
    arms = p.get("arms", ((-9, 2), (11, -3)))
    (lx, ly), (rx, ry) = [(round(cx + ox), round(by + oy)) for ox, oy in arms]
    px, py = rx + 9, ry - 1 + p.get("pan_dy", 0)
    if p.get("stack") is not None:
        F.put(stack(px, ry - 2, p["stack"]))
    else:
        F.put(pan(rx, ry, px, py))
        c = p.get("crepe", (0, -2))  # (dx, dy[, tilt, ry]) from the pan, None without
        if c:
            F.put(crepe(px + c[0], py + c[1], *c[2:], burnt=p.get("burnt", False)))
    if p.get("coin"):
        L = Layer()
        L.disc(lx, ly - 3, 2.2, COIN_D)
        L.disc(lx - 0.4, ly - 3.2, 1.5, COIN)
        L.px(lx - 1, ly - 4, WHITE)
        F.put(L.outlined())
    L = Layer()
    for s, (x, y) in zip((-1, 1), ((lx, ly), (rx, ry))):
        L.line(cx + s * 7, by - 3, x, y, FUR if s < 0 else FUR_D, width=3)
        L.disc(x, y, 1.6, FUR if s < 0 else FUR_D)
    if p.get("stack") is not None:
        L.line(rx, ry, px - 2, ry, FUR_D, width=2)
    F.put(L.outlined())
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(),
        dict(crouch=1),
        dict(crouch=1),
        dict(eyes="blink"),
        dict(),
        dict(eye_dx=1),
    ]


def race(i):
    """A pancake race: she runs, the crêpe hopping in the pan."""
    lift = [(0, 3), (0, 2), (0, 0), (2, 0), (3, 0), (2, 0), (0, 0), (0, 2)][i]
    hop = [0, 2, 5, 7, 7, 5, 2, 0][i]
    return dict(dx=1, lift=lift, dy=-1 if i % 4 in (1, 3) else 0, head_dx=1, eye_dx=1, eyes="happy" if i >= 4 else "open",
                arms=((-10, [3, 2, 0, -2, -3, -2, 0, 2][i]), (10, -3)), crepe=(0, -2 - hop, hop * 3 * (1 if i < 4 else -1), 1.4 + hop * 0.1),
                fx=[("speed", [(1, 20 + i % 2, 4), (2, 32 - i % 2, 3)])])


def run_right():
    return [race(i) for i in range(8)]


def run_left():
    return [dict(race(i), flip=True) for i in range(8)]


def waving():
    return [dict(eyes="happy", arms=((-14, -8) if i % 2 == 0 else (-15, -12), (11, -3))) for i in range(4)]


def jumping():
    """Startled: the crêpe leaps out of the pan."""
    return [
        dict(crouch=2, eyes="wide"),
        dict(dy=-3, eyes="wide", arms=((-12, -5), (11, -4)), lift=(1, 0), crepe=(0, -9, 20, 2)),
        dict(dy=-4, eyes="wide", arms=((-13, -7), (11, -4)), lift=(1, 1), crepe=(0, -16, -25, 3), eye_dx=1),
        dict(dy=-2, eyes="happy", arms=((-12, -4), (11, -4)), crepe=(0, -9, -10, 2)),
        dict(crouch=2, eyes="happy", fx=[("dust", [(8, 47), (28, 47)])]),
    ]


def failed():
    """She got distracted: the crêpe is burnt to a crisp."""
    def smoke(k):
        return ("smoke", [(36 + k % 2, 28 - k, 1), (39 - k % 2, 18 - k * 2, 2), (42 - k % 2, 16 - k * 2, 3)])

    burnt = dict(burnt=True, eyes="sad", ears=1)
    return [
        dict(eyes="happy", fx=[("steam", 38, 29, 0)]),
        dict(eyes="wide", eye_dx=1, burnt=True, fx=[smoke(0)]),
        dict(burnt, eyes="wide", eye_dx=1, fx=[smoke(1)]),
        dict(burnt, crouch=1, fx=[smoke(2)]),
        dict(burnt, crouch=1, fx=[smoke(3)]),
        dict(burnt, crouch=2, arms=((-9, 3), (11, -2)), fx=[smoke(1)]),
        dict(burnt, crouch=2, arms=((-9, 3), (11, -2)), fx=[smoke(2)]),
        dict(burnt, crouch=2, arms=((-9, 3), (11, -2)), eyes="hush", fx=[smoke(3)]),
    ]


def waiting():
    """The crêpe landed on her head. She looks at you, her pan empty."""
    return [dict(covered=i * math.pi / 3, crepe=None, eyes="plead" if i != 4 else "hush", head_dx=[0, 0, 1, 1, 0, 0][i],
                 arms=((-9, 2), (11, -2 + (i in (2, 3)))), crouch=1 if i in (1, 2, 3) else 0) for i in range(6)]


def running_work():
    """Hop! She flips the crêpe, a coin in her other paw for good luck."""
    base = dict(coin=True)
    return [
        dict(base, crouch=2, arms=((-11, -2), (11, 0)), eye_dx=1),
        dict(base, arms=((-11, -4), (11, -7)), crepe=(0, -8, 25, 2), eye_dx=1, eye_dy=-1),
        dict(base, arms=((-11, -4), (11, -6)), crepe=(0, -19, 70, 3.4), eye_dx=1, eye_dy=-1),
        dict(base, arms=((-11, -4), (11, -4)), crepe=(0, -26, 130, 4.2), eye_dx=1, eye_dy=-1, eyes="wide"),
        dict(base, arms=((-11, -4), (11, -3)), crepe=(0, -16, 165, 2.8), eye_dx=1, eye_dy=-1),
        dict(base, crouch=1, arms=((-11, -3), (11, -1)), crepe=(0, -3, 0, 1.6), eyes="happy"),
    ]


def review():
    """Dinner is served: a whole stack of crêpes."""
    poses = []
    for i in range(6):
        up = i % 2
        stars = [[(29, 8, False)], [(43, 7, True)], [(43, 7, False), (4, 14, False)], [(4, 14, True)], [(4, 14, False), (29, 8, False)],
                 [(29, 8, True)]][i]
        poses.append(dict(eyes="happy", crouch=1 - up, stack=[0, 1, 1, 0, -1, -1][i], coin=True, arms=((-12, -6 - up), (10, 0)),
                          fx=[("stars_burst", stars)]))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
