"""Colours shared by the toolkit and the pets, as RGBA tuples.

Each pet defines its own palette in its draw.py; these are the colours of the outline,
of the shared effects, and a few accents that several pets reuse.
"""

TRANSPARENT = (0, 0, 0, 0)

# Lines
OUTLINE = (34, 28, 26, 255)  # the 1 px outline that Layer.outlined() draws around a body part
INK = (24, 22, 30, 255)  # a darker line for faces and small details

# Whites
WHITE = (250, 250, 250, 255)
WARM_WHITE = (247, 247, 242, 255)  # speech bubble, "zzz", music note

# Accents
YELLOW = (255, 230, 90, 255)
GOLD = (236, 184, 64, 255)
GOLD_D = (176, 120, 40, 255)
ORANGE = (250, 140, 50, 255)
RED = (226, 60, 60, 255)

# Effects
HEART = (220, 64, 84, 255)
BUG = (60, 130, 90, 255)
BUG_L = (120, 200, 140, 255)
BUG_WING = (220, 236, 255, 255)
CLOUD = (110, 110, 128, 255)
RAIN = (150, 220, 255, 255)  # rain under the cloud, sweat drop
SMOKE = (170, 170, 184, 255)
SMOKE_D = (120, 120, 136, 255)
SPEED = (200, 210, 220, 255)  # speed lines, dust
WATER = (170, 220, 250, 255)
WATER_L = (230, 248, 255, 255)
CONFETTI = [(255, 90, 110, 255), (255, 210, 70, 255), (90, 200, 255, 255), (130, 230, 130, 255), (200, 130, 255, 255)]
