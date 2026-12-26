# Confetti, a carnival chameleon who changes colour with every costume.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py confetti
import math

from drawing import OUTLINE, WHITE, Frame, Layer, fx

# The skin is drawn in these three tones, then repainted by one of the SKINS.
SKIN = (1, 2, 3, 255)
SKIN_D = (4, 5, 6, 255)
SKIN_L = (7, 8, 9, 255)
GREEN = ((112, 196, 84, 255), (66, 142, 66, 255), (180, 230, 126, 255))
PURPLE = ((168, 112, 214, 255), (114, 70, 164, 255), (212, 168, 244, 255))
TEAL = ((70, 184, 200, 255), (36, 126, 154, 255), (146, 226, 230, 255))
PALE = ((226, 232, 214, 255), (182, 194, 176, 255), (246, 250, 238, 255))
RAINBOW = [((238, 84, 88, 255), (186, 48, 70, 255), (255, 140, 132, 255)), ((248, 156, 58, 255), (204, 108, 36, 255), (255, 200, 120, 255)),
           ((250, 214, 76, 255), (208, 164, 40, 255), (255, 240, 150, 255)), GREEN, TEAL, PURPLE]
TARTAN = ((206, 62, 66, 255), (44, 100, 84, 255), (246, 208, 90, 255))  # red, green squares, yellow lines

FACE = (38, 30, 48, 255)
BLUSH = (244, 128, 130, 255)
MOUTH = (190, 58, 84, 255)
MASK = (92, 58, 158, 255)
MASK_R = (222, 62, 84, 255)
GOLD = (250, 204, 72, 255)
GOLD_D = (204, 146, 40, 255)
RUFF = (252, 250, 246, 255)
RUFF_D = (206, 204, 222, 255)
RED = (226, 60, 78, 255)
RED_D = (166, 34, 60, 255)
BLACK = (58, 54, 74, 255)
BLACK_D = (38, 34, 52, 255)
STICK = (176, 130, 84, 255)


