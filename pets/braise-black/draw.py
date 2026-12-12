# Braise Black: Braise with a charcoal body and red wings. Same drawing, other colours.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py braise-black
from drawing import variant

render, ANIMS = variant(
    "braise",
    BODY=(64, 62, 80, 255),
    BODY_D=(40, 38, 52, 255),
    BODY_L=(104, 100, 124, 255),
    BELLY=(214, 180, 120, 255),
    BELLY_D=(176, 140, 86, 255),
    WING=(210, 62, 72, 255),
    WING_D=(142, 34, 50, 255),
    CHEEK=(200, 96, 120, 255),
    FACE_LINE=(238, 230, 246, 255),  # light, so closed eyes and the mouth show on the dark face
)
