# agent-pets

Tiny animated companions ("pets") for Orca, Codex and other AI coding agents, in the `.codex-pet` format, and the site that presents them: https://pets.flrntvl.dev (Hugo, GitHub Pages). See README.md for the folder layout and local commands.

## Working with the maintainer

- Everything in the repo (code, comments, docs, commit messages) is in English, whatever language the conversation is in.
- He commits and pushes himself: leave changes uncommitted.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/): `type(scope): description`, imperative and lower case, e.g. `feat(site): add the gallery section`, `fix(pets): keep braise-black's wing inside its cell`. Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`. Scopes: `site`, `pets`, `scripts`, `skills`, `ci`. Breaking changes get a `!` (`feat(pets)!: …`). An issue goes in the footer, never in the subject (with squash merges, a trailing `(#N)` there is a PR number): `Closes #N` if the commit resolves it (GitHub closes it on push to `main`), `Refs #N` if it only contributes. Use this format whenever you write or suggest a commit message.
- Show him previews of a new or changed pet before finalising it: he iterates on look and feel, especially faces.
- The site only shows what exists. Don't advertise tools or features that aren't built yet (e.g. a "View the script" link waits until the pet page has it).

## The `.codex-pet` format

```
pets/<id>/
├── pet.json           # required, read by Orca and Codex
├── spritesheet.webp   # required
├── meta.json          # ours, read by the site only
└── draw.py            # ours, optional: the code that draws spritesheet.webp (hand-drawn pets have none)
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

A pet that is another version of an existing one (a colour variant like `braise-black`, a redrawn version like `timini-v2`) adds `"variant_of": "<base id>"`. The base pet has none, and a variant can't be the base of another one (no chains): the validator checks both.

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

- Zips are flat: `pet.json` and `spritesheet.webp` at the root, no wrapping folder, no `meta.json`. They are named `<id>.agent-pet.zip` on purpose, so that the file name isn't tied to Codex; the install page says it holds a `.codex-pet` bundle.
- **Orca**: unzip, then status bar → Pet menu → "Import .codex-pet bundle…" → select the folder. Don't document `orca pet import`: it is only in an open PR (stablyai/orca#26411).
- **Windows**: the picker only shows folders, and some Orca versions then look for `pet.json` one level up, failing with "bundle doesn't contain pet.json" / "Le bundle ne contient pas pet.json". Workaround: copy both files into a subfolder and import that subfolder.
- **Codex**: copy the folder to `~/.codex/pets/<id>/` (Windows: `%USERPROFILE%\.codex\pets\<id>\`), then Settings → Pets → Refresh.

## Pets

- Keep them original: no brands or logos, no copyrighted characters (turn such requests into an original design), don't copy another artist's pet.
- Every pet must read well at 60 px and at 360 px: check both before shipping.
- Contributed pets: `CONTRIBUTING.md` holds the rules (original, the 9 rows, 60 and 360 px, one pet per pull request; pull requests only, no submission by issue) and an open license with its SPDX id in `meta.json`: CC BY 4.0 recommended, CC0 or CC BY-SA accepted, never NC or ND. The guide's "Share it in the gallery" section (`{#share}`, linked from the home page) sums them up and links to it: keep both in step with the validator and the format.
- Say how a pet was made. The maintainer's pets were designed by him and drawn in code by Claude, so each `draw.py` header says "Designed by Florent Val, drawn in code with Claude (Anthropic)." and "Licensed under CC BY 4.0, like the rest of this pet (see meta.json)."; no "©" line (authorship of AI-written code is uncertain). A `draw.py` follows its pet's license, never the MIT of `scripts/`: running it reproduces the artwork.

## Drawing code (`scripts/`)

Each pet drawn in code has a `pets/<id>/draw.py`; `scripts/drawing/` is the shared toolkit; the scripts run with Pillow only (no numpy: the maintainer's Mac has Python 3.9, CI has 3.13, and no numpy version fits both). Locally, use the repo's `.venv` (`source .venv/bin/activate`). The README ("Adding a pet", "How a draw.py works") is the user documentation; what follows is what isn't obvious from it.

```
python3 scripts/new_pet.py <id> --from <existing-id>   # copy of a pet's draw.py, pet.json/meta.json with TODOs, first sheet
python3 scripts/build_pet.py <id> | --all              # draw.py → spritesheet.webp, rewritten only if pixels change
                             --preview                 # also out/<id>.gif (Orca timings), <id>.png, <id>-sizes.png (60/180/360 px)
                             --check                   # compare pixels with the current sheet, write nothing
                             --out DIR                 # write DIR/<id>/spritesheet.webp + pet.json instead
python3 scripts/validate_pets.py [<id> ...]            # run by CI on pull requests
python3 scripts/make_zips.py                           # flat zips into site/static/downloads/, stdlib only
python3 scripts/pet_dates.py                           # site/data/pet_dates.json from git, stdlib only
```

- `new_pet.py` is a shortcut, not a requirement. Copying the closest pet is recommended to draw in code (a `draw.py` is 250 to 500 lines, and a working copy shows a result at once), but a pet may also have a `draw.py` written from scratch, or no `draw.py` at all (a hand-drawn sheet). Accept all three in contributions.
- A `draw.py` defines `render(pose) -> Image` (48 × 52 RGBA) and `ANIMS`, the 9 rows in order with their frame counts. A pose is a plain dict read by `render`, e.g. `{"eyes": "happy", "arms": ((-11, 2), (13, -9)), "dy": -2, "fx": [("spark", [(40, 12)])]}`; `rot`/`rot_center` and `flip` are applied by `drawing/sheet.py` after `render`, never inside it (that would flip twice).
- Toolkit: `canvas.py` (`Layer` with `px`, `rect`, `ell`, `disc`, `poly`, `line`, `outlined()`; `Frame`; `recolor_rows`), `effects.py` (`fx(effects, hcx, hcy)`, the list of effects at the top; an unknown name raises), `colors.py`, `sheet.py`, `preview.py`, `pets.py` (`load`, `variant`). Two line colours: `OUTLINE` (34, 28, 26), the default of `outlined()`, and `INK` (24, 22, 30), darker, for faces.
- `build_pet.py` never writes `pet.json` or `meta.json`: they are the source of truth.
- **Pixel check**: any refactor of the toolkit or a `draw.py` that isn't meant to change the look must leave `build_pet.py --all --check` at "identical" for every pet. Some pets keep pet-local code on purpose because the shared version differs by a few pixels: `sire-commit` (a `Layer` subclass: `px` truncates, its own `disc` and outline colour; its own effects) and `bambou` (its own `speed`, `dust`, `impact`).
- Colour variants: `render, ANIMS = variant("braise", BODY=…, …)` loads a fresh copy of the base pet's module and replaces module-level colours (names are checked). For dark bodies, override the face line colour (`FACE_LINE`) so closed eyes stay visible.
- `validate_pets.py` checks: lower-case id folder with the 3 files plus an optional `draw.py`, nothing else; `pet.json` has exactly the 4 fields with `id` = folder name; `meta.json` has `author`, `license`, `kind` and `summary`, and no unknown field; an optional `variant_of` names an existing pet that isn't a variant itself; no field still starting with "TODO" (`new_pet.py` writes them); the sheet is a lossless WebP, 1536×1872 with alpha, every frame drawn, unused cells empty, no pixel touching a cell edge; if there is a `draw.py`, the sheet is exactly what it draws (so changing `braise` also fails `braise-black` until both are rebuilt). It must not require the `*_fr` translations.
- `skills/create-pet/SKILL.md` is the agent skill for drawing a new pet (the method: brief, closest pet, palette, face shown before animating, row by row, previews, texts, validation); `.claude/skills/create-pet` links to it so Claude Code finds it here. Keep it in step with the scripts and the README.
- Illustration pets (drawn at ×4 on 768×832, outline from a dilated silhouette, downsampled with Lanczos) aren't supported by the toolkit yet.

## Site

- **Hugo** (chosen to try something new instead of Astro; Jekyll lacks native i18n). Config in `site/hugo.toml`; `../pets` is mounted as `assets/pets`. FR/EN with Hugo's i18n (`site/i18n/`), English by default, all pages under `/en/` and `/fr/`. The root `/` (`layouts/alias.html`) sends visitors to the language they last picked with the switch (`localStorage` `pets-lang`, saved by `assets/js/site.js`), else their browser's, else English; GitHub Pages can't read `Accept-Language`, hence a script.
- Words: in English, "pet" everywhere you act or find your way (gallery, buttons, search), as in the apps (Orca's Pet menu, Codex's Settings → Pets); "companion" only describes them (tagline, intro). In French, « compagnon », since « pet » means something else there: « pet » stays only in the guide's and install page's titles and addresses (how-to searches; every title also ends with "Agent Pets"), in the guide (the format's term, next to `pet.json`; its lead defines it), and in the apps' own words (menu Pet, dossier des pets de Codex); the install page introduces it once (« un compagnon (un « pet », dans Codex et Orca) »).
- Gallery (`/en/gallery/`, `/fr/gallery/`, layout `layouts/gallery.html`, added by the same content adapter as the pet pages): every pet, newest first, with a search (name, kind, summary, id; accents ignored), a kind select with the number of pets of each kind (not a row of buttons: it must scale to many kinds) and a sort order (recently added, recently updated: a pet never changed counts from the day it was added, by name) with a button to reverse it (each order starts in its natural direction: newest first, A to Z), kept in the URL. The home page shows only 8 pets, random on each visit, and links to it; the menu's "Gallery" goes there. No pagination: all the cards are in the page (hidden cards load no sprite), so the search sees every pet; if the gallery grows past ~60 pets, prefer a "Show more" button and lazy sprites. Filters only appear when they mean something: no author or "drawn in code" filter until there are pets by other authors or hand-drawn ones. A "Hide other versions" checkbox was tried and dropped (3 variants out of 13, an obscure label); if variants multiply, group them instead: one card per character, with "3 versions" leading to the others.
- Pet pages (`/en/<id>/`, `/fr/<id>/`, layout `layouts/pet.html`): one per pet and language, generated from `pets/` by a content adapter (`site/content/_content.gotmpl`), so a pet added by PR gets its pages automatically. Other versions of a pet come from `variant_of` in `meta.json`, never from the id (a shared prefix proved too fragile): a page lists its family (the base and every pet with `variant_of` = the base) in a short line under the metadata and in a "See also" section of cards (`_partials/pet-card.html`, shared with the gallery).
- Pet dates ("Added", and "Updated" if the sheet changed on a later day) come from git, read by `scripts/pet_dates.py` from the commits that touch `spritesheet.webp`, never from `meta.json`: they can't be forgotten or go stale. Text-only changes don't count; an uncommitted pet has no dates. Pages show the day; the gallery orders by the exact commit time (`created_at`, `updated_at`), so two pets added the same day still come newest first.
- JavaScript only where needed, as vanilla Web Components. `assets/js/gallery.js`, on the home page and the gallery: `<pet-shuffle>` (8 random cards on the home page; without JavaScript, the newest 8) and `<pet-gallery>` (search and filters; without JavaScript, every pet and no controls). `assets/js/pet-page.js`, loaded on pet pages only: `<pet-sprite>` (state buttons and size slider of the large preview) and `<pet-preview>` (the "Preview in Orca" modal, a native `<dialog>`, markup in `_partials/orca-preview.html`). They share one state and size, and step frames with Orca's real timings. `assets/js/site.js`, on every page, also defines `<copy-code>` (a "Copy" button on a code block; none without JavaScript or a writable clipboard). `assets/js/guide.js`, on pages with the guide layout: `<guide-toc>` marks the section being read in the table of contents. Without JavaScript, pages still work: the preview plays idle and the controls stay hidden.
- Sprites (`_partials/pet-sprite.html`) are pure CSS. Decorative sprites (states, gallery) use a fast, even pace; the hero's three pets each play one moment of a session (working, waiting, done: they tell the story and never move in step, captioned with the state and the colour of its dot in the Orca modal) at Orca's rhythm a quarter slower (`--pace`, also used by a hovered card's working row), and the pet page preview its idle row with Orca's real timings (`"timing" "orca"`, in CSS for idle, running, waiting and review), then `<pet-sprite>` steps every state of the preview.
- Social previews (`_partials/social-meta.html`, from `head.html`): Open Graph tags and X's `summary_large_image` card on every page but the not-found one. The 1200 × 630 PNG image is made by Hugo's image processing (`_partials/og-image.html`): first idle frame, nearest-neighbour at a scale that keeps the art's pixels whole (×2.5 alone, ×2 side by side), on the light background; a pet page shows its pet, the other pages the hero's pets (`heroPets` in `hugo.toml`, shared with the home page). Nothing to maintain by hand, and the hashed file names change with the sheets, so cached previews get refreshed.
- Search engines: titles put the page's own words first and the site's name last ("Braise, pixel art dragon · Agent Pets"), except on the home page ("Agent Pets · " + `home_title`); the gallery's says what it holds (`gallery_page_title`), not its menu label; every page has its own description (the pet's, `gallery_description`, front matter `description`, else `home_description`). JSON-LD (`_partials/structured-data.html`): `WebSite` on the home page, `ImageObject` with author and license on a pet page. Search engines index `<img>`, never CSS backgrounds, so a pet page's large preview is an `<img>` of the first idle frame (`_partials/pet-still.html`, published as `/pets/<id>/<id>.png` for a meaningful file name; `"still" true` in `pet-sprite.html`) whose own picture gets a content box 0 px wide (padding fills the box): the animation plays on its background as on every other sprite. `robots.txt` (`layouts/robots.txt`) points to the sitemap, whose `<lastmod>` for pets comes from `pet_dates.json` through the content adapter.
- Menu (`_partials/header.html`): Gallery, Install, Guide, GitHub. Every link but GitHub is a page, never an anchor of the home page (landing in the middle of a long page was confusing), and is marked as the current page (`aria-current`, bold and underlined) on its own page.
- Home page: hero, states, 8 pets, the install steps in short (linking to the install page), then "Create" in two sentences with buttons to the guide and to its "Share it in the gallery" section (`#share`): the details live in the guide and the install page, not on the home page. No label above the sections' titles (it only repeated them), nor above the gallery's, guide's and install page's (the menu marks the current page): a small label stays only where it informs (the hero's, a pet's kind, the not-found page's 404). The install steps keep their numbers.
- Install page (`content/install.en.md`, `install.fr.md`, layout `layouts/guide.html`; `/en/install/`, `/fr/installer/`): download, unzip, import in Orca (with the Windows workaround) or copy into Codex's pets folder (with an `unzip` one-liner), for people and for searches like "install a Codex pet". No table of contents (`toc: false`: the page is short). Keep it in step with "Installing a pet" above.
- Guide (`content/guide.en.md`, `guide.fr.md`, layout `layouts/guide.html`; `/en/make-a-pet-for-codex-and-orca/`, `/fr/creer-un-pet-pour-codex-et-orca/`), linked from the menu and from the home page's "Create" section: how to make a pet (format, sheet, the 9 animations, three ways to draw it, install, contribute), for people and for searches like "make a Codex pet"; its title names Codex and Orca, since a pet works in every app that reads the format. Markdown with a `lead` and a table of contents of its h2 (a box under the lead; from 1100 px, a column on the right that stays in view while reading, its current section marked); the `{{< sheet pet="…" >}}` shortcode shows a whole sheet with its grid, `{{< sheet-rows pet="…" >}}` its 9 animations (`_partials/pet-rows.html`, shared with the pet page). Keep it in step with the format, the scripts and the README, like the skill. Code blocks go through `layouts/_markup/render-codeblock.html`: never highlighted (they take the site's own dark code style). A block whose fence names a language (`sh`, `json`, `text`) is something to copy: it goes in `<copy-code>`, which adds a "Copy" button in a column of its own (it never covers the code); a bare fence is an illustration (the folder tree) and gets none. Fence a prompt or a sentence as `text`: it wraps, where commands stay on one line.
- `DESIGN.md` describes the site's look as built (principles, colour and type tokens, layout, motion, components): keep it in step with `main.css`. Design rules that the code doesn't make obvious: no rounded corners anywhere and no shadows (1 px borders); no rule between sections (space and headings separate them), only around the page (header, footer) and inside components; JetBrains Mono for the wordmark, labels, numbers, file names, code and every button, Inter for the rest; code blocks and the Orca modal stay dark in both themes. Fonts are self-hosted (no Google Fonts).
- Legal notice (`content/legal.en.md`, `legal.fr.md`, layout `layouts/legal.html`, linked from the footer): required in France even for a personal site. Personal and non-commercial: publisher "Florent Val (flrntvl)", host GitHub, Inc. It states that the site sets no cookies, has no analytics and loads nothing from other domains, and lists what `localStorage` keeps (theme, language): update it if any of that changes (analytics, embeds, a third-party font…).
- Not-found page (`content/not-found.en.md`, `not-found.fr.md`, layout `layouts/not-found.html`): GitHub Pages serves a single `/404.html` for every unknown URL, so Hugo's `404` kind (one per language under `/en/` and `/fr/`) is disabled and the English page is written to `/404.html`. Under `/fr/…` (or for a visitor whose saved or browser language is French), `_partials/not-found-lang.html` fetches `/fr/404.html` and swaps in its body, title and `lang`, keeping the address and the 404 status; that is also why it loads `site.js` itself, after the swap. Not indexed (`noindex`, not in the sitemap); the language switch there goes to the other language's home page.
- Theme: `<html data-theme>`, set before first paint from the saved choice (`localStorage` `pets-theme`) or the system setting, which it keeps following live until the visitor clicks the toggle.

Pet page spec:
- Breadcrumb; a large preview, with the caption of the state it shows under it in its frame (not under a group of buttons: it would seem to belong to that group), state buttons as segmented controls in two groups, "Agent" (idle, working, waiting, done: what the agent is doing) and "Mouse" (hovered, dragged: what you do), as wide as the preview (two per row on phones; the modal keeps them on one row, the groups apart, except on phones, where it fills the screen: size and close button on top, then the state buttons two per row, then the IDE), and a size slider from 60 to 360 px, default 180, applied to the height.
- "Preview in Orca", a button under the preview's controls (it shares their state and size): a dark modal mimicking a generic agent IDE (title bar, worktree sidebar whose status dot follows the state: amber working, blue waiting, green done; a fake terminal whose lines follow the state; status bar), with the pet floating bottom-right at the chosen size, jumping on hover and running left or right when dragged. Its own state buttons and size slider stay in sync with the page's. Keep it generic: don't copy Orca's real UI.
- Name, kind, author, description, "Download .zip" and "View the script", metadata (file, size, date added and last updated, Orca and Codex compatible, license), links to other versions of the pet.
- Below 960 px, one column in this order: the kind, name and author; the preview, its caption and its controls together (what a button changes must stay in sight, without scrolling back up; the preview is 300 px high on phones so that they fit on the screen); the description and download (on purpose after the preview: you download once you have tried every state); the metadata (the DOM keeps the desktop order).
- Phones (640 px and less): states, cards and animations in two columns; sprites shrink with `--fit` (a container's multiplier of the inline `--scale`).
- "All of its animations": the 9 rows playing side by side, with frame counts and when each plays.
- Install instructions for Orca and Codex, the Codex folder as one copyable block per system (macOS and Linux, Windows).
- "See also": the other versions of the pet, as gallery cards, only if it has some.
- Previous/next pet links.

## Deployment

- `.github/workflows/deploy.yml`, on push to `main`: `scripts/validate_pets.py` (an invalid pet stops the deployment) → `scripts/make_zips.py` → `scripts/pet_dates.py` (needs the whole history: `fetch-depth: 0`, in `validate.yml` too) → `hugo --minify --panicOnWarning` in `site/` → GitHub Pages. Hugo's version is pinned in `.hugo-version` (read by `deploy.yml` and `validate.yml`); keep the local version in step.
- `.github/workflows/bump-hugo.yml`, every Monday (or by hand): if Hugo has a newer release, opens a `ci: bump hugo…` PR that bumps `.hugo-version` (it can't live in the workflows: `GITHUB_TOKEN` may never change files in `.github/workflows/`). The PR's author is the `github-actions` bot, an outside contributor for the repo, so its `validate.yml` run waits for "Approve and run workflows". Needs "Allow GitHub Actions to create and approve pull requests" in Settings → Actions → General.
- `.github/workflows/validate.yml`, on pull requests: `scripts/validate_pets.py` (Pillow, pinned in `requirements.txt`), then the same build as the deployment. Read-only token, no secrets, `pull_request` (never `pull_request_target`).
- Repo settings: ruleset on `main` (no deletion, no force push), squash merge only, approval required for workflows of outside contributors. Dependabot (`.github/dependabot.yml`) bumps the GitHub Actions monthly.
- Pages source is "GitHub Actions"; the custom domain `pets.flrntvl.dev` is set in Settings → Pages (a `CNAME` file is ignored with Actions). DNS at OVH: `CNAME pets → flrntvl.github.io.`. `.dev` is HSTS-preloaded, so the site is unreachable until GitHub issues the certificate; then turn on "Enforce HTTPS".
