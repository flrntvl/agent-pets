# Timini, a tabby cat with a white ruff and tufted ears who hunts bugs while your agents work.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py timini
import math

from PIL import Image

from drawing import OUTLINE, TRANSPARENT, H, W, Layer, fx

FUR = (106, 97, 79, 255)
FUR_D = (64, 57, 45, 255)
FUR_DD = (30, 27, 21, 255)
FUR_L = (148, 139, 117, 255)
FUR_W = (158, 129, 93, 255)  # warmer hips
EAR_IN = (170, 160, 150, 255)
STRIPE = (64, 57, 45, 255)
CHIN = (200, 200, 190, 255)
CREAM = (154, 133, 102, 255)
BRIDGE = (110, 80, 56, 255)
WH = (247, 247, 242, 255)
WH_S = (208, 210, 204, 255)
PINK = (214, 156, 156, 255)
PINK_D = (170, 112, 112, 255)
NOSE = (178, 118, 102, 255)
IRIS = (226, 222, 150, 255)
IRIS_D = (178, 176, 108, 255)
PUPIL = (22, 18, 16, 255)
DUST = (170, 170, 184, 255)


# ------------------------------------------------------------------ tail
def draw_tail(base_x, base_y, pts_fn, n=9):
    """Bushy ringed tail. pts_fn(t) -> (x, y) for t in [0, 1]."""
    L = Layer()
    for i in range(n + 1):
        t = i / n
        x, y = pts_fn(t)
        r = 2.5 - 0.5 * t
        ring = (i % 3 == 2)
        L.disc(base_x + x, base_y + y, r, FUR_D if ring else FUR)
    x, y = pts_fn(1.0)
    L.disc(base_x + x, base_y + y, 1.4, FUR_DD)
    return L.outlined()


def tail_curve(sway, up=0.0):
    """Tail starting from the right flank and curving up."""
    def f(t):
        x = 2 + t * 5 + math.sin(t * math.pi) * 1.2 + sway * t * t * 0.6
        y = -t * (8 + up * 6) - math.sin(t * math.pi) * 2 + up * t * 1.5
        return x, y
    return f


