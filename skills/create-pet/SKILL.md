---
name: create-pet
description: Create a new animated pet (a .codex-pet companion for Orca and Codex) in the agent-pets repo, drawn in Python code as pixel art, from the brief to a validated sprite sheet. Use when the user wants a new pet, a colour variant of a pet, or to redesign one.
---

# Create a pet

A pet is a small pixel-art character that Orca and Codex show while AI agents work. In this repo, most pets are
drawn in code: `pets/<id>/draw.py` describes the character and its 9 animations, and `scripts/build_pet.py` turns it
into `pets/<id>/spritesheet.webp`. Read the README sections "`.codex-pet` format", "Adding a pet" and "How a
`draw.py` works" before starting.

The user directs, you draw. Show them what you draw early and often: they will iterate on the look, faces above all.

## Setup

The scripts need Pillow. From the repo root, once:

```sh
python3 -m venv .venv && source .venv/bin/activate && python3 -m pip install -r requirements.txt
```

Then `source .venv/bin/activate` in each new shell, or call `.venv/bin/python` instead of `python3`.

## Method, in the order that works

1. **Brief.** Agree with the user on an original character (never an existing or copyrighted one, no brand or logo:
   turn such a request into an original design) and on one idea per state that matters:
   - `running`: what it does while agents work (warming a coffee with fire, typing, stirring a cauldron…);
   - `waiting`: while an agent waits for the user (dozing, tapping, a speech bubble…);
   - `review`: when the task is done (fireworks, a dance, confetti…).
   Keep the other rows simple: `idle` breathes and blinks, `jumping` on mouse hover, `running-right` and
   `running-left` when dragged, `waving`, `failed` (a small sulk).
   Pick an id (lower case, digits, dashes) and a display name.

2. **Start from the closest pet.** List them with `ls pets/` and read a few `draw.py`. Then:
   ```sh
   python3 scripts/new_pet.py <id> --from <closest-id> --name "Name" --author <user's handle>
   ```
   An animal on four legs with a tail: `timini`. A floating character: `brume`. A character holding props: `boulon`,
   `sire-commit`. A colour variant of an existing pet: write a `draw.py` that only calls `variant()` (see
   `pets/braise-black/draw.py`) instead of copying. Any other version of an existing pet (colour variant, redrawn
   version) gets `"variant_of": "<base id>"` in its `meta.json`, so their pages link to each other.

3. **Palette first.** In `draw.py`, three tones per material (base, shadow, light), an outline colour, a few accents.
   Name every colour as a module constant. Chibi proportions: a big head and a small body, so the face reads at 60 px.

4. **Shape the idle pose and show it.** Change the shapes in `render()`, then:
   ```sh
   python3 scripts/build_pet.py <id> --preview
   ```
   Open `out/<id>-sizes.png` (key frames at 60, 180 and 360 px, light and dark backgrounds) and `out/<id>.png` (the
   whole sheet), and show them to the user. Ask for feedback on the face (eyes, mouth, markings) before animating:
   that's where most iterations happen.

5. **Animate row by row**, following the brief: write each row's poses in `ANIMS` (row names and frame counts are
   fixed: the build refuses anything else). Prefer small offsets (1 or 2 px) over redrawing: bobbing, blinking,
   swaying tails and wings. Props and the shared effects (`fx`, listed at the top of `scripts/drawing/effects.py`)
   carry the story. `running-left` usually mirrors `running-right` with `flip=True`.

6. **Check edges after every build.** `build_pet.py` reports any frame that touches the edge of its cell (it would
   bleed into the next one in Orca). Usual culprits: jumps, wide arms, rotations, long effects. Lower the jump,
   shorten the speed lines, or rotate around a better `rot_center`.

7. **Preview and iterate.** `out/<id>.gif` plays six states with Orca's real timings. Look at the pet at 60 px and at
   360 px, on light and dark backgrounds, and show the user before calling it done.

8. **Texts.** Replace every `TODO` (the validator refuses them):
   - `pet.json` `description`: one plain sentence in English, shown by Orca and Codex. Tone: what it does "while
     your agents work", "while they wait for you", "when it's done";
   - `meta.json`: `kind` (species, e.g. "Dragon"), `summary` (one short line for the gallery card). French
     translations (`kind_fr`, `summary_fr`, `description_fr`) are optional: offer them, never copy the English text;
   - the header of `draw.py`: what the pet is, "Designed by <user>, drawn in code with <you, e.g. Claude
     (Anthropic)>." and the license line. Be honest about who drew what.

9. **Validate**, then let the user commit:
   ```sh
   python3 scripts/validate_pets.py <id>
   ```

10. **Tell the user how to see the pet on the local site**, since neither happens on its own:
    - run `python3 scripts/make_zips.py`, so that its "Download .zip" button works;
    - once the pet is committed, run `python3 scripts/pet_dates.py`, so that its page shows the day it was added
      (dates come from git: an uncommitted pet has none);
    - restart `hugo server` (Ctrl+C, then `hugo server -s site`): a running server doesn't notice a new folder in
      `pets/`, so the new pet and the updated pet count only show after a restart.
    The live site only changes once the pet is committed and pushed to `main`.

## Rules

- `pet.json` has exactly `id`, `displayName`, `description`, `spritesheetPath`: nothing else, ever.
- Never edit `spritesheet.webp` by hand when there is a `draw.py`: the validator checks the sheet is exactly what the
  code draws. Change the code, then rebuild.
- Don't change `scripts/drawing/` to draw one pet: keep pet-specific code in its `draw.py`. A toolkit change must
  leave `python3 scripts/build_pet.py --all --check` at "identical" for every other pet.
- Changing a pet's drawing also changes its colour variants: rebuild them too (`--all`).

## Lessons learned

- No text and no UI symbols that can be misread: a green check mark and a scroll were rejected.
- Effects must never hide the face (an owl's hat once covered its eyes).
- For a dark-bodied variant, override the face line colour (`FACE_LINE` in `braise`) so closed eyes and the mouth stay visible.
- Keep shapes readable at 60 px: a smoke puff once looked like a dumbbell. When in doubt, simplify.
