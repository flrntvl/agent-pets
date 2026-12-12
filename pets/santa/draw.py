# Santa, in his sleigh, who wraps presents while your agents work.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py santa
from drawing import GOLD, GOLD_D, INK, WHITE, Frame, Layer, fx

# Coat and hat
RED = (206, 44, 54, 255)
RED_D = (146, 26, 42, 255)
RED_L = (238, 94, 96, 255)
# Fur trim, beard, eyebrows
FUR = (248, 248, 242, 255)
FUR_D = (206, 208, 216, 255)
# Face
SKIN = (250, 206, 172, 255)
SKIN_D = (226, 164, 132, 255)
CHEEK = (240, 128, 128, 255)
NOSE = (228, 112, 104, 255)
EYE = (40, 28, 32, 255)
MOUTH_IN = (120, 40, 52, 255)
MITTEN = (52, 44, 48, 255)
# Sleigh
SLEIGH = (44, 124, 84, 255)
SLEIGH_D = (26, 82, 56, 255)
SLEIGH_L = (84, 166, 112, 255)
# Sack and presents
SACK = (156, 108, 62, 255)
SACK_D = (112, 74, 42, 255)
SACK_L = (190, 144, 92, 255)
GIFT = (84, 160, 226, 255)
GIFT_D = (52, 112, 180, 255)
RIBBON = GOLD
RED_BURST = (240, 70, 80, 255)
# Snowflakes
SNOW = WHITE
ICE = (170, 220, 250, 255)
FACE_LINE = INK  # closed eyes, mouth


def present(L, x, y, stage=3):
    """A present centred on (x, y), 5 x 5 px. stage: 0 plain box, 1 one ribbon, 2 both ribbons, 3 with a bow."""
    L.rect(x - 2, y - 2, x + 2, y + 2, GIFT)
    L.rect(x - 2, y + 2, x + 2, y + 2, GIFT_D)
    if stage >= 1:
        L.rect(x, y - 2, x, y + 2, RIBBON)
    if stage >= 2:
        L.rect(x - 2, y, x + 2, y, RIBBON)
    if stage >= 3:
        L.px(x - 1, y - 3, RIBBON)
        L.px(x + 1, y - 3, RIBBON)
        L.px(x, y - 3, GOLD_D)