# ------------------------------------------------------------------ sitting cat, front view
def render_front(p):
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    ground = 48 + dy
    squash = p.get("squash", 0)  # > 0: lower and wider (crouching, lying down)
    ry = 10 - squash
    rx = 11 + squash * 0.6
    bcy = ground - ry
    btop = bcy - ry
    hcx = cx + p.get("head_dx", 0)
    hcy = int(round(btop - 5 + p.get("head_dy", 0) + squash * 0.4))
    frame = Image.new("RGBA", (W, H), TRANSPARENT)

    def put(img):
        nonlocal frame
        frame = Image.alpha_composite(frame, img)

    # tail (behind the body): (sway, up)
    tail = p.get("tail", (0, 0.0))
    if tail is not None:
        put(draw_tail(cx + 7, ground - 2, tail_curve(*tail)))

    # hind paws
    L = Layer()
    for s in (-1, 1):
        L.ell(cx + s * (rx - 2), ground - 1, 3, 1.6, WH)
    put(L.outlined())

    # body
    L = Layer()
    L.ell(cx, bcy, rx, ry, FUR)
    # warmer hips
    L.ell(cx - rx + 3, bcy + ry * 0.45, 3, ry * 0.45, FUR_W)
    L.ell(cx + rx - 3, bcy + ry * 0.45, 3, ry * 0.45, FUR_W)
    # stripes on the flanks
    for k in range(4):
        yy = btop + 3 + k * max(2, int(ry * 0.45))
        if yy > ground - 2:
            break
        for s in (-1, 1):
            x0 = cx + s * (rx - 1)
            L.line(x0, yy, x0 - s * 3, yy + 1, FUR_D)
    # white ruff, wide under the head and narrowing towards the belly
    L.ell(cx, btop + ry * 0.62, 9, ry * 0.36, WH)
    L.ell(cx, btop + ry * 0.9, 6.5, ry * 0.95, WH)
    L.ell(cx, btop + ry * 1.3, 4, ry * 0.6, WH)
    for s_ in (-1, 1):  # tufts of the ruff
        L.px(cx + s_ * 9, btop + ry * 0.62 + 2, WH)
        L.px(cx + s_ * 7, btop + ry * 0.62 + 4, WH)
    # tabby patch biting into the chest (on the right)
    ty = int(btop + ry * 0.72)
    L.rect(cx + 2, ty, cx + 6, ty + 1, FUR_D)
    L.rect(cx + 3, ty + 2, cx + 6, ty + 2, FUR_D)
    L.px(cx + 1, ty + 1, FUR_D)
    L.px(cx + 4, ty, FUR)
    L.px(cx + 5, ty + 1, FUR)
    put(L.outlined())

    # front paws: "down", or a raised paw's tip (x, y) relative to the body
    paws = p.get("paws", ("down", "down"))
    leg_top = int(btop + ry * 1.1)
    L = Layer()
    raised = []
    toes = []
    for side, mode in zip((-1, 1), paws):
        x0 = cx - 5 if side < 0 else cx + 1
        if mode == "down":
            L.rect(x0, leg_top, x0 + 3, ground - 1, FUR if side < 0 else WH)
            if side < 0:  # tabby paw (left on screen)
                for yy in range(leg_top + 1, ground - 3, 3):
                    L.rect(x0 + 1, yy, x0 + 3, yy, STRIPE)
                L.rect(x0, leg_top, x0, ground - 3, FUR_L)
                L.rect(x0, ground - 3, x0 + 3, ground - 1, WH)
            else:  # white paw: a light shade sets it apart from the chest
                L.rect(x0, leg_top, x0, ground - 1, WH_S)
            L.ell(x0 + 1.5, ground - 0.5, 2.4, 1.2, WH)
            toes.append((x0, ground))
        else:
            raised.append((side, mode))
    leg_img = L.outlined().copy()
    lp = leg_img.load()
    for x0, g in toes:  # toes drawn over the outline
        for tx in (x0 + 1, x0 + 2):
            if 0 <= g < H:
                lp[tx, g] = WH_S
    put(leg_img)

    # head
    put(draw_head(hcx, hcy, p))

    # raised paws (in front of the head)
    for side, (px_, py_) in raised:
        L = Layer()
        sx = cx + side * 7
        sy = btop + 5
        tx, ty = cx + px_, btop + py_
        L.line(sx, sy, tx, ty, FUR if side < 0 else WH, width=3)
        if side < 0:
            mx, my = (sx + tx) / 2, (sy + ty) / 2
            L.px(mx, my, FUR_D)
            L.px(mx + 1, my, FUR_D)
        L.ell(tx, ty, 2.2, 2.0, WH)
        L.px(tx - 1, ty + 1, PINK)
        L.px(tx + 1, ty + 1, PINK)
        put(L.outlined())

    effects = p.get("fx")
    if effects:
        put(fx(effects, hcx, hcy))
    return frame


# Head, pixel by pixel (21 x 17): f fur, d dark fur, D darkest fur, l light fur, s chin, c cream,
# n nose, o outline, b bridge of the nose.
HEAD_TPL = [
    "......dDDDDDDDd......",
    "....fdDDdDDDdDDdf....",
    "...ffdDffDfDffDdff...",
    "..ffffdDfDfDfDdffff..",
    ".ffffffdfDfDfdffffff.",
    ".fffffffffbfffffffff.",
    "ffffffffffbffffffffff",
    "fddffffffbbbffffffddf",
    "fffffffffbbbfffffffff",
    "fddfffffcbbbcfffffddf",
    "fffflllccnnncclllffff",
    "fddfllccccnccccllfddf",
    ".fffllcccococccllfff.",
    ".dfffllcccscccllfffd.",
    "..dfffllsssssllfffd..",
    "....ffflssssslfff....",
    ".......flssslf.......",
]


