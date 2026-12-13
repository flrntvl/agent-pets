---
title: How to make a pet for Codex and Orca
slug: make-a-pet-for-codex-and-orca
description: "How to make your own animated pet for Codex and Orca: the .codex-pet format, the sprite sheet and its 9 animations, three ways to draw it, then install and share it."
lead: "A pet is a small animated companion that reacts to what your coding agents are doing, in Codex, Orca and any app that reads the .codex-pet format. It takes two files: a pet.json and a sprite sheet. Here is the format, how to draw one and how to try it."
layout: guide
---

## What a pet is made of

A pet is a folder named after its id, with two files:

```
my-pet/
├── pet.json
└── spritesheet.webp
```

`pet.json` gives its name and where to find its sheet:

```json
{
  "id": "my-pet",
  "displayName": "My Pet",
  "description": "One plain sentence about your pet.",
  "spritesheetPath": "spritesheet.webp"
}
```

- `id`: lower case, digits and dashes, the same as the folder's name.
- `displayName`: the name Codex and Orca show.
- `description`: one sentence about the pet.
- `spritesheetPath`: the sheet's file name, next to `pet.json`.

Keep exactly these four fields: nothing else is part of the format.

## The sprite sheet

The sheet is a single image of **1536 × 1872 px**, on a transparent background, saved as **lossless WebP**. It is a
grid of **8 columns and 9 rows** of 192 × 208 px cells. Each row holds one animation, whose frames read left to right;
cells a row doesn't use stay fully transparent.

{{< sheet pet="braise" >}}

Two rules make the difference between a sheet that works and one that glitches:

- **No pixel may touch the edge of its cell.** The apps cut the sheet along the grid: a pixel on the edge would show
  up in the next frame. Leave a margin of a few pixels.
- **Keep the character in the same place from one frame to the next**, feet on the same line, so that it doesn't
  wobble when an animation loops or when the app switches from one row to another.

## The 9 animations

Each row is a state of the pet. Here are Braise's, playing:

{{< sheet-rows pet="braise" >}}

A few things to know before drawing them:

- **`idle`** plays most of the time, so make it calm: a breath, a blink. In Orca, its 6 frames last 1680, 660, 660,
  840, 840 and 1920 ms: the first and last ones are held.
- **`running`, `waiting` and `review`** say what your agents are doing: working, waiting for you, done. They are what
  gives a pet its personality: let it do something of its own while the agents work.
- **The other rows** play in Orca at an even pace, about 120 to 150 ms per frame, with a longer last frame.
- **`waving` and `failed`** are part of the format but not played by Orca yet. Draw them anyway: a complete sheet
  stays ready when they are.

Orca shows the pet at any size from 60 to 360 px high, 180 by default. Look at yours at both ends: at 60 px, the face
must still read; at 360 px, every pixel shows.

## Three ways to draw it

### By hand, in a pixel art editor

Draw each frame in the editor you like, then lay the frames out on the 8 × 9 grid. A handy way: draw at 48 × 52 px
per frame, then scale the whole sheet by 4 with nearest-neighbour (no smoothing), so that each pixel of the art
becomes a sharp 4 × 4 square. If your editor can't export lossless WebP, export a PNG and convert it with Python and
[Pillow](https://python-pillow.org/):

```sh
python3 -c "from PIL import Image; Image.open('sheet.png').save('spritesheet.webp', lossless=True)"
```

### In code, from a copy of an existing pet

Most pets in this gallery are drawn in Python: each one has a `draw.py` that describes the character and its 9
animations, and a script turns it into the sheet. Clone the
[agent-pets repository](https://github.com/flrntvl/agent-pets), then start from the pet closest to yours:

```sh
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt   # Pillow
python3 scripts/new_pet.py hedgehog --from timini --name "Hedgehog"
python3 scripts/build_pet.py hedgehog --preview
```

`new_pet.py` copies the pet's drawing code into `pets/hedgehog/`, with a `pet.json` and a `meta.json` whose `TODO`
placeholders you fill in; `build_pet.py` draws the sheet and writes previews
into `out/`: an animated GIF with Orca's timings, the whole sheet, and the pet at 60, 180 and 360 px. Change the
palette first, then the shapes, then what the pet does in each state. The
[README](https://github.com/flrntvl/agent-pets#how-a-drawpy-works) explains how a `draw.py` works.

### With an AI coding agent

The repository comes with a `create-pet` skill that walks an agent through the method that drew the pets here: the
brief, the closest pet, the palette, the face, then the animations row by row, with previews along the way. In a clone
of the repository, open Claude Code and type:

```text
/create-pet a little hedgehog who waters his plants while my agents work
```

The agent asks you about the character, shows you its face before animating it, and previews it at 60 and 360 px
before finishing. Other agents can follow the same steps from `skills/create-pet/SKILL.md`.

## Try it in Codex and Orca

- **Codex**: copy the folder into `~/.codex/pets/` (on Windows, `%USERPROFILE%\.codex\pets\`), then go to Settings,
  Pets, Refresh.
- **Orca**: open the Pet menu in the status bar, choose "Import .codex-pet bundle…" and select the folder. On Windows,
  if Orca says the bundle doesn't contain `pet.json`, copy both files into a subfolder and import that subfolder.

If you drew your pet in code, `build_pet.py` can write a folder ready to import, with its `pet.json`:

```sh
python3 scripts/build_pet.py hedgehog --out ~/Desktop/pets
```

## Share it in the gallery {#share}

The [gallery](../gallery/) is open to everyone, and every pet keeps its author's name. It welcomes:

- an original character: no brands, logos or copyrighted characters, and no copy of another artist's pet;
- all 9 animations, readable at 60 px and at 360 px;
- an open license that lets anyone use, share and adapt it: CC BY 4.0, like the other pets, or CC0, CC BY-SA…

To add yours, open a pull request on the [repository](https://github.com/flrntvl/agent-pets) with a folder `pets/<id>/` holding:

- `pet.json` and `spritesheet.webp`;
- a `meta.json` for the site, with your GitHub handle, the license, the pet's kind and a one-line summary;
- its `draw.py`, if you drew it in code.

Before you open it, check your pet as the repository does on every pull request:

```sh
python3 scripts/validate_pets.py hedgehog
```

Once it is merged, your pet gets its own page, its download and its place in the gallery. The repository's
[CONTRIBUTING.md](https://github.com/flrntvl/agent-pets/blob/main/CONTRIBUTING.md) has the details: the licenses,
the steps, and what happens after you open the pull request.