def repaint(layer, skin, phase):
    """Give the skin its colours. skin: green, purple, teal, pale, split, rainbow or tartan."""
    pixels = layer.img.load()
    plain = {"green": GREEN, "purple": PURPLE, "teal": TEAL, "pale": PALE}.get(skin)
    for y in range(layer.img.height):
        for x in range(layer.img.width):
            if pixels[x, y] not in (SKIN, SKIN_D, SKIN_L):
                continue
            tone = (SKIN, SKIN_D, SKIN_L).index(pixels[x, y])
            if plain:
                c = plain[tone]
            elif skin == "split":
                c = (PURPLE if x < phase else TEAL)[tone]
            elif skin == "rainbow":
                c = RAINBOW[(x + 2 * y - phase * 10) // 10 % 6][tone]
            else:
                across, down = x % 7, y % 7
                c = TARTAN[2] if across == 0 or down == 0 else TARTAN[1] if across in (3, 4) or down in (3, 4) else TARTAN[0]
            pixels[x, y] = c


def tail(L, x, y, curl):
    """The curled tail, rolled up on the right; curl unrolls it a little."""
    points = [(x - 9 + i, y + 6.5) for i in range(9)]
    turns = 1.3 - curl * 0.15
    for i in range(41):
        t = i / 40
        a = math.pi / 2 - t * turns * 2 * math.pi
        r = 6.4 - t * 5.2
        points.append((x + math.cos(a) * r, y + math.sin(a) * r))
    n = len(points)
    for i in range(n - 1, -1, -1):
        L.disc(*points[i], 2.45 - i / n, OUTLINE)
        for j in range(min(n - 1, i + 5), i - 1, -1):
            L.disc(*points[j], 1.6 - j / n, SKIN if j % 8 < 5 else SKIN_D)


def eyes(L, x, y, kind, look):
    """Two turret eyes that look each their own way. kind: open, shut, happy, wide, sad."""
    for s, (ox, oy) in zip((-1, 1), look):
        ex = x + s * 9
        L.disc(ex, y, 5, SKIN_D)
        L.disc(ex - 0.4, y - 0.4, 4.4, SKIN_L)
        if kind == "shut":
            L.rect(ex - 3, y + 1, ex + 3, y + 1, FACE)
        elif kind == "happy":
            L.rect(ex - 1, y - 2, ex + 1, y - 2, FACE)
            for side in (-1, 1):
                L.px(ex + side * 2, y - 1, FACE)
                L.rect(ex + side * 3, y, ex + side * 3, y + 1, FACE)
        else:
            L.disc(ex, y, 3.7 if kind == "wide" else 3, WHITE)
            px, py = ex + ox, y + oy
            L.rect(px - 1, py - 1, px + 1, py + 1, FACE)
            L.px(px - 1, py - 1, WHITE)
            if kind == "sad":  # heavy eyelids
                L.rect(ex - 3, y - 4, ex + 3, y - 2, SKIN)
                L.rect(ex - 3, y - 1, ex + 3, y - 1, SKIN_D)


def mouth(L, x, y, kind):
    if kind == "smile":
        L.rect(x - 4, y + 1, x + 4, y + 1, FACE)
        for s in (-1, 1):
            L.px(x + s * 5, y, FACE)
            L.px(x + s * 6, y - 1, FACE)
    elif kind == "laugh":
        L.rect(x - 6, y - 1, x + 6, y - 1, FACE)
        L.rect(x - 5, y, x + 5, y, MOUTH)
        L.rect(x - 4, y + 1, x + 4, y + 1, MOUTH)
        L.rect(x - 3, y + 2, x + 3, y + 2, FACE)
        for s in (-1, 1):
            L.px(x + s * 6, y, FACE)
            L.rect(min(x + s * 4, x + s * 5), y + 1, max(x + s * 4, x + s * 5), y + 1, FACE)
    elif kind == "oh":
        L.rect(x - 1, y, x + 1, y + 2, FACE)
    elif kind == "hmm":  # a wavy, undecided line
        for i in range(-5, 6):
            L.px(x + i, y + (1 if (i // 2) % 2 else 0), FACE)
    elif kind == "sad":
        L.rect(x - 4, y, x + 4, y, FACE)
        for s in (-1, 1):
            L.px(x + s * 5, y + 1, FACE)


def carnival_mask(x, y, c, half=5):
    """A small eye mask, for a stick."""
    L = Layer()
    for s in (-1, 1):
        L.ell(x + s * 3, y, half - 1.4, 2.6, c)
        L.poly([(x + s * 4, y - 1), (x + s * 6, y - 4), (x + s * 6, y)], c)
    L.rect(x - 2, y - 1, x + 2, y, c)
    for s in (-1, 1):
        L.rect(x + s * 3 - 1, y, x + s * 3, y, FACE)
        L.px(x + s * 6, y - 4, GOLD)
    L.px(x, y - 2, GOLD)
    return L


def hat(F, kind, x, y, sway):
    """kind: jester or pirate; (x, y) is the top of the head."""
    L = Layer()
    if kind == "jester":
        for s, c in ((-1, RED), (1, GOLD)):
            L.poly([(x, y + 1), (x + s * 9, y + 1), (x + s * 12 + sway, y - 7), (x + s * 5, y - 6)], c)
        L.poly([(x - 5, y), (x + 5, y), (x + sway, y - 11)], MASK)
        L.rect(x - 8, y + 1, x + 8, y + 2, GOLD_D)
        for bx, by in ((x - 12 + sway, y - 7), (x + 12 + sway, y - 7), (x + sway, y - 11)):
            L.disc(bx, by, 1.4, GOLD)
            L.px(bx, by, WHITE)
    else:
        L.ell(x, y - 2, 12, 6, BLACK)
        L.rect(x - 12, y + 1, x + 12, y + 5, (0, 0, 0, 0))
        L.rect(x - 11, y, x + 11, y, GOLD)
        L.poly([(x - 12, y - 1), (x - 14, y - 5), (x - 7, y - 4)], BLACK)
        L.poly([(x + 12, y - 1), (x + 14, y - 5), (x + 7, y - 4)], BLACK_D)
        L.ell(x, y - 4, 2.4, 2, RUFF)
        L.rect(x - 1, y - 2, x + 1, y - 2, RUFF)
        L.px(x - 1, y - 4, FACE)
        L.px(x + 1, y - 4, FACE)
        for i in range(6):  # a red feather
            L.disc(x + 7 + i * 0.7 + sway * i / 5, y - 5 - i, 1.4 - i * 0.12, RED if i % 2 else RED_D)
    F.put(L.outlined())


def render(p):
    F = Frame()
    cx = 22 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy
    by = 40 + dy + crouch
    hx = cx + p.get("head_dx", 0)
    hy = 24 + dy + crouch + p.get("head_dy", 0)
    skin, phase = p.get("skin", "green"), p.get("phase", 0)

    def put(layer):
        repaint(layer, skin, phase)
        F.put(layer.outlined())

    # --- tail, feet and body
    L = Layer()
    tail(L, cx + 16, ground - 11, p.get("curl", 0))
    repaint(L, skin, phase)
    F.put(L.img)
    L = Layer()
    for s, lift in zip((-1, 1), p.get("lift", (0, 0))):
        x, foot = cx + s * 4, ground - lift
        L.rect(x - 1, by + 3, x + 1, foot - 2, SKIN_D)
        L.rect(x - 3, foot - 2, x + 2, foot - 1, SKIN)
        L.px(x, foot - 1, SKIN_D)
    put(L)
    L = Layer()
    squash = crouch / 2
    L.ell(cx, by - squash, 7.4, 6.9 - squash, SKIN_D)
    L.ell(cx - 0.6, by - squash - 0.6, 6.8, 6.3 - squash, SKIN)
    L.ell(cx, by - squash + 1, 4, 5 - squash, SKIN_L)
    for oy in (0, 2, 4):
        L.rect(cx - 2, by + oy - crouch, cx + 2, by + oy - crouch, SKIN)
    put(L)

    # --- arms: hand positions relative to the body
    arms = p.get("arms", ((-9, 1), (9, 1)))
    hands = [(round(cx + ox), round(by + oy)) for ox, oy in arms]
    L = Layer()
    for s, (x, y) in zip((-1, 1), hands):
        L.line(cx + s * 6, by - 3, x, y, SKIN if s < 0 else SKIN_D, width=2)
        L.disc(x, y, 1.4, SKIN)
    put(L)

    # --- pleated ruff
    L = Layer()
    for i in range(-4, 5):
        x, y = hx + i * 2.4, by - 7 + (2 - abs(i) * 0.4)
        L.disc(x, y, 1.9, RUFF if i % 2 else RUFF_D)
        L.px(x, y + 2, (RED, GOLD, MASK)[i % 3])
    F.put(L.outlined())

    # --- head with its crest
    L = Layer()
    if not p.get("hat"):
        L.poly([(hx - 7, hy - 4), (hx - 2, hy - 13), (hx + 2, hy - 14), (hx + 7, hy - 4)], SKIN)
        L.poly([(hx + 1, hy - 14), (hx + 2, hy - 14), (hx + 7, hy - 4), (hx + 3, hy - 4)], SKIN_D)
        for oy in (-11, -8):
            L.rect(hx - 1, hy + oy, hx, hy + oy, SKIN_L)
    L.ell(hx, hy, 10.4, 7.6, SKIN_D)
    L.ell(hx - 0.4, hy - 0.5, 9.8, 7, SKIN)
    L.ell(hx, hy + 4, 7.4, 3, SKIN_L)
    mouth(L, hx, hy + 4, p.get("mouth", "smile"))
    L.px(hx - 1, hy + 1, SKIN_D)
    L.px(hx + 1, hy + 1, SKIN_D)
    put(L)
    if p.get("mask", True):  # the mask goes round the eyes
        L = Layer()
        for s in (-1, 1):
            L.ell(hx + s * 9, hy - 3, 6.8, 6.3, MASK_R)
            L.poly([(hx + s * 12, hy - 8), (hx + s * 17, hy - 8), (hx + s * 15, hy - 1)], MASK_R)
            L.px(hx + s * 16, hy - 7, GOLD)
        L.rect(hx - 4, hy - 5, hx + 4, hy - 1, MASK_R)
        L.px(hx, hy - 4, GOLD)
        L.px(hx - 1, hy - 3, GOLD)
        L.px(hx + 1, hy - 3, GOLD)
        L.px(hx, hy - 2, GOLD)
        F.put(L.outlined())
    L = Layer()
    eyes(L, hx, hy - 3, p.get("eyes", "open"), p.get("look", ((0, 0), (0, 0))))
    if p.get("patch"):
        L.disc(hx - 9, hy - 3, 3.4, BLACK)
        L.px(hx - 10, hy - 5, RUFF_D)
    put(L)
    if p.get("blush"):
        L = Layer()
        for s in (-1, 1):
            L.rect(hx + s * 7 - 1, hy + 3, hx + s * 7 + 1, hy + 3, BLUSH)
        F.put(L.img)
    if p.get("hat"):
        hat(F, p["hat"], hx, hy - 7, p.get("sway", 0))

    # --- masks on sticks, one in each hand
    if p.get("choice"):
        for (x, y), c in zip(hands, (MASK, MASK_R)):
            L = Layer()
            L.line(x, y, x, y - 5, STICK)
            F.put(L.outlined())
            F.put(carnival_mask(x, y - 7, c).outlined())
        L = Layer()
        for x, y in hands:
            L.disc(x, y, 1.4, SKIN)
        put(L)
    if p.get("fx"):
        F.put(fx(p["fx"], hx, hy))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    """His eyes wander, each on its own."""
    looks = [((0, 0), (0, 0)), ((-1, 0), (1, 1)), ((-1, 1), (1, -1)), ((0, 0), (0, 0)), ((1, -1), (0, 1)), ((1, 0), (1, 0))]
    return [dict(look=looks[i], crouch=1 if i in (1, 2) else 0, eyes="shut" if i == 3 else "open", curl=(0, 0, 1, 1, 0, 0)[i]) for i in range(6)]


def scamper(i):
    """He runs, leaving confetti behind."""
    lift = [(0, 3), (0, 2), (0, 0), (2, 0), (3, 0), (2, 0), (0, 0), (0, 2)][i]
    pieces = [(1 + (k * 5 - i * 2) % 9, 16 + (k * 11 + i * 3) % 30) for k in range(5)]
    swing = [3, 2, 0, -2, -3, -2, 0, 2][i]
    return dict(flip=True, lift=lift, dy=-1 if i % 4 in (1, 3) else 0, look=((-1, 0), (-1, 0)), mouth="laugh" if i >= 4 else "smile",
                arms=((-10, -1 - swing), (9, 1 + swing)), curl=i % 4 // 2, fx=[("confetti", [(45 - x, y) for x, y in pieces])])


def run_right():
    return [scamper(i) for i in range(8)]


def run_left():
    return [dict(scamper(i), flip=False) for i in range(8)]


def waving():
    return [dict(eyes="happy", mouth="laugh", arms=((-14, -5) if i % 2 == 0 else (-16, -9), (9, 1)), curl=i // 2) for i in range(4)]


def jumping():
    """Startled, he turns pale."""
    return [
        dict(crouch=2, eyes="wide", mouth="oh"),
        dict(dy=-3, skin="pale", eyes="wide", mouth="oh", arms=((-12, -5), (12, -5)), lift=(1, 0), look=((-1, 0), (1, 0))),
        dict(dy=-4, skin="pale", eyes="wide", mouth="oh", arms=((-13, -7), (13, -7)), lift=(1, 1), curl=2),
        dict(dy=-2, eyes="happy", mouth="laugh", arms=((-12, -4), (12, -4)), curl=1),
        dict(crouch=2, eyes="happy", mouth="laugh", fx=[("dust", [(12, 47), (32, 47)])]),
    ]


def failed():
    """Wrong pattern: he is stuck in tartan."""
    stuck = dict(skin="tartan", eyes="sad", mouth="sad", blush=True, mask=False)
    return [
        dict(eyes="shut", mouth="hmm", mask=False),
        dict(eyes="shut", mouth="hmm", mask=False, crouch=1, skin="teal", dx=-1),
        dict(stuck, eyes="wide", mouth="oh", fx=[("dust", [(5, 14), (40, 16), (7, 32)])]),
        dict(stuck, eyes="wide", mouth="oh", look=((1, 1), (-1, 1))),
        dict(stuck, look=((0, 1), (0, 1)), crouch=1),
        dict(stuck, look=((0, 1), (0, 1)), crouch=2, curl=1),
        dict(stuck, look=((-1, 1), (-1, 1)), crouch=2, curl=1),
        dict(stuck, eyes="shut", crouch=2, curl=2),
    ]


def waiting():
    """Which mask? He can't decide, not even on his own colour."""
    looks = [((-1, 0), (-1, 0)), ((-1, 0), (1, 0)), ((1, 0), (1, 0)), ((1, 0), (1, 0)), ((-1, 0), (1, 0)), ((0, 0), (0, 0))]
    return [dict(skin="split", phase=22, choice=True, mask=False, mouth="hmm", look=looks[i], curl=(0, 1, 1, 0, 0, 1)[i],
                 arms=((-14, -3 - (i in (0, 1))), (15, -3 - (i in (2, 3))))) for i in range(6)]


def running_work():
    """He tries on costumes, and his skin follows."""
    jester = dict(skin="purple", hat="jester", mask=False)
    pirate = dict(skin="teal", hat="pirate", mask=False, patch=True)
    puffs = [("dust", [(4, 12), (41, 13), (5, 31), (40, 29)])]
    return [
        dict(jester, crouch=1, eyes="shut", arms=((-11, -4), (11, -4)), fx=puffs),
        dict(jester, dy=-1, eyes="happy", mouth="laugh", arms=((-13, -6), (13, -6)), sway=1, curl=1),
        dict(jester, eyes="happy", mouth="laugh", arms=((-12, -4), (12, -4)), sway=-1),
        dict(pirate, crouch=1, eyes="shut", arms=((-11, -4), (11, -4)), fx=puffs),
        dict(pirate, dy=-1, look=((0, 0), (1, 0)), arms=((-9, 1), (13, -6)), sway=1, curl=1),
        dict(pirate, look=((0, 0), (-1, 0)), arms=((-9, 1), (12, -4)), sway=0),
    ]


def review():
    """All the colours at once, under a rain of confetti."""
    poses = []
    for i in range(6):
        up = i % 2
        pieces = [(x + (i + k) % 2, 3 + (y + i * 7) % 42) for k, (x, y) in enumerate(
            ((3, 0), (43, 7), (9, 14), (37, 21), (4, 28), (42, 14), (13, 0), (33, 35), (2, 38), (25, 0)))]
        poses.append(dict(skin="rainbow", mask=False, phase=i, dy=-up, crouch=1 - up, eyes="happy", mouth="laugh", curl=up,
                          arms=((-14, -8), (14, -8)) if up else ((-15, -5), (15, -5)), fx=[("confetti", pieces)]))
    return poses


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