def draw_eye(L, x0, y0, mode, dx, outer):
    """A 4 x 4 eye whose top-left corner is (x0, y0). outer = -1 for the left eye, +1 for the right."""
    def row(y, chars):
        cols = {"D": FUR_DD, "i": IRIS, "I": IRIS_D, "k": PUPIL, "h": WH}
        for c, ch in enumerate(chars):
            if ch != ".":
                L.px(x0 + c, y0 + y, cols[ch])
    out_x = x0 - 1 if outer < 0 else x0 + 4
    in_x = x0 + 4 if outer < 0 else x0 - 1
    if mode in ("open", "wide"):
        row(-1, "DDDD")
        for y in range(0, 3):
            row(y, "iiii")
        row(3, ".II.")
        px0 = x0 + 1 + dx
        for y in range(0, 3):
            L.px(px0, y0 + y, PUPIL)
            L.px(px0 + 1, y0 + y, PUPIL)
        L.px(px0, y0, WH)
        for y in range(0, 3):
            L.px(out_x, y0 + y, FUR_DD)
            L.px(in_x, y0 + y, FUR_DD)
    elif mode == "blink":
        row(2, "DDDD")
        L.px(out_x, y0 + 2, FUR_DD)
    elif mode == "happy":
        row(1, ".DD.")
        row(2, "D..D")
    elif mode == "sad":
        row(1, "DDDD")
        row(2, "iiii")
        row(3, ".II.")
        L.px(x0 + 1 + dx, y0 + 2, PUPIL)
        L.px(x0 + 2 + dx, y0 + 2, PUPIL)
        L.px(out_x, y0 + 2, FUR_DD)


def draw_head(hcx, hcy, p):
    ears = p.get("ears", "up")  # up, flat, twitch_l, twitch_r
    eyes = p.get("eyes", "open")  # open, wide, blink, happy, sad
    ex = p.get("eye_dx", 0)
    frame = Image.new("RGBA", (W, H), TRANSPARENT)
    x_off, y_off = hcx - 10, hcy - 8

    # ears (pixel template of the left ear, mirrored for the right one)
    L = Layer()
    top = hcy - 8
    for s in (-1, 1):
        if ears == "flat":
            ox, oy, rows = 2, 4, EAR_TPL[5:]
        else:
            tw = 1 if (ears == "twitch_l" and s < 0) or (ears == "twitch_r" and s > 0) else 0
            ox, oy, rows = tw, tw, EAR_TPL
        paint_ear(L, hcx, top, s, ox, oy, rows)
    frame = Image.alpha_composite(frame, L.outlined())

    cols = {"f": FUR, "d": FUR_D, "D": FUR_DD, "l": FUR_L, "w": WH, "s": CHIN, "c": CREAM,
            "n": NOSE, "o": OUTLINE, "b": BRIDGE}
    L = Layer()
    for r, line in enumerate(HEAD_TPL):
        for c, ch in enumerate(line):
            if ch != ".":
                L.px(x_off + c, y_off + r, cols[ch])
    mouth = p.get("mouth", "neutral")  # neutral, open, frown
    if mouth == "open":
        L.rect(x_off + 9, y_off + 12, x_off + 11, y_off + 13, PINK_D)
        L.px(x_off + 10, y_off + 13, PINK)
    elif mouth == "frown":
        L.px(x_off + 9, y_off + 12, CREAM)
        L.px(x_off + 11, y_off + 12, CREAM)
        L.px(x_off + 10, y_off + 12, OUTLINE)
        L.px(x_off + 9, y_off + 13, OUTLINE)
        L.px(x_off + 11, y_off + 13, OUTLINE)
    draw_eye(L, x_off + 4, y_off + 6, eyes, ex, -1)
    draw_eye(L, x_off + 13, y_off + 6, eyes, ex, +1)
    frame = Image.alpha_composite(frame, L.outlined())

    M = Layer()  # whiskers, without outline
    for s in (-1, 1):
        M.line(hcx + s * 11, hcy + 3, hcx + s * 13, hcy + 2, WH)
        M.line(hcx + s * 11, hcy + 5, hcx + s * 13, hcy + 6, WH)
    return Image.alpha_composite(frame, M.img)


# Ears: t tuft, d darkest fur, o fur, i inside, w light hair inside.
EAR_TPL = [
    "t......",
    ".t.....",
    ".dd....",
    ".doo...",
    ".doio..",
    "ddoio..",
    "doiiio.",
    "doiwio.",
    "doiiwio",
    "doiwiio",
    "dooiiio",
    "doooooo",
]

PROFILE_EAR = [
    "t....",
    ".t...",
    ".do..",
    ".dio.",
    "doiio",
    "doiio",
    "doooo",
]


def paint_ear(L, hcx, top, s, ox, oy, rows, base_x=10, dark=False):
    """Paint an ear: s = -1 left, +1 right (mirrored). Its base sits on row top + 4."""
    cols = {"t": FUR_DD, "d": FUR_DD, "o": FUR_D if dark else FUR, "i": EAR_IN, "w": WH_S}
    h = len(rows)
    for r, row in enumerate(rows):
        y = top + 4 - (len(EAR_TPL) - 1) + r + oy + (len(EAR_TPL) - h)
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            x = hcx - base_x + c - ox if s < 0 else hcx + base_x - c + ox
            L.px(x, y, cols[ch])


