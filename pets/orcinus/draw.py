# Orcinus, a little orca who swims in her own small wave.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py orcinus
from PIL import Image

from drawing import INK, WHITE, Frame, Layer, fx

LINE = (20, 24, 38, 255)  # outline: darker than the black of the body, so its shape still reads
BLACK = (52, 60, 86, 255)
BLACK_L = (78, 88, 116, 255)
BLACK_D = (32, 36, 54, 255)
CREAM = (246, 248, 252, 255)
CREAM_S = (206, 216, 232, 255)
SADDLE = (150, 160, 184, 255)  # the grey patch behind the fin
BLUSH = (250, 150, 176, 255)
MOUTH = (150, 60, 90, 255)
SEA = (96, 170, 226, 255)
SEA_D = (66, 136, 200, 255)
SEA_L = (186, 230, 250, 255)
FOAM = (240, 250, 255, 255)

SURFACE = 41  # the top of the water, in canvas pixels


def orca(p):
    """The orca alone, facing right, tilted by "tilt" degrees (nose up when positive), before the water."""
    F = Frame()
    x, y = 25 + p.get("dx", 0), 32 + p.get("dy", 0)  # centre of the body
    tilt = p.get("tilt", 0)

    def put(L, line=LINE):
        # Each shape is tilted before it is outlined: tilting an outlined image makes the outline ragged.
        if tilt:
            L.img = L.img.rotate(tilt, resample=Image.NEAREST, center=(x, y))
        F.put(L.outlined(line))

    tail = p.get("tail", 0)  # the flukes go up (negative) or down (positive)

    # --- tail raised behind her, ending in two round flukes
    L = Layer()
    ty = y - 9 + tail
    L.poly([(x - 8, y - 4), (x - 8, y + 5), (x - 13, ty + 3), (x - 17, ty)], BLACK)
    L.ell(x - 19, ty - 1, 3.4, 1.8, BLACK)
    L.ell(x - 12, ty - 2, 3.4, 1.8, BLACK)
    L.px(x - 20, ty - 2, BLACK_L)
    put(L)

    # --- dorsal fin, tall and slightly swept back
    L = Layer()
    L.poly([(x - 5, y - 8), (x - 4, y - 18), (x - 2, y - 19), (x + 2, y - 8)], BLACK)
    L.line(x - 3, y - 17, x - 3, y - 10, BLACK_L)
    put(L)

    # --- body: one round shape, the head at the front
    L = Layer()
    L.ell(x, y, 12, 9.5, BLACK)
    L.disc(x + 6, y - 1, 9, BLACK)
    L.ell(x - 1, y - 6, 7, 2, BLACK_L)            # light on the back
    L.ell(x - 7, y - 3, 3, 1.5, SADDLE)            # grey saddle behind the fin
    # white chin and belly, up to the snout
    L.ell(x + 4, y + 5, 11, 4.5, CREAM)
    L.ell(x + 3, y + 8, 9, 2.5, CREAM_S)
    # the white eye patch holds the eye, so the face reads at once
    L.ell(x + 8, y - 3, 3.6, 2.8, CREAM)
    eyes = p.get("eyes", "open")
    ex, ey = x + 9, y - 4
    if eyes in ("open", "wide"):
        L.rect(ex, ey - (1 if eyes == "wide" else 0), ex + 1, ey + 2, INK)
        L.px(ex, ey - (1 if eyes == "wide" else 0), WHITE)
    elif eyes == "blink":
        L.rect(ex - 1, ey + 1, ex + 1, ey + 1, INK)
    elif eyes == "happy":
        L.px(ex - 1, ey + 1, INK)
        L.rect(ex, ey, ex + 1, ey, INK)
        L.px(ex + 2, ey + 1, INK)
    elif eyes == "sad":
        L.rect(ex - 1, ey + 1, ex + 1, ey + 1, INK)
        L.px(ex + 1, ey + 2, INK)
    L.rect(x + 9, y + 2, x + 10, y + 2, BLUSH)
    # mouth: a small smile at the front of the chin
    mouth = p.get("mouth", "smile")
    if mouth == "smile":
        L.line(x + 11, y + 4, x + 14, y + 3, MOUTH)
        L.px(x + 10, y + 3, MOUTH)
    elif mouth == "open":
        L.rect(x + 10, y + 3, x + 14, y + 4, MOUTH)
        L.rect(x + 11, y + 5, x + 13, y + 5, MOUTH)
    elif mouth == "flat":
        L.line(x + 10, y + 4, x + 14, y + 4, MOUTH)
    put(L)

    # --- spout from the blowhole, on top of the head: a column of water h pixels high
    h = p.get("spout", 0)
    if h:
        L = Layer()
        bx, bt = x + 4, y - 10
        top = bt - h
        L.rect(bx - 1, top + 2, bx + 1, bt, SEA_L)
        L.rect(bx, top + 2, bx, bt - 1, FOAM)
        # the top opens into a crown of drops falling on both sides
        L.ell(bx, top + 1, 3, 1.6, SEA_L)
        L.px(bx, top + 1, FOAM)
        if h >= 6:
            for ox, oy in ((-4, 3), (4, 3), (-5, 6), (5, 6)):
                L.px(bx + ox, top + oy, SEA_L)
        put(L, SEA_D)

    return F.img


