# agent-pets

Tiny animated companions ("pets") for Orca, Codex and other AI coding agents, in the `.codex-pet` format.

Site: https://pets.flrntvl.dev

## Project structure

```
agent-pets/
├── pets/            # one folder per pet: pet.json, spritesheet.webp, meta.json, and draw.py if drawn in code
├── .github/
│   ├── workflows/
│   │   ├── deploy.yml     # checks the pets, builds and deploys the site to GitHub Pages
│   │   ├── validate.yml   # checks every pull request: pets and site build
│   │   └── bump-hugo.yml  # opens a pull request when Hugo has a new release
│   └── dependabot.yml    # keeps the GitHub Actions up to date
├── scripts/         # Python scripts that draw, check and package the pets
│   ├── new_pet.py        # starts a new pet from a copy of an existing one
│   ├── build_pet.py      # draws a pet's spritesheet.webp from its draw.py, with an optional GIF preview
│   ├── validate_pets.py  # checks that every pet follows the format, and matches its draw.py
│   ├── make_zips.py      # builds the downloadable zips into site/static/downloads/
│   ├── pet_dates.py      # reads when each pet was added and last changed from git, for the site
│   └── drawing/          # toolkit used by the draw.py files: canvas, outlines, shared effects and colours
├── skills/
│   └── create-pet/  # agent skill: how to design and draw a new pet with an AI coding agent
├── site/            # the website, built with Hugo
│   ├── hugo.toml    # site configuration (title, languages, base URL…)
│   ├── assets/      # CSS and JavaScript (Web Components) processed by Hugo
│   ├── content/     # _content.gotmpl: one page per pet, generated from pets/
│   ├── i18n/        # interface translations: fr.toml and en.toml
│   ├── layouts/     # HTML templates (Go templates) that render every page
│   └── static/      # files copied as-is to the site root: fonts, generated zips
├── .hugo-version    # the Hugo version used by the workflows
├── requirements.txt # Python dependencies (Pillow, for the scripts)
├── CLAUDE.md        # project notes for Claude Code
└── LICENSE          # MIT license (code)
```

### `.codex-pet` format

Each pet lives in `pets/<id>/`:

- `pet.json`: `id`, `displayName`, `description` (in English), `spritesheetPath`, read by Orca and Codex.
- `spritesheet.webp`: 1536 × 1872 px, 8 columns × 9 rows of 192 × 208 px cells, one animation per row.
- `meta.json`, used by the site only: `author`, `license`, `kind` (species, e.g. "Dragon"), `summary` (one short line for the gallery card), and, optionally, their French translations `kind_fr`, `summary_fr`, `description_fr` (the French pages fall back to English). Another version of an existing pet (a colour variant, a redrawn version) also has `variant_of`, the id of the original pet: their pages then link to each other in a "See also" section.
- `draw.py`, optional: the Python code that draws `spritesheet.webp` (see below). Hand-drawn pets don't have one.

## Adding a pet

There are three ways; pick the one that suits you.

1. **From a copy of an existing pet**, to draw in code: recommended. A `draw.py` is 250 to 500 lines (nine
   animations, eyes, arms, props, effects). Starting from a pet that works, you see a result at once, then change it
   step by step: palette first, then shapes, then what it does in each state. Pick the closest pet: `timini` for an
   animal on four legs with a tail, `brume` for a floating character, `boulon` or `sire-commit` for a character that
   holds things.

   ```sh
   python3 scripts/new_pet.py <new-id> --from <existing-id> --name "Name" --author <your-handle>
   ```

   It creates `pets/<new-id>/` with a copy of the drawing code, a `pet.json` and a `meta.json` whose `TODO`
   placeholders you fill in (the validator refuses them until then), and a first sprite sheet.
2. **From scratch, in code**: write `pets/<id>/draw.py` yourself (see below), add `pet.json` and `meta.json`, then
   run `python3 scripts/build_pet.py <id>`.