# ------------------------------------------------------------------ side view (running)
def render_side(p):
    """The cat trotting to the right; "phase" 0..7 is the step of the trot cycle."""
    ph = p["phase"]
    bob = [0, -1, -1, 0, 0, -1, -1, 0][ph]
    cx = 22
    ground = 48
    bcy = 37 + bob
    frame = Image.new("RGBA", (W, H), TRANSPARENT)

    def put(img):
        nonlocal frame
        frame = Image.alpha_composite(frame, img)

    # tail
    sway = [0, 1, 2, 1, 0, -1, -2, -1][ph]
    put(draw_tail(cx - 11, bcy - 2, lambda t: (-t * 7 - math.sin(t * math.pi) * 1, -t * 9 + sway * t * t * 0.7)))

    ang = ph / 8 * 2 * math.pi

    def legs(back_layer):
        L = Layer()
        specs = [(cx + 7, 0.0, 0), (cx - 8, math.pi, 0)] if not back_layer else [(cx + 9, math.pi, 1), (cx - 6, 0.0, 1)]
        for hx, off, far in specs:
            a = ang + off
            swing = math.sin(a) * 3
            lift = max(0, math.cos(a)) * 2
            top_y = bcy + 2
            fx_ = hx + swing
            fy = ground - lift
            front = hx > cx
            col = (WH_S if far else WH) if front else (FUR_D if far else FUR)
            L.line(hx, top_y, fx_, fy - 2, col, width=3)
            if not front:
                L.px((hx + fx_) / 2, (top_y + fy) / 2, FUR_DD)
            L.ell(fx_ + 0.5, fy - 0.5, 1.8, 1.1, WH_S if far else WH)
        return L.outlined()

    put(legs(True))

    # body
    L = Layer()
    L.ell(cx, bcy, 12, 6.5, FUR)
    L.ell(cx - 8, bcy + 2, 4, 4, FUR_W)
    for k in range(5):
        x = cx - 8 + k * 4
        L.line(x, bcy - 6, x + 1, bcy - 2, FUR_D)
    L.ell(cx + 8, bcy + 3, 4, 3.5, WH)  # white chest
    put(L.outlined())
    put(legs(False))

    # head in profile
    hx, hy = cx + 13, bcy - 7
    L = Layer()
    # ears
    paint_ear(L, hx + 4, hy - 7, -1, 0, 0, PROFILE_EAR, base_x=2, dark=True)
    paint_ear(L, hx - 1, hy - 7, -1, 0, 0, PROFILE_EAR, base_x=2)
    L.ell(hx, hy, 7, 6, FUR)
    L.ell(hx, hy - 4, 4, 1.5, FUR_D)
    L.ell(hx + 4, hy + 2.5, 3, 2, CREAM)  # muzzle
    L.px(hx + 7, hy + 1, NOSE)
    L.ell(hx + 0, hy + 4, 3, 1.5, WH)
    L.line(hx - 6, hy, hx - 3, hy + 1, FUR_D)
    # eye
    L.rect(hx + 1, hy - 3, hx + 4, hy - 3, FUR_DD)
    L.rect(hx + 1, hy - 2, hx + 4, hy, IRIS)
    L.rect(hx + 3, hy - 2, hx + 4, hy, PUPIL)
    L.px(hx + 3, hy - 2, WH)
    L.px(hx, hy - 2, FUR_DD)
    L.px(hx, hy - 1, FUR_DD)
    put(L.outlined())
    M = Layer()  # whiskers, without outline
    M.line(hx + 7, hy + 3, hx + 11, hy + 2, WH)
    M.line(hx + 7, hy + 4, hx + 11, hy + 5, WH)
    put(M.img)

    if ph % 4 == 0:  # dust behind the paws
        D = Layer()
        D.px(cx - 13 - (ph // 4), ground - 1, DUST)
        D.px(cx - 12 - (ph // 4), ground - 1, DUST)
        D.px(cx - 15, ground - 3, DUST)
        put(D.outlined())
    return frame


def render(p):
    return render_side(p) if p.get("side") else render_front(p)


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(tail=(0, 0.0)),
        dict(tail=(1, 0.0)),
        dict(tail=(2, 0.0), ears="twitch_r"),
        dict(tail=(1, 0.0), eyes="blink"),
        dict(tail=(0, 0.0)),
        dict(tail=(-1, 0.0), eye_dx=1),
    ]


def run_right():
    return [dict(side=True, phase=i) for i in range(8)]


def run_left():
    return [dict(side=True, phase=i, flip=True) for i in range(8)]


def waving():
    return [
        dict(paws=("down", (13, -3)), mouth="open", eyes="happy", tail=(1, 0.3)),
        dict(paws=("down", (14, -6)), mouth="open", eyes="happy", tail=(2, 0.3)),
        dict(paws=("down", (13, -3)), mouth="open", eyes="happy", tail=(1, 0.3), fx=[("heart", 38, 8)]),
        dict(paws=("down", (14, -6)), mouth="open", eyes="happy", tail=(0, 0.3), fx=[("heart", 39, 6)]),
    ]


def jumping():
    return [
        dict(squash=2, ears="flat", tail=(0, 0.0)),
        dict(dy=-3, tail=(-2, 0.6), eyes="wide"),
        dict(dy=-4, tail=(-3, 0.8), eyes="wide", mouth="open", paws=((-6, 2), (5, 2))),
        dict(dy=-2, tail=(-1, 0.4)),
        dict(squash=1, tail=(1, 0.0), eyes="happy"),
    ]


def failed():
    """Sweating, then he flattens his ears and lies down under a rain cloud."""
    return [
        dict(eyes="wide", tail=(0, 0.0), fx=[("sweat", 0)]),
        dict(eyes="sad", ears="flat", tail=(1, -0.2), fx=[("sweat", 1)]),
        dict(eyes="sad", ears="flat", mouth="frown", tail=(2, -0.3), squash=1),
        dict(eyes="sad", ears="flat", mouth="frown", squash=3, head_dy=1, tail=(3, -0.4), fx=[("cloud", 0)]),
        dict(eyes="sad", ears="flat", mouth="frown", squash=4, head_dy=2, tail=(3, -0.4), fx=[("cloud", 1)]),
        dict(eyes="blink", ears="flat", mouth="frown", squash=4, head_dy=2, tail=(3, -0.4), fx=[("cloud", 0)]),
        dict(eyes="blink", ears="flat", squash=4, head_dy=2, tail=(2, -0.4), fx=[("cloud", 1), ("zzz", 0)]),
        dict(eyes="blink", ears="flat", squash=4, head_dy=2, tail=(3, -0.4), fx=[("cloud", 0), ("zzz", 2)]),
    ]


def waiting():
    """He swishes his tail while waiting for your answer."""
    return [
        dict(tail=((-1) ** i * 2, 0.0), eye_dx=(0 if i < 3 else 1), ears="twitch_l" if i == 4 else "up",
             fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He hunts a fluttering bug."""
    bug = [(38, 12, 0), (40, 9, 1), (9, 10, 0), (39, 11, 1), (40, 8, 0), (38, 10, 1)]
    paws = [
        ("down", "down"),
        ("down", (13, -3)),
        ((-13, -4), "down"),
        ("down", (14, -5)),
        ("down", (14, -7)),
        ("down", "down"),
    ]
    eye = [1, 1, -1, 1, 1, 1]
    out = []
    for i in range(6):
        bx, by, flap = bug[i]
        effects = [("bug", bx, by, flap)]
        if i in (2, 4):
            effects.append(("spark", [(bx + (3 if bx < 24 else -3), by + 3)]))
        out.append(dict(paws=paws[i], eye_dx=eye[i], eyes="wide", ears="up",
                        dy=-1 if i in (2, 4) else 0, tail=((-1) ** i * 2, 0.5), fx=effects))
    return out


def review():
    """Task done: content, he purrs."""
    return [
        dict(eyes="happy", tail=(0, 0.6)),
        dict(eyes="happy", tail=(1, 0.7), head_dx=1, fx=[("note", 36, 8)]),
        dict(eyes="happy", tail=(2, 0.7), head_dx=1, fx=[("note", 37, 6)]),
        dict(eyes="happy", tail=(1, 0.6), fx=[("note", 38, 4)]),
        dict(eyes="happy", tail=(0, 0.6), head_dx=-1),
        dict(eyes="happy", tail=(-1, 0.6), head_dx=-1),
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
