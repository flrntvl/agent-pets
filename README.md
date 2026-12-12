# agent-pets

Tiny animated companions ("pets") for Orca, Codex and other AI coding agents, in the `.codex-pet` format.

Site: https://pets.flrntvl.dev (work in progress)

## Project structure

```
agent-pets/
├── pets/            # one folder per pet: pet.json, spritesheet.webp, meta.json, and draw.py if drawn in code
├── .github/
│   ├── workflows/
│   │   ├── deploy.yml     # builds and deploys the site to GitHub Pages
│   │   ├── validate.yml   # checks every pull request: pets and site build
│   │   └── bump-hugo.yml  # opens a pull request when Hugo has a new release
│   └── dependabot.yml    # keeps the GitHub Actions up to date
├── scripts/         # Python scripts that draw, check and package the pets
│   ├── build_pet.py      # draws a pet's spritesheet.webp from its draw.py, with an optional GIF preview
│   ├── validate_pets.py  # checks that every pet follows the format
│   ├── make_zips.py      # builds the downloadable zips into site/static/downloads/
│   └── drawing/          # toolkit used by the draw.py files: canvas, outlines, shared effects and colours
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
- `meta.json`, used by the site only: `author`, `license`, `kind` (species, e.g. "Dragon"), `summary` (one short line for the gallery card), and, optionally, their French translations `kind_fr`, `summary_fr`, `description_fr` (the French pages fall back to English).

## Running the site locally

Requires [Hugo](https://gohugo.io/), ideally the version in `.hugo-version` (`brew install hugo` on macOS), and Python 3.

```sh
python3 scripts/make_zips.py   # once, and again after changing a pet
cd site
hugo server
```

Then open http://localhost:1313/. The page reloads automatically when you edit a file.

### Python scripts

`scripts/build_pet.py` and `scripts/validate_pets.py` need [Pillow](https://python-pillow.org/). Install it once,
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
python3 scripts/build_pet.py <id>             # or --all; add --preview for a GIF in out/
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
(`.github/workflows/deploy.yml`): it builds the zips, builds the site with Hugo and publishes it to GitHub Pages.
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
