# agent-pets

Tiny animated companions ("pets") for Orca, Codex and other AI coding agents, in the `.codex-pet` format, and the site that presents them: https://pets.flrntvl.dev (Hugo, GitHub Pages). See README.md for the folder layout and local commands.

## Working with the maintainer

- Everything in the repo (code, comments, docs, commit messages) is in English, whatever language the conversation is in.
- He commits and pushes himself: leave changes uncommitted.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/): `type(scope): description`, imperative and lower case, e.g. `feat(site): add the gallery section`, `fix(pets): keep braise-black's wing inside its cell`. Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`. Scopes: `site`, `pets`, `generator`, `scripts`, `ci`. Breaking changes get a `!` (`feat(pets)!: …`). Use this format whenever you write or suggest a commit message.
- Show him previews of a new or changed pet before finalising it: he iterates on look and feel, especially faces.
- The site only shows what exists. Don't advertise tools or features that aren't built yet (e.g. the generator commands and the agent skill in the "Create" section wait until they exist).

## The `.codex-pet` format

```
pets/<id>/
├── pet.json           # required, read by Orca and Codex
├── spritesheet.webp   # required
└── meta.json          # ours, read by the site only
```

`pet.json` has exactly these 4 fields, never more: we don't know how Orca and Codex validate it.

```json
{
  "id": "braise",
  "displayName": "Braise",
  "description": "One plain sentence, in English.",
  "spritesheetPath": "spritesheet.webp"
}
```

`meta.json` holds everything else:

```json
{
  "author": "flrntvl",
  "license": "CC-BY-4.0",
  "kind": "Dragon",
  "kind_fr": "Dragon",
  "summary": "One short line for the gallery card.",
  "summary_fr": "Une ligne courte pour la carte de la galerie.",
  "description_fr": "La même phrase, en français."
}
```

Languages: English is the default and lives in `pet.json` (`description`, shown by Orca and Codex) or in the plain `meta.json` fields (`kind`, `summary`). Translations are `<field>_fr` in `meta.json`; never copy the English text there. Translations are optional for contributors: French pages fall back to English (`site/layouts/_partials/pet-data.html`). The maintainer's pets have all of them; offer to translate a contributed pet that lacks them. Tone: short, "while your agents are working / while they wait for you / when it's done".

### Sprite sheet

- 1536 × 1872 px, transparent background, lossless WebP: 8 columns × 9 rows of 192 × 208 px cells, one animation per row, read left to right. Unused cells stay fully transparent.
- No pixel may touch a cell edge: it would bleed into the next cell.

| Row | Name            | Frames | When Orca plays it (Dec 2026)       |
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

Orca's frame timings (read from its source in Dec 2026): idle `1680, 660, 660, 840, 840, 1920` ms; the other rows use a fixed delay per frame and a longer last one: running 120/220, waiting 150/260, review 150/280, jumping 140/280, running-left/right 120/220. Orca's size setting goes from 60 to 360 px (180 by default) and applies to the frame height.

### Installing a pet (for user docs)

- Zips are flat: `pet.json` and `spritesheet.webp` at the root, no wrapping folder, no `meta.json`.
- **Orca**: unzip, then status bar → Pet menu → "Import .codex-pet bundle…" → select the folder. Don't document `orca pet import`: it is only in an open PR (stablyai/orca#26411).
- **Windows**: the picker only shows folders, and some Orca versions then look for `pet.json` one level up, failing with "bundle doesn't contain pet.json" / "Le bundle ne contient pas pet.json". Workaround: copy both files into a subfolder and import that subfolder.
- **Codex**: copy the folder to `~/.codex/pets/<id>/` (Windows: `%USERPROFILE%\.codex\pets\<id>\`), then Settings → Pets → Refresh.

## Pets

- Keep them original: no brands or logos, no copyrighted characters (turn such requests into an original design), don't copy another artist's pet.
- Every pet must read well at 60 px and at 360 px: check both before shipping.

## Generator (Python, not imported yet)

The pets were drawn by Python scripts (Pillow + numpy) from an earlier session; they still have to be imported into `generator/` and turned into a small CLI. Until then, `scripts/make_zips.py` builds the zips and `scripts/validate_pets.py` checks the pets (the future `validate`). How the scripts work:

- Each pet is a module with `render(pose) -> Image` and an `ANIMS` list of 9 `(row_name, [pose, ...])`. A pose is a plain dict, e.g. `{"eyes": "happy", "arms": ((-11, 2), (13, -9)), "dy": -2, "fx": [("spark", [(40, 12)])]}`.
- **Pixel** pets (all current ones): a `Layer` helper (`px`, `rect`, `ell`, `poly`, `line`, `disc`) on a 48×52 RGBA canvas, one layer per body part with an automatic 1-px dark outline, composited back to front, then scaled ×4 with nearest-neighbour.
- **Illustration** pets: a `Canvas` drawn at ×4 (768×832), outline from a dilated silhouette, downsampled with Lanczos.
- Shared effects (bubble, heart, bug, spark, stars, zzz, confetti, fireworks…), per-frame `rot` and `flip` (`running-left` usually mirrors `running-right`).
- Colour variants (`bloup-blue`, `braise-black`) override palette constants of a base pet; for dark bodies, also override the face line colour so closed eyes stay visible.

Planned CLI:

```
python -m generator new <id> --from <existing-id>
python -m generator build <id>        # or --all: sheet, pet.json, preview GIF (Orca timings), flat zip
python -m generator validate          # run by CI on pull requests
```

`validate` checks what `scripts/validate_pets.py` checks today (its docstring lists them): lower-case id folder with only the 3 files; `pet.json` has exactly the 4 fields with `id` = folder name; `meta.json` has `author`, `license`, `kind` and `summary`, and no unknown field; the sheet is a lossless WebP, 1536×1872 with alpha, every frame drawn, unused cells empty, no pixel touching a cell edge. It must not require the `*_fr` translations.

## Site

- **Hugo** (chosen to try something new instead of Astro; Jekyll lacks native i18n). Config in `site/hugo.toml`; `../pets` is mounted as `assets/pets`. FR/EN with Hugo's i18n (`site/i18n/`), English by default, all pages under `/en/` and `/fr/`. The root `/` (`layouts/alias.html`) sends visitors to the language they last picked with the switch (`localStorage` `pets-lang`, saved by `assets/js/site.js`), else their browser's, else English; GitHub Pages can't read `Accept-Language`, hence a script.
- Pet pages (`/en/<id>/`, `/fr/<id>/`, layout `layouts/pet.html`): one per pet and language, generated from `pets/` by a content adapter (`site/content/_content.gotmpl`), so a pet added by PR gets its pages automatically. Colour variants are found by id prefix (`braise` ↔ `braise-black`).
- JavaScript only where needed, as vanilla Web Components, in `assets/js/pet-page.js`, loaded on pet pages only: `<pet-sprite>` (state buttons and size slider of the large preview) and `<pet-preview>` (the "Preview in Orca" modal, a native `<dialog>`, markup in `_partials/orca-preview.html`). They share one state and size, and step frames with Orca's real timings. Without JavaScript, pages still work: the preview plays idle and the controls stay hidden.
- Sprites (`_partials/pet-sprite.html`) are pure CSS. Decorative sprites (hero, states, gallery) use a fast, even pace; the pet page preview uses Orca's real timings (`"timing" "orca"` in CSS for idle, then `<pet-sprite>` for every state).
- Design rules that the code doesn't make obvious: no rounded corners anywhere and no shadows (1 px borders); JetBrains Mono for the wordmark, labels, numbers, file names, code and every button, Inter for the rest; code blocks and the Orca modal stay dark in both themes. Fonts are self-hosted (no Google Fonts).
- Theme: `<html data-theme>`, set before first paint from the saved choice (`localStorage` `pets-theme`) or the system setting, which it keeps following live until the visitor clicks the toggle.

Pet page spec:
- Breadcrumb; a large preview with state buttons as a segmented control (idle, working, waiting, done, hover, dragged) and a size slider from 60 to 360 px, default 180, applied to the height.
- "Preview in Orca": a dark modal mimicking a generic agent IDE (title bar, worktree sidebar whose status dot follows the state: amber working, blue waiting, green done; a fake terminal whose lines follow the state; status bar), with the pet floating bottom-right at the chosen size, jumping on hover and running left or right when dragged. Its own state buttons and size slider stay in sync with the page's. Keep it generic: don't copy Orca's real UI.
- Name, kind, author, description, "Download .zip" and "View the script", metadata (file, size, Orca and Codex compatible, license), links to colour variants.
- "All of its animations": the 9 rows playing side by side, with frame counts and when each plays.
- Install instructions for Orca and Codex, previous/next pet links.

## Deployment

- `.github/workflows/deploy.yml`, on push to `main`: `scripts/make_zips.py` → `hugo --minify --panicOnWarning` in `site/` → GitHub Pages. Hugo's version is pinned in `.hugo-version` (read by `deploy.yml` and `validate.yml`); keep the local version in step.
- `.github/workflows/bump-hugo.yml`, every Monday (or by hand): if Hugo has a newer release, opens a `ci: bump hugo…` PR that bumps `.hugo-version` (it can't live in the workflows: `GITHUB_TOKEN` may never change files in `.github/workflows/`). The PR's author is the `github-actions` bot, an outside contributor for the repo, so its `validate.yml` run waits for "Approve and run workflows". Needs "Allow GitHub Actions to create and approve pull requests" in Settings → Actions → General.
- `.github/workflows/validate.yml`, on pull requests: `scripts/validate_pets.py` (Pillow, pinned in `requirements.txt`), then the same build as the deployment. Read-only token, no secrets, `pull_request` (never `pull_request_target`).
- Repo settings: ruleset on `main` (no deletion, no force push), squash merge only, approval required for workflows of outside contributors. Dependabot (`.github/dependabot.yml`) bumps the GitHub Actions monthly.
- Pages source is "GitHub Actions"; the custom domain `pets.flrntvl.dev` is set in Settings → Pages (a `CNAME` file is ignored with Actions). DNS at OVH: `CNAME pets → flrntvl.github.io.`. `.dev` is HSTS-preloaded, so the site is unreachable until GitHub issues the certificate; then turn on "Enforce HTTPS".