def water(p):
    """A small round pool of sea she floats in, drawn in front of her, its surface rippling."""
    L = Layer()
    ph = p.get("wave", 0)
    L.ell(24, SURFACE + 4, 20, 4, SEA)
    L.ell(24, SURFACE + 5.5, 15, 2, SEA_D)
    # ripples on the surface: small crests that move with "wave"
    for xx in range(6, 43):
        if (xx + ph) % 6 < 2:
            L.px(xx, SURFACE, SEA)
        L.px(xx, SURFACE + 1, SEA_L)
    L.rect(4, SURFACE + 1, 44, SURFACE + 1, SEA)
    for xx in p.get("foam", ()):  # white crests where she dives or speeds along
        L.rect(xx - 1, SURFACE, xx + 1, SURFACE, FOAM)
        L.px(xx, SURFACE - 1, FOAM)
    for xx in range(7, 42):
        if (xx + ph) % 6 == 0:
            L.px(xx, SURFACE + 1, SEA_L)
    return L.outlined(LINE)


def render(p):
    body = orca(p)
    # under water, nothing shows below the wave
    clip = Image.new("L", body.size, 255)
    clip.paste(0, (0, SURFACE + 2, body.width, body.height))
    body.putalpha(Image.composite(body.getchannel("A"), clip, clip))
    F = Frame()
    F.put(body)
    F.put(water(p))
    if p.get("drops"):  # splash: drops of water, outlined in a darker blue so they stay light
        L = Layer()
        for (x, y) in p["drops"]:
            L.rect(x, y, x + 1, y + 1, SEA_L)
            L.px(x, y, FOAM)
        F.put(L.outlined(SEA_D))
    if p.get("fx"):
        F.put(fx(p["fx"], 24, 28))
    return F.img


# ------------------------------------------------------------------ animations
def idle():
    return [
        dict(),
        dict(dy=1, tail=-1, wave=1),
        dict(dy=1, tail=-2, wave=2),
        dict(eyes="blink", wave=3),
        dict(tail=1, wave=4),
        dict(dy=-1, wave=5),
    ]


def swim(i):
    """Dragged: she speeds along the surface, foam at her nose, her tail beating."""
    return dict(dy=2 - (i % 2), tilt=-4, tail=(-3, -1, 2, -1)[i % 4], wave=i * 2, eyes="wide" if i % 4 == 0 else "open",
                mouth="open", foam=[44 - (i % 2), 4 + (i % 3) * 2], drops=[(43, 36 - (i % 2) * 2)] if i % 2 else None,
                fx=[("speed", [(2, 33 + (i % 2), 4), (2, 37, 3)])])


def run_right():
    return [swim(i) for i in range(8)]


def run_left():
    return [dict(swim(i), flip=True) for i in range(8)]