def render(p):
    F = Frame()
    cx = 24 + p.get("dx", 0)
    dy = p.get("dy", 0)
    crouch = p.get("crouch", 0)
    ground = 48 + dy  # bottom of the runners
    by = ground - 15 + crouch  # centre of the body, half hidden by the sleigh
    hcx = cx + p.get("head_dx", 0)
    hcy = 22 + dy + crouch + p.get("head_dy", 0)

    # --- sack (behind, at the back of the sleigh)
    if not p.get("sack_spilled"):
        L = Layer()
        sx, sy = cx - 12, ground - 16
        L.ell(sx, sy, 5, 5.5, SACK)
        L.ell(sx - 2, sy + 1, 2, 3, SACK_D)
        L.px(sx + 2, sy - 2, SACK_L)
        L.rect(sx - 1, sy - 6, sx + 1, sy - 5, SACK_D)  # tie
        L.px(sx, sy - 7, SACK)
        F.put(L.outlined())

    # --- body: red coat, mostly hidden by the sleigh
    L = Layer()
    L.ell(cx, by, 8, 6, RED)
    L.ell(cx - 5, by + 1, 2.5, 4, RED_D)
    L.ell(cx + 4, by - 2, 2, 1.5, RED_L)
    F.put(L.outlined())

    # --- arms: hand positions relative to the body, and the present in his hands
    arms = p.get("arms", ((-8, 2), (8, 2)))
    A = Layer()
    for s, (ox, oy) in zip((-1, 1), arms):
        sx, sy = cx + s * 6, by - 3
        hx, hy = cx + ox, by + oy
        A.line(sx, sy, hx, hy, RED, width=3)
        A.disc(hx - s * 0.5, hy, 1.4, FUR)  # cuff
        A.disc(hx + s * 0.6, hy, 1.3, MITTEN)
    gift = p.get("gift")  # (x, y, stage) relative to the body
    if gift:
        present(A, cx + gift[0], by + gift[1], gift[2])
    arm_img = A.outlined()

    # --- head: beard, face, moustache, hat
    L = Layer()
    L.ell(hcx, hcy + 4, 7.5, 6.5, FUR)  # beard
    for x in range(hcx - 5, hcx + 6, 2):  # curls at its tip
        L.px(x, hcy + 9, FUR_D)
    L.ell(hcx, hcy - 1, 6, 4.5, SKIN)  # face
    L.ell(hcx - 5, hcy + 1, 1.2, 1.5, SKIN_D)  # ears
    L.ell(hcx + 5, hcy + 1, 1.2, 1.5, SKIN_D)
    # eyes: open, wide, blink, closed, happy, sad; eye_dx moves the pupils
    eyes = p.get("eyes", "open")
    edx = p.get("eye_dx", 0)
    for s in (-1, 1):
        ex, ey = hcx + s * 3, hcy - 1
        if eyes in ("open", "wide"):
            L.rect(ex + edx, ey - (2 if eyes == "wide" else 1), ex + edx, ey, EYE)
        elif eyes in ("blink", "closed"):
            L.line(ex - 1, ey, ex + 1, ey, FACE_LINE)
        elif eyes == "happy":
            L.px(ex - 1, ey, FACE_LINE)
            L.px(ex, ey - 1, FACE_LINE)
            L.px(ex + 1, ey, FACE_LINE)
        elif eyes == "sad":
            L.px(ex - 1, ey - 1, FACE_LINE)
            L.px(ex, ey, FACE_LINE)
            L.px(ex + 1, ey, FACE_LINE)
        L.rect(ex - 1, ey - 3, ex + 1, ey - 3, FUR)  # bushy eyebrow
        L.px(ex + s * 2, ey + 2, CHEEK)
    # mouth, in the beard: smile, open, frown
    mouth = p.get("mouth", "smile")
    if mouth == "open":
        L.rect(hcx - 1, hcy + 4, hcx + 1, hcy + 5, MOUTH_IN)
    elif mouth == "frown":
        L.rect(hcx - 1, hcy + 5, hcx + 1, hcy + 5, FACE_LINE)
    # moustache, outlined in grey so it stands out from the beard, and nose
    for s in (-1, 1):
        L.ell(hcx + s * 2.5, hcy + 3, 2.6, 1.2, FUR)
        L.rect(min(hcx + s, hcx + s * 4), hcy + 4, max(hcx + s, hcx + s * 4), hcy + 4, FUR_D)
        L.px(hcx + s * 5, hcy + 3, FUR_D)
    L.ell(hcx, hcy + 1.5, 1.3, 1.1, NOSE)
    # hat: red cone flopping to the right, white brim, pompom
    droop = p.get("hat_droop", 0)  # how far the brim slides over the eyes
    sway = p.get("pompom", 0)  # -2 .. 2
    top = hcy - 6 + droop
    L.poly([(hcx - 7, top), (hcx - 4, top - 6), (hcx + 2, top - 8), (hcx + 8 + sway, top - 5), (hcx + 7, top)], RED)
    L.line(hcx - 4, top - 5, hcx + 1, top - 7, RED_L)
    L.line(hcx + 3, top - 3, hcx + 6 + sway, top - 4, RED_D)
    L.ell(hcx, top + 1, 7.6, 1.8, FUR)  # brim
    L.rect(hcx - 6, top + 2, hcx + 6, top + 2, FUR_D)
    L.disc(hcx + 9 + sway, top - 3, 1.8, FUR)  # pompom
    head_img = L.outlined()

    if p.get("arms_front"):  # holding something in front of his beard
        F.put(head_img)
        F.put(arm_img)
    else:
        F.put(arm_img)
        F.put(head_img)

    # --- sleigh, in front of his legs
    L = Layer()
    L.rect(cx - 15, ground - 11, cx + 12, ground - 4, SLEIGH)  # tub
    L.rect(cx - 17, ground - 15, cx - 13, ground - 4, SLEIGH)  # tall back
    L.rect(cx - 15, ground - 5, cx + 12, ground - 4, SLEIGH_D)
    L.rect(cx - 13, ground - 9, cx + 11, ground - 9, GOLD)  # gold stripe
    L.rect(cx - 16, ground - 14, cx - 14, ground - 14, SLEIGH_L)
    L.disc(cx + 13, ground - 9, 2.4, SLEIGH)  # front curl
    L.px(cx + 13, ground - 9, GOLD)
    for x in (cx - 11, cx + 7):  # struts
        L.rect(x, ground - 3, x, ground - 2, GOLD_D)
    L.rect(cx - 15, ground - 1, cx + 13, ground - 1, GOLD)  # runner
    L.px(cx + 14, ground - 2, GOLD)
    L.px(cx + 15, ground - 3, GOLD)
    L.px(cx + 15, ground - 4, GOLD_D)
    F.put(L.outlined())

    # --- presents spilled on the ground (failed)
    if p.get("sack_spilled"):
        L = Layer()
        L.ell(cx - 18, ground - 3, 3, 2.5, SACK)
        present(L, cx - 13, ground - 4)
        F.put(L.outlined())

    if p.get("fx"):
        F.put(fx(p["fx"], hcx, hcy))
    if "snore" in p:  # a "z" rising on the left, clear of the speech bubble on the right
        F.put(fx([("zzz", p["snore"])], hcx - 21, hcy + 1))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(pompom=0),
        dict(pompom=1, crouch=1),
        dict(pompom=1, crouch=1),
        dict(pompom=0, eyes="blink"),
        dict(pompom=-1),
        dict(pompom=0, eye_dx=1),
    ]