3. **By hand, without code**: draw `spritesheet.webp` in the pixel-art tool you like, following the format above
   and the rows below, and add `pet.json` and `meta.json`. No `draw.py` needed.

**With an AI coding agent.** The `create-pet` skill (`skills/create-pet/SKILL.md`) walks the agent through the
method that drew the pets here: brief, closest pet, palette, face, animations, previews, texts. It works in a clone
of this repo, since it uses the scripts and the existing pets. Claude Code finds it on its own
(`.claude/skills/create-pet` links to it): open Claude Code in the repo and ask, for instance:

```
Create a new pet: a small fox who juggles while my agents work, naps while they wait for me, and does a backflip when it's done.
```

or type `/create-pet`. The agent asks you about the character, shows you its face before animating it, and previews
it at 60 and 360 px before finishing. For another agent, point it to `skills/create-pet/SKILL.md`.

In every case, look at the pet at 60 px and at 360 px (Orca's smallest and largest sizes), then check it with
`python3 scripts/validate_pets.py <id>`. The scripts need Pillow: see "Python scripts" below. To share it in the
gallery, [CONTRIBUTING.md](CONTRIBUTING.md) says what is accepted and how to open the pull request.

| Row | Animation       | Frames | When Orca plays it                  |
|-----|-----------------|--------|-------------------------------------|
| 0   | `idle`          | 6      | Nothing running                     |
| 1   | `running-right` | 8      | The user drags the pet to the right |
| 2   | `running-left`  | 8      | The user drags the pet to the left  |
| 3   | `waving`        | 4      | Not played by Orca yet              |
| 4   | `jumping`       | 5      | Mouse hover                         |
| 5   | `failed`        | 8      | Not played by Orca yet              |
| 6   | `waiting`       | 6      | An agent needs the user's input     |
| 7   | `running`       | 6      | An agent is working                 |
| 8   | `review`        | 6      | The task is done                    |

Unused cells stay fully transparent, and no pixel may touch the edge of its cell: it would bleed into the next one.

### How a `draw.py` works

- It starts with `from drawing import …`: the toolkit in `scripts/drawing/` (canvas, outlines, shared effects and
  colours).
- Each frame is drawn on a 48 × 52 px canvas, then scaled ×4 with nearest-neighbour into its 192 × 208 cell.
- `render(pose)` returns one frame. Each body part (wings, tail, body, head…) goes on its own `Layer`, drawn with
  `px`, `rect`, `ell`, `disc`, `poly` and `line`; `layer.outlined()` adds a 1 px outline, and `frame.put(…)` stacks
  the layers back to front.
- A pose is a plain dict that `render` reads, e.g. `dict(eyes="happy", arms=((-9, 0), (12, -12)), fx=[("heart", 38, 5)])`.
  Its keys are the pet's own, except `rot` (with `rot_center`) and `flip`, which `build_pet.py` applies to the frame.
- `ANIMS` lists the nine rows above, in order: `[("idle", [pose, …]), ("running-right", […]), …]`.
- Shared effects (speech bubble, hearts, sparks, smoke, fireworks…) are listed at the top of
  `scripts/drawing/effects.py`.
- A colour variant only changes colours: `render, ANIMS = variant("braise", BODY=(…), WING=(…))`, see
  `pets/braise-black/draw.py`.
- Its first lines say what the pet is, who designed it and how it was drawn, its license, and how to build it.

## Running the site locally

Requires [Hugo](https://gohugo.io/), ideally the version in `.hugo-version` (`brew install hugo` on macOS), and Python 3.

```sh
python3 scripts/make_zips.py   # once, and again after changing a pet
python3 scripts/pet_dates.py   # the same: dates shown on each pet's page
cd site
hugo server
```

Then open http://localhost:1313/. The page reloads automatically when you edit a file. After adding a pet,
run both scripts again and restart `hugo server` (Ctrl+C, then `hugo server`): a running server doesn't notice a new
folder in `pets/`.

Each pet's page shows when it was added and, if its drawing changed since, when it was last updated. Nothing to fill
in: `scripts/pet_dates.py` reads them from git, from the commits that change the pet's `spritesheet.webp` (a change to
its texts doesn't count). A pet only gets its dates once committed.

### Python scripts

`scripts/new_pet.py`, `build_pet.py` and `validate_pets.py` need [Pillow](https://python-pillow.org/). Install it once,
in a virtual environment (a `.venv/` folder, ignored by git):

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Then run `source .venv/bin/activate` in each new terminal before using the scripts (your prompt shows `(.venv)`),
or call `.venv/bin/python` instead of `python3`.

To check the pets as CI does on pull requests:

```sh
python3 scripts/validate_pets.py      # or: python3 scripts/validate_pets.py <id>
```

To draw a pet's sprite sheet from its `draw.py`:

```sh
python3 scripts/build_pet.py <id> --preview   # or --all; previews in out/: GIF, whole sheet, 60/180/360 px
python3 scripts/build_pet.py --all --check    # every sheet still matches its draw.py?
python3 scripts/build_pet.py <id> --out ~/Desktop/pets   # write it elsewhere, with pet.json: ready to import in Orca
```

To build the static site into `site/public/`:

```sh
cd site
hugo --minify
```

## Deployment

Every push to `main` deploys the site to https://pets.flrntvl.dev with GitHub Actions
(`.github/workflows/deploy.yml`): it checks the pets with `scripts/validate_pets.py` (if one is invalid, nothing is
deployed and the live site stays as it was), builds the zips, reads the pet dates from git, builds the site with Hugo
and publishes it to GitHub Pages.
The custom domain is set in the repo settings (Settings → Pages), not in a `CNAME` file.

Every pull request is checked by `.github/workflows/validate.yml`: `scripts/validate_pets.py`, then the same
build as the deployment, which must pass without warnings.

### Keeping Hugo up to date

The workflows install the Hugo version written in `.hugo-version`. Every Monday (or by hand from the Actions tab),
`.github/workflows/bump-hugo.yml` compares it with Hugo's latest release and, if there is a newer one, opens a
`ci: bump hugo from … to …` pull request that changes that file, assigned to the maintainer.

Why a workflow of our own: Dependabot only updates dependencies declared in formats it knows (`package.json`,
`go.mod`, Dockerfiles, the actions in `uses:` lines…). Hugo is downloaded with `curl` from a version number, which
Dependabot can't track.

Why `.hugo-version` and not a variable in the workflows: a workflow's own token (`GITHUB_TOKEN`) may never change
files in `.github/workflows/`, so the version has to live outside that folder.

To merge a bump:

1. Open the pull request and click **Approve and run workflows**. Its author is the `github-actions` bot, which isn't
   a collaborator of the repo, so the "Require approval for all external contributors" setting holds its checks
   until the maintainer approves them, like those of any outside contributor.
2. Once `Validate` passes, merge it.
3. Update the local Hugo: `brew upgrade hugo`.

One-time setup, already done: Settings → Actions → General → Workflow permissions → "Allow GitHub Actions to create
and approve pull requests".

## License

- Code of the scripts (`scripts/`) and the site: [MIT](LICENSE).
- Each pet (its `draw.py`, sprite sheet and previews, under `pets/`): designed by Florent Val, drawn in code with Claude (Anthropic), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), unless its `meta.json` says otherwise.
- The [Inter](https://rsms.me/inter/) and [JetBrains Mono](https://www.jetbrains.com/lp/mono/) fonts, self-hosted in `site/static/fonts/`, are licensed under the SIL Open Font License 1.1 ([Inter](site/static/fonts/Inter-OFL.txt), [JetBrains Mono](site/static/fonts/JetBrainsMono-OFL.txt)).
