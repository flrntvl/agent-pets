# Cotillon, a little fox in a top hat and bow tie, who celebrates New Year with a sparkler.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py cotillon
import math

from drawing import WHITE, Frame, Layer, fx

FOX = (238, 126, 52, 255)
FOX_D = (190, 84, 36, 255)
FOX_L = (255, 168, 92, 255)
CREAM = (255, 242, 220, 255)
CREAM_D = (232, 206, 176, 255)
PAW = (92, 54, 50, 255)
PAW_L = (128, 80, 70, 255)
FACE = (36, 28, 40, 255)
BLUSH = (250, 150, 130, 255)
MOUTH = (206, 74, 88, 255)
HAT = (62, 58, 96, 255)
HAT_D = (42, 38, 68, 255)
HAT_L = (122, 124, 174, 255)
RIBBON = (246, 196, 72, 255)
RIBBON_D = (196, 138, 44, 255)
TIE = (214, 48, 76, 255)
TIE_D = (156, 30, 56, 255)
STICK = (150, 150, 164, 255)
BURNT = (84, 78, 88, 255)
SMOKE = (166, 168, 184, 255)
GLOW = (255, 236, 130, 255)
SPARK = (250, 190, 56, 255)
EMBER = (246, 128, 44, 255)


def tint(L, cx, cy, rx, ry, c):
    """An ellipse painted only over what the layer already holds."""
    pixels = L.img.load()
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if 0 <= x < L.img.width and 0 <= y < L.img.height and pixels[x, y][3]:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    pixels[x, y] = c


def face(L, x, y, expr, dx):
    """Eyes, nose and mouth. expr: open, blink, happy, wide, plead, hush (plead, eyes shut), sad."""
    for s in (-1, 1):
        ex = x + s * 6 + dx
        if expr == "open":
            L.rect(ex - 1, y - 2, ex + 1, y + 2, FACE)
            L.rect(ex - 1, y - 1, ex - 1, y, WHITE)
        elif expr in ("blink", "hush"):
            L.rect(ex - 1, y + 1, ex + 1, y + 1, FACE)
        elif expr == "happy":
            L.rect(ex - 1, y - 1, ex + 1, y - 1, FACE)
            L.rect(ex - 2, y, ex - 2, y + 1, FACE)
            L.rect(ex + 2, y, ex + 2, y + 1, FACE)
        elif expr in ("wide", "plead"):
            L.rect(ex - 1, y - 3, ex + 1, y + 2, FACE)
            L.rect(ex - 2, y - 2, ex + 2, y + 1, FACE)
            L.rect(ex - 1, y - 2, ex, y - 1, WHITE)
            if expr == "plead":  # a second glint
                L.px(ex + 1, y + 1, WHITE)
        elif expr == "sad":
            L.rect(ex - 1, y, ex + 1, y + 2, FACE)
            L.px(ex - s, y - 1, FACE)
        L.rect(ex + (1 if s > 0 else -2), y + 4, ex + (2 if s > 0 else -1), y + 4, BLUSH)
    L.rect(x - 1, y + 3, x + 1, y + 3, FACE)
    L.px(x, y + 4, FACE)
    if expr in ("open", "blink"):
        L.px(x - 2, y + 5, FACE)
        L.rect(x - 1, y + 6, x + 1, y + 6, FACE)
        L.px(x + 2, y + 5, FACE)
    elif expr == "happy":
        L.rect(x - 2, y + 5, x + 2, y + 5, FACE)
        L.rect(x - 1, y + 6, x + 1, y + 6, MOUTH)
        L.rect(x - 1, y + 7, x + 1, y + 7, FACE)
    elif expr == "wide":
        L.rect(x - 1, y + 6, x + 1, y + 7, FACE)
    elif expr in ("plead", "hush"):
        L.rect(x - 1, y + 6, x + 1, y + 6, FACE)
    else:
        L.rect(x - 1, y + 6, x + 1, y + 6, FACE)
        L.px(x - 2, y + 7, FACE)
        L.px(x + 2, y + 7, FACE)


def top_hat(x, y, flipped=False):
    """The top hat, its brim centred on (x, y); flipped, it opens upwards."""
    L = Layer()
    up = 1 if flipped else -1

    def band(a, b, half, c):
        y0, y1 = sorted((y + up * a, y + up * b))
        L.rect(x - half, y0, x + half, y1, c)

    band(1, 8, 5, HAT)
    band(8, 8, 6, HAT)
    band(1, 3, 5, RIBBON)
    for a in range(1, 9):
        ribbon = a <= 3
        L.px(x + 5, y + up * a, RIBBON_D if ribbon else HAT_D)
        if not ribbon:
            L.rect(x - 4, y + up * a, x - 3, y + up * a, HAT_L)
    band(0, 0, 9, HAT_L)
    L.rect(x + 4, y, x + 9, y, HAT)
    if flipped:  # the dark inside
        L.rect(x - 5, y - 1, x + 5, y - 1, HAT_D)
    return L.outlined()