def fly(i):
    """Dragged: the sleigh glides, bobbing, the pompom blown back, snow flying from the runners."""
    bob = [0, -1, -1, 0, 0, -1, -1, 0][i]
    return dict(dy=-3 + bob, pompom=-2 + (i % 2), eyes="happy" if i in (2, 3) else "open", eye_dx=1, head_dx=1,
                arms=((-7, -2), (9, -3)),
                fx=[("speed", [(3, 18 + (i % 2), 2), (3, 27, 3), (3, 36 - (i % 2), 2)]),
                    ("dust", [(8 - (i % 3), 45 + bob), (4 - (i % 2), 43 + bob)])])


def run_right():
    return [fly(i) for i in range(8)]


def run_left():
    return [dict(fly(i), flip=True) for i in range(8)]


def waving():
    return [
        dict(arms=((-8, 2), (11, -11)), eyes="happy", mouth="open", pompom=1),
        dict(arms=((-8, 2), (13, -8)), eyes="happy", mouth="open", pompom=2),
        dict(arms=((-8, 2), (11, -11)), eyes="happy", mouth="open", pompom=1, fx=[("heart", 38, 8)]),
        dict(arms=((-8, 2), (13, -8)), eyes="happy", mouth="open", pompom=2, fx=[("heart", 39, 6)]),
    ]


def jumping():
    """Mouse hover: the sleigh hops, the pompom bounces."""
    return [
        dict(crouch=2, pompom=-1, arms=((-7, 3), (7, 3))),
        dict(dy=-4, pompom=2, eyes="wide", mouth="open", arms=((-10, -5), (10, -5))),
        dict(dy=-5, pompom=-2, eyes="happy", mouth="open", arms=((-10, -6), (10, -6))),
        dict(dy=-2, pompom=1, arms=((-9, -2), (9, -2))),
        dict(crouch=1, pompom=0, eyes="happy", fx=[("dust", [(9, 47), (38, 47)])]),
    ]


def failed():
    """The sack tips over and the presents spill out; he sulks under a rain cloud."""
    sulk = dict(eyes="sad", mouth="frown", sack_spilled=True, hat_droop=1, crouch=1, arms=((-7, 3), (7, 3)))
    return [
        dict(eyes="wide", mouth="open", dx=1, arms=((-9, 0), (9, 0))),
        dict(eyes="wide", mouth="open", sack_spilled=True, arms=((-10, -3), (8, 1)), head_dx=-1),
        dict(eyes="sad", mouth="frown", sack_spilled=True, arms=((-8, 2), (8, 2)), fx=[("sweat", 0)]),
        dict(sulk, fx=[("sweat", 1)]),
        dict(sulk, fx=[("cloud", 0)]),
        dict(sulk, fx=[("cloud", 1)]),
        dict(sulk, eyes="blink", fx=[("cloud", 0)]),
        dict(sulk, eyes="blink", fx=[("cloud", 1)]),
    ]


def waiting():
    """He dozes off in his sleigh while waiting for your answer, his hat sliding over his eyes."""
    return [
        dict(eyes="closed", hat_droop=3, crouch=1, head_dy=(i % 2), pompom=(i % 3) - 1, arms=((-6, 3), (6, 3)),
             snore=i % 3, fx=[("bubble", min(3, 1 + i // 2))])
        for i in range(6)
    ]


def running_work():
    """He wraps a present (box, ribbons, bow), then drops it in his sack."""
    hold = dict(arms_front=True, arms=((-4, -1), (4, -1)), head_dy=1)
    return [
        dict(hold, gift=(0, -1, 0)),
        dict(hold, gift=(0, -1, 1)),
        dict(hold, gift=(0, -1, 2)),
        dict(hold, gift=(0, -1, 3), eyes="happy", fx=[("spark", [(31, 27)])]),
        dict(arms=((-12, -8), (-6, -6)), gift=(-10, -10, 3), eyes="open", eye_dx=-1, head_dx=-1),
        dict(arms=((-8, 2), (8, 2)), eyes="happy", fx=[("spark", [(10, 20), (15, 17)])]),
    ]


def review():
    """Task done: he throws a present high in the air and it bursts into snowflakes and confetti."""
    up = dict(arms=((-11, -9), (11, -9)), eyes="happy", mouth="open")
    return [
        dict(arms=((-8, 2), (12, -10)), gift=(13, -13, 3), eyes="happy", pompom=1),
        dict(arms=((-8, 2), (13, -12)), gift=(16, -27, 3), eyes="wide", mouth="open", pompom=2),
        dict(up, pompom=1, fx=[("burst", 40, 7, 2, SNOW), ("burst", 40, 7, 1, GOLD)]),
        dict(up, pompom=2, fx=[("burst", 40, 7, 4, ICE), ("burst", 40, 7, 2, GOLD),
                               ("confetti", [(34, 4), (45, 12), (36, 13)])]),
        dict(up, pompom=1, fx=[("burst", 40, 7, 5, SNOW), ("burst", 40, 7, 3, RED_BURST),
                               ("confetti", [(33, 8), (45, 15), (37, 16), (31, 3)])]),
        dict(up, pompom=2, fx=[("burst", 40, 7, 5, ICE), ("confetti", [(32, 12), (45, 19), (38, 20), (30, 7)])]),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
