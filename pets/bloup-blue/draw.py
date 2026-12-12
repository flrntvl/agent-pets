# Bloup Blue: Bloup in shades of blue. Same drawing, other colours.
# Designed by Florent Val, drawn in code with Claude (Anthropic).
# Licensed under CC BY 4.0, like the rest of this pet (see meta.json).
# Build: python3 scripts/build_pet.py bloup-blue
from drawing import variant

render, ANIMS = variant(
    "bloup",
    LINE=(36, 48, 104, 255),
    SKIN=(156, 204, 250, 255),
    SKIN_D=(108, 158, 226, 255),
    SKIN_L=(208, 232, 255, 255),
    BELLY=(232, 244, 255, 255),
    GILL=(72, 104, 222, 255),
    GILL_D=(46, 66, 170, 255),
    FIN=(196, 224, 255, 255),
    SPOT=(122, 172, 236, 255),
    MOUTH=(54, 66, 140, 255),
    BLUSH=(244, 150, 186, 255),
    BLUSH_S=(236, 100, 150, 255),
)