def light(L, x, y, c):
    """One pixel of light, dropped if it would touch the edge of the cell."""
    if 1 <= round(x) <= L.img.width - 2 and 1 <= round(y) <= L.img.height - 2:
        L.px(x, y, c)


def sparks(L, x, y, power, phase):
    """The burning tip of the sparkler. power: 1 (crackles) to 3 (full blaze)."""
    for k in range(8):
        a = (k + (phase % 2) * 0.5) * math.pi / 4
        reach = power + 1 + (k + phase) % 2 * 1.4
        for r in range(1, int(reach) + 1):
            light(L, x + math.cos(a) * r, y + math.sin(a) * r, GLOW if r == 1 else SPARK if r < 3 else EMBER)
        if power > 1 and (k + phase) % 3 == 0:
            light(L, x + math.cos(a) * (reach + 1.6), y + math.sin(a) * (reach + 1.6), EMBER)
    L.rect(x - 1, y, x + 1, y, WHITE)
    L.rect(x, y - 1, x, y + 1, WHITE)


def render(p):
    F = Frame()
    cx = 22 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 39 + dy + crouch
    hx, hy = cx + p.get("head_dx", 0), 24 + dy + crouch + p.get("head_dy", 0)

    # --- tail, a bushy curl on the left
    sway = p.get("tail", 0)
    L = Layer()
    curl = [(-5, 5, 2.5), (-8, 5, 3), (-11, 3, 3.6), (-13, 0, 4), (-14, -4, 3.8), (-13.5, -7, 2.8), (-12.5, -10, 1.5)]
    for i, (ox, oy, r) in enumerate(curl):
        L.disc(round(cx + ox + sway * i / 6), by - crouch + oy, r, CREAM if i > 4 else FOX)
    for i in (2, 3, 4):
        ox, oy, r = curl[i]
        L.disc(round(cx + ox + sway * i / 6) - 1, by - crouch + oy - 1, r - 2.4, FOX_L)
    F.put(L.outlined())

    # --- feet and body
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        x, foot = cx + s * 4, ground - lift
        L.rect(x - 1, by + 4, x + 1, foot - 2, PAW)
        L.rect(x - 2 - (s < 0), foot - 2, x + 2 + (s > 0), foot - 1, PAW)
        L.rect(x - 1 - (s < 0), foot - 2, x, foot - 2, PAW_L)
    F.put(L.outlined())
    L = Layer()
    squash = crouch / 2
    L.ell(cx, by - squash, 7, 7 - squash, FOX_D)
    L.ell(cx - 0.6, by - squash - 0.6, 6.4, 6.4 - squash, FOX)
    L.ell(cx, by - squash + 1, 4, 5 - squash, CREAM)
    F.put(L.outlined())

    # --- arms and sparkler: hand positions relative to the body
    arms = p.get("arms", ((-8, 2), (14, -3)))
    side = p.get("spark_hand", 1)  # which hand holds the sparkler, 0 for none
    stick = p.get("stick", (3, -10))  # from the hand to the tip
    power = p.get("power", 1)  # 0: burnt out
    arm_imgs = []
    tip = None
    for s, (ox, oy) in zip((-1, 1), arms):
        x, y = round(cx + ox), round(by + oy)
        if s == side:
            L = Layer()
            tip = (round(x + stick[0]), round(y + stick[1]))
            if p.get("bent"):  # the stick droops halfway
                mid = (x + 2, y - 6)
                L.line(x, y, *mid, STICK)
                L.line(*mid, *tip, BURNT)
            else:
                L.line(x, y, *tip, STICK)
                L.line(round((x + tip[0]) / 2), round((y + tip[1]) / 2), *tip, STICK if power else BURNT)
            stick_img = L.outlined()
        L = Layer()
        elbow = p.get("elbow") if s > 0 else None  # the right arm goes round the cheek
        joints = [(cx + s * 5, by - 3)] + ([(cx + elbow[0], by + elbow[1])] if elbow else []) + [(x, y)]
        for a, b in zip(joints, joints[1:]):
            L.line(*a, *b, FOX_D if s > 0 else FOX, width=2)
        L.disc(x, y, 1.5, PAW)
        arm_imgs.append((s, L.outlined()))
    F.put(arm_imgs[0][1])
    if not p.get("arm_front"):
        F.put(arm_imgs[1][1])

    # --- bow tie
    tie = Layer()
    for s in (-1, 1):
        tie.poly([(cx, by - 5), (cx + s * 4, by - 7), (cx + s * 4, by - 3)], TIE)
        tie.rect(cx + s * 4, by - 4, cx + s * 4, by - 3, TIE_D)
    tie.rect(cx - 1, by - 6, cx + 1, by - 4, RIBBON)

    # --- head
    L = Layer()
    flat = p.get("ears", 0)  # ears lowered by that many pixels
    for s in (-1, 1):
        L.poly([(hx + s * 4, hy - 5), (hx + s * (10 + flat), hy - 13 + flat * 2), (hx + s * 12, hy - 1)], FOX if s < 0 else FOX_D)
        L.poly([(hx + s * 7, hy - 5), (hx + s * (10 + flat), hy - 10 + flat * 2), (hx + s * 10, hy - 3)], CREAM_D)
        L.line(hx + s * (10 + flat), hy - 13 + flat * 2, hx + s * (10 + flat), hy - 12 + flat * 2, PAW)
    L.ell(hx, hy, 11.5, 8.4, FOX)
    for s in (-1, 1):  # tufts of the cheeks
        L.poly([(hx + s * 9, hy), (hx + s * 14, hy + 4), (hx + s * 7, hy + 7)], FOX)
    tint(L, hx, hy - 5, 7, 2.5, FOX_L)
    for s in (-1, 1):
        tint(L, hx + s * 8, hy + 6, 7, 4.6, CREAM)
    tint(L, hx, hy + 6, 5, 4, CREAM)
    face(L, hx, hy, p.get("eyes", "open"), p.get("eye_dx", 0))
    F.put(tie.outlined())
    F.put(L.outlined())

    # --- top hat: on the head, or (x, y, flipped) relative to its place there
    hox, hoy, flipped = p.get("hat", (0, 0, False))
    F.put(top_hat(hx + hox, hy - 7 + hoy, flipped))
    if p.get("arm_front"):
        F.put(arm_imgs[1][1])
    elif not side:  # his paw holds the brim
        L = Layer()
        L.disc(round(cx + arms[1][0]), round(by + arms[1][1]), 1.5, PAW)
        F.put(L.outlined())

    # --- sparkler, smoke, trails of light
    if tip:
        F.put(stick_img)
        F.put(arm_imgs[(side + 1) // 2][1])
        L = Layer()
        for i, (x, y) in enumerate(p.get("trail", [])):
            c = (GLOW, SPARK, SPARK, EMBER)[min(3, i * 4 // len(p["trail"]))]
            light(L, x, y, c)
            if p.get("thick") and i < len(p["trail"]) * 0.6:
                light(L, x, y + 1, c)
        if power:
            sparks(L, *tip, power, p.get("phase", 0))
        F.put(L.img)
        if "wisp" in p:
            L = Layer()
            for j in range(11):
                x = tip[0] + round(math.sin((j + p["wisp"]) * 0.9) * (0.6 + j * 0.15))
                L.rect(x, tip[1] - 2 - j, x + (j < 8), tip[1] - 2 - j, SMOKE)
            F.put(L.img)
    if p.get("fountain") is not None:
        F.put(fountain(hx + hox, hy - 9 + hoy, p["fountain"]))
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy - 6))
    return F.img


def fountain(x, y, phase):
    """Golden sparks bursting out of the hat and raining over him, with two bursts in the sky."""
    L = Layer()
    for j, lean in enumerate((-0.45, -0.2, 0, 0.2, 0.4)):  # the jet, flickering
        for r in range(0, (9, 13, 17, 13, 8)[j] + (phase + j) % 2 * 3):
            if r < 4 or (r + phase * 2 + j) % 5 < 4:
                light(L, x + lean * r, y - r, EMBER if j in (0, 4) or r > 12 else GLOW if j == 2 and r < 9 else SPARK)
    for k in range(16):  # sparks thrown further, falling back
        t = ((k * 5 + phase * 3) % 18) / 18  # 0: leaves the hat, 1: gone
        speed = (-36, -27, -19, -11, -5, 5, 9, 12)[k % 8]
        px, py = x + speed * t, y - (88 + k % 3 * 12) * t * (1 - t)
        if t < 0.15 or py > 13 and px < x - 5:  # never over his face
            continue
        c = SPARK if t < 0.6 else EMBER
        light(L, px, py, c)
        light(L, px - (1 if speed > 0 else -1), py + (1 if t < 0.5 else -1), GLOW if t < 0.6 else SPARK)
    for bx, by, start in ((7, 9, 0), (21, 7, 3)):
        age = (phase - start) % 6
        if age < 4:
            sparks(L, bx, by, (1, 3, 3, 2)[age], phase)
    return L.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(phase=0),
        dict(phase=1, power=2, crouch=1, tail=1),
        dict(phase=2, crouch=1, tail=1),
        dict(phase=3, eyes="blink"),
        dict(phase=4, power=2, tail=-1),
        dict(phase=5, tail=-1, eye_dx=1),
    ]


def dash(i):
    """The sparkler, held behind him, leaves a trail of sparks."""
    lift = [(0, 3), (0, 2), (0, 0), (2, 0), (3, 0), (2, 0), (0, 0), (0, 2)][i]
    trail = [(9 - (k * 5 + i * 3) % 8, 19 + (k * 7 + i) % 9) for k in range(8)]
    return dict(dx=8, lift=lift, dy=-1 if i % 4 in (1, 3) else 0, head_dx=1, eye_dx=1, eyes="happy" if i >= 4 else "open",
                tail=[0, 1, 1, 0, 0, -1, -1, 0][i], spark_hand=-1, arms=((-13, -6), (9, [3, 2, 0, -2, -3, -2, 0, 2][i])),
                stick=(-5, -8), power=2, phase=i, trail=trail)


def run_right():
    return [dash(i) for i in range(8)]


def run_left():
    return [dict(dash(i), flip=True) for i in range(8)]


def waving():
    """He raises his hat to you."""
    base = dict(spark_hand=0, eyes="happy", elbow=(17, -9))
    return [
        dict(base, hat=(1, -2, False), arms=((-8, 2), (11, -24))),
        dict(base, hat=(3, -5, False), arms=((-8, 2), (13, -27)), tail=1),
        dict(base, hat=(5, -5, False), arms=((-8, 2), (15, -27)), tail=1),
        dict(base, hat=(3, -5, False), arms=((-8, 2), (13, -27))),
    ]


def jumping():
    """Startled, he jumps out of his hat."""
    return [
        dict(crouch=2, eyes="wide", phase=0),
        dict(dy=-3, eyes="wide", hat=(0, -2, False), arms=((-11, -5), (12, -5)), lift=(1, 0), power=2, phase=1),
        dict(dy=-3, eyes="wide", hat=(1, -3, False), arms=((-11, -6), (12, -6)), lift=(1, 1), power=2, phase=2),
        dict(dy=-1, eyes="happy", hat=(0, -2, False), arms=((-11, -3), (12, -4)), power=2, phase=3),
        dict(crouch=2, eyes="happy", phase=4, fx=[("dust", [(12, 47), (33, 47)])]),
    ]


def failed():
    """The sparkler fizzles out and bends, the hat slips over his eyes."""
    limp = dict(power=0, bent=True, stick=(6, -2), arms=((-8, 4), (13, 2)))
    under = dict(limp, eyes="sad", ears=2, crouch=2, hat=(0, 6, False))
    return [
        dict(eyes="wide", power=3, phase=0),
        dict(eyes="wide", power=1, phase=1, hat=(0, -2, False)),
        dict(limp, eyes="sad", wisp=0, hat=(0, 1, False), ears=1),
        dict(limp, eyes="sad", wisp=1, crouch=1, hat=(0, 4, False), ears=2),
        dict(under, wisp=2, tail=1),
        dict(under, wisp=3, tail=1),
        dict(under, crouch=3, wisp=4),
        dict(under, crouch=3, wisp=5),
    ]


def waiting():
    """The sparkler has gone out: he holds it out to you, for a light."""
    return [
        dict(eyes="plead" if i != 4 else "hush", power=0, wisp=i * 7 / 6, arms=((-8, 2), (16 if i in (1, 2, 3) else 15, -4)),
             stick=(4, -9), head_dx=1 if i in (1, 2, 3) else 0, tail=[0, 1, 1, 0, -1, -1][i])
        for i in range(6)
    ]


def running_work():
    """He draws loops of light in the air."""
    poses = []
    for i in range(6):
        a = math.radians(i * 60 - 90)
        cx, by = 19, 39
        hand = (35 + 2 * math.cos(a), 30 + 2 * math.sin(a))
        centre, r = (38, 17), 6
        end = (centre[0] + r * math.cos(a), centre[1] + r * math.sin(a))
        trail = [(centre[0] + r * math.cos(a - k * 0.15), centre[1] + r * math.sin(a - k * 0.15)) for k in range(3, 34)]
        poses.append(dict(dx=-3, thick=True, arms=((-8, 2), (hand[0] - cx, hand[1] - by)), stick=(end[0] - round(hand[0]), end[1] - round(hand[1])),
                          power=2, phase=i, trail=trail, eye_dx=1, eyes="happy" if i in (3, 4) else "open",
                          tail=[1, 2, 2, 1, 1, 1][i]))
    return poses


def review():
    """Happy new year! A fountain of golden sparks bursts out of his hat."""
    poses = []
    for i in range(6):
        up = i % 2 == 1
        poses.append(dict(dx=-3, eyes="happy", spark_hand=0, arm_front=True, crouch=0 if up else 1, tail=2 if up else 1,
                          arms=((-11, -5 if up else -2), (15, -3)), hat=(17, 8, True), fountain=i))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