def waving():
    """She waves her tail high, flukes up then down."""
    return [
        dict(tail=(-6, -2)[i % 2], dy=-(i % 2), eyes="happy", mouth="open", wave=i,
             drops=[(6, 14 + i)] if i % 2 else None, fx=[("heart", 38, 10 - i)] if i >= 2 else None)
        for i in range(4)
    ]


def jumping():
    return [
        dict(dy=2, wave=0),
        dict(dy=-5, tilt=10, eyes="wide", mouth="open", wave=1, drops=[(12, 36), (36, 35)], foam=[24]),
        dict(dy=-8, eyes="happy", mouth="open", tail=-2, wave=2, drops=[(10, 31), (38, 30)]),
        dict(dy=-4, tilt=-8, wave=3, drops=[(9, 37), (39, 36)]),
        dict(dy=1, eyes="happy", wave=4, foam=[12, 36], drops=[(8, 36), (40, 35), (14, 33)]),
    ]


def failed():
    """Her spout fizzles out and she sinks, glum, under a little rain cloud."""
    glum = dict(eyes="sad", mouth="flat", dy=5)
    return [
        dict(eyes="wide", mouth="flat", spout=3),
        dict(eyes="sad", mouth="flat", spout=1, dy=1, wave=1),
        dict(glum, dy=3, wave=2, fx=[("wbubbles", [(38, 38, 1), (40, 34, 2)])]),
        dict(glum, wave=3, fx=[("wbubbles", [(39, 31, 2), (37, 36, 1)])]),
        dict(glum, wave=4, fx=[("cloud", 0), ("wbubbles", [(38, 27, 2)])]),
        dict(glum, wave=5, fx=[("cloud", 1)]),
        dict(glum, eyes="blink", wave=0, fx=[("cloud", 0)]),
        dict(glum, wave=1, fx=[("cloud", 1)]),
    ]


def waiting():
    """She blows a spout, again and again, while waiting for your answer."""
    return [
        dict(spout=h, dy=(0, 0, -1, -1, 0, 1)[i], wave=i, eyes="blink" if i == 5 else "open",
             fx=[("bubble", min(3, 1 + i // 2))])
        for i, h in enumerate((0, 4, 8, 10, 6, 2))
    ]


def running_work():
    """She swims laps: out of the water nose first, over, and back in."""
    return [
        dict(dy=6, dx=2, tilt=20, wave=0, foam=[32]),
        dict(dy=-1, dx=1, tilt=15, wave=1, drops=[(14, 38), (18, 35)], mouth="open"),
        dict(dy=-4, tilt=0, wave=2, eyes="happy", mouth="open", tail=-2),
        dict(dy=-2, tilt=-15, wave=3),
        dict(dy=5, tilt=-20, wave=4, foam=[34, 38], drops=[(38, 34), (42, 36)]),
        dict(dy=11, tilt=-15, wave=5, foam=[26, 32], drops=[(40, 38)]),
    ]


def review():
    """Task done: a big jump out of the water, under a burst of stars."""
    return [
        dict(dy=3, eyes="happy", wave=0, foam=[24]),
        dict(dy=-6, dx=2, tilt=15, eyes="wide", mouth="open", wave=1, drops=[(12, 36), (16, 32), (34, 34)]),
        dict(dy=-9, tilt=5, eyes="happy", mouth="open", tail=-2, wave=2,
             fx=[("stars_burst", [(6, 10, True), (42, 18, False)])]),
        dict(dy=-5, tilt=-15, eyes="happy", mouth="open", wave=3, fx=[("stars_burst", [(5, 18, False), (42, 8, True)])]),
        dict(dy=4, eyes="happy", wave=4, foam=[10, 38], drops=[(6, 30), (10, 26), (38, 27), (42, 31), (24, 24)]),
        dict(dy=1, eyes="happy", mouth="open", wave=5, drops=[(5, 36), (43, 37)]),
    ]


ANIMS = [("idle", idle()), ("running-right", run_right()), ("running-left", run_left()), ("waving", waving()),
         ("jumping", jumping()), ("failed", failed()), ("waiting", waiting()), ("running", running_work()),
         ("review", review())]
