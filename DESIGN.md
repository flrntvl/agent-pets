# Design

How https://pets.flrntvl.dev looks and behaves, as built today. The pets are the colour and the motion: the site
around them stays quiet, square and neutral, so that a 48 × 52 px drawing remains the most striking thing on every
page. Everything here lives in `site/assets/css/main.css`; when the two disagree, the stylesheet is right and this
file is out of date.

## Principles

- **The pets come first.** The interface is greyscale with one blue accent for links and focus; the only other
  colours are the pets' own and the three state colours (below).
- **Square.** No rounded corners anywhere (`border-radius: 0` on every element), no shadows, no gradients. Surfaces
  are separated by 1 px borders.
- **Space, not rules.** No line between sections: space and headings separate them. Borders frame the page (header,
  footer) and structure the inside of components (cards, panels, metadata, segmented controls).
- **Labels only where they inform.** A small mono label above a title stays only where it says something the title
  doesn't: the hero's audience, a pet's kind, "404". The menu marks the current page, so pages don't repeat their
  own name above their title.
- **Show, then explain.** Every state is shown playing before it is described; a pet page lets you try every state
  before the download button.
- **Works without JavaScript.** Scripts add controls (state buttons, size slider, search, filters, copy buttons, the
  table of contents' marker); without them, pages are complete and sprites play their idle row.
- **Only what exists.** Never advertise a tool, filter or link that isn't built yet.

## Colour

Tokens on `:root`, switched by `<html data-theme="dark">` (set before first paint from the saved choice, else the
system setting).

| Token           | Light     | Dark      | Use                                                      |
|-----------------|-----------|-----------|----------------------------------------------------------|
| `--bg`          | `#FAFAF8` | `#0E0E10` | Page background                                          |
| `--surface`     | `#FFFFFF` | `#151518` | Cards, panels, segmented buttons                         |
| `--tile`        | `#F2F2EE` | `#1B1B1F` | Stage: the tinted square a sprite stands in              |
| `--text`        | `#18181B` | `#EDEDEF` | Headings, body text that matters, primary button fill    |
| `--text-2`      | `#3F3F46` | `#D4D4D8` | Leads, a pet's description                               |
| `--muted`       | `#55555E` | `#A1A1AA` | Body text of sections and prose                          |
| `--muted-2`     | `#6B6B73` | `#8E8E97` | Labels, captions, metadata terms                         |
| `--faint`       | `#8A8A93` | `#63636B` | Least important marks                                    |
| `--border`      | `#E7E7E3` | `#26262A` | Default 1 px border                                      |
| `--border-strong` | `#D9D9D4` | `#3A3A40` | Buttons and controls                                   |
| `--accent`      | `#3B5BDB` | `#8EA2F5` | Link hover, focus ring                                   |
| `--code-bg`     | `#18181B` | `#151518` | Code blocks: dark in both themes                         |
| `--code-text`   | `#E7E7E3` | `#E7E7E3` | Text and button of code blocks                           |

**State colours**, shared by the hero's captions and the "Preview in Orca" modal (status dot of the worktree):
working `#F5B748` (amber), waiting `#6E9BFF` (blue), done `#5BD18B` (green). They mark an agent's state and
nothing else.

**The Orca modal** has its own dark palette (`--ide-*` on `.orca`), the same in both themes: background `#121318`,
panels `#16181F`, bars `#1B1D24`, lines `#2A2C36`, text `#D4D6DE`, dim text `#8B8FA0`. On it, pressed buttons and the
focus ring turn light (`#FAFAF8`).

## Typography

Two self-hosted variable fonts (no request to another domain), subset to Latin:

- **Inter** (`--font-ui`) for reading: headings, body, descriptions, captions.
- **JetBrains Mono** (`--font-mono`) for what is a name, a value or an action: the wordmark, labels, a pet's kind,
  numbers, file names, code, and every button and segmented control.

Sizes in use (px):

| Role                                 | Size              | Weight | Tracking  |
|--------------------------------------|-------------------|--------|-----------|
| Hero title                           | `clamp(36, 6vw, 52)`, line-height 1.06 | 600 | −0.03em |
| Pet name (pet page)                  | 52, line-height 1.05 | 600 | −0.03em   |
| Section and page title (h1/h2)       | 32                | 600    | −0.02em   |
| Prose h2 (guide, install, legal)     | 20                | 600    | −0.01em   |
| Lead (hero, guide)                   | 18, line-height 1.6 |      |           |
| Prose h3, step and panel titles      | 17                | 600    |           |
| Pet description                      | 17, line-height 1.6 |      |           |
| Body, prose, section leads           | 16, line-height 1.6–1.65 |   |           |
| Card name                            | 16                | 600    |           |
| Card summary, captions               | 14, line-height 1.5 |      |           |
| Buttons, labels, code, metadata terms | 13 (mono)        | 500 for buttons |  |
| Kind, small mono notes, copy button  | 12 (mono)         |        |           |

Text is sentence case everywhere; no all-caps labels (the only exception is the fake IDE's section heading in the
Orca modal, which imitates an app).

## Layout

- **Page**: one centred column, `max-width: 1120px`, side padding 32 px (20 px on phones). The page is at least as
  tall as the window, so the footer stays at the bottom of short pages.
- **Sections**: `padding: 40px 0` (32 px on phones). A section's title sits 40 px above its content.
- **Text pages** (guide, install, legal): a reading column of at most 680 px. From 1100 px, the guide's table of
  contents becomes a 220 px column on the right that stays in view (sticky) and marks the section being read.
- **Grids** (`gap: 20px`): gallery cards `auto-fill, minmax(230px, 1fr)`; home states `auto-fit, minmax(220px, 1fr)`;
  a pet's 9 animations in 3 × 3, so that no row is left alone.
- **Breakpoints**:
  - `pointer: coarse`: controls grow from 38 to 44 px (touch target).
  - `≤ 960px`: the pet page becomes one column (head, preview with its caption and controls, description and
    download, metadata), reordered in CSS while the DOM keeps the desktop order.
  - `≤ 860px`: the header's links move under the wordmark, folded behind a menu button with JavaScript.
  - `≤ 640px` (phones): states, cards and animations in two columns, sprites shrunk with `--fit` (0.7 in the hero,
    0.8 elsewhere), the pet preview 300 px high so that it and its buttons fit on one screen, segmented controls two
    per row.

## Pixel art

- A sprite is one 192 × 208 px cell of the sheet, shown as a CSS background with `image-rendering: pixelated`, never
  smoothed. Its size is `--scale` (inline) × `--fit` (set by a container on phones).
- Sprites stand on a **stage**: a flat `--tile` square, no border inside cards, a 1 px border for the pet page's
  large preview (400 px high, 300 px on phones).
- Whole sheets (`{{< sheet >}}` in the guide) are shown at a quarter of their size, one screen pixel per pixel of the
  art, over their grid.
- Social preview images scale the first idle frame by a factor that keeps the art's pixels whole (×2.5 alone, ×2 side
  by side).

## Motion

Motion is the pets' own; the interface itself barely moves (a 0.15–0.2 s colour or border transition at most).

- **Decorative sprites** (home states, gallery cards) play a fast, even loop (idle: 1.3 s).
- **Orca's rhythm** (`data-timing="orca"`): the real frame timings, each row with its longer last frame. The pet
  page's preview plays it exactly; the hero and a hovered card play it a quarter slower (`--pace: 1.25`).
- **The hero tells a session**: three pets, each in one moment (working, waiting, done), never in step, captioned
  with the state and its colour dot.
- **Hovering a card** switches its pet to the working row.
- `prefers-reduced-motion: reduce` stops sprite animations (first frame shown), the theme transition and the fake
  terminal's cursor.

## Components

- **Button** (`.btn`): mono 13/500, 1 px `--border-strong`, transparent, square, `--control-h` high; hover darkens
  the border. **Primary** (`.btn-primary`) is filled with `--text` on `--bg`, inverted in both themes; one per group
  at most.
- **Segmented control** (`.segmented`): buttons sharing their borders, mono 13, on `--surface`; the pressed one
  (`aria-pressed="true"`) is filled with `--text`. `.segmented-fill` stretches them to the container's width. The
  pet page groups them by who acts: "Agent" (idle, working, waiting, done) and "Mouse" (hovered, dragged).
- **Card** (`_partials/pet-card.html`): `--surface`, 1 px `--border` (darkens on hover), 14 px padding; stage, name and
  kind on one line (kind under the name on phones), summary, author and a square download icon at the bottom.
- **Panel** (`.panel`): bordered `--surface` box for install instructions, side by side when they fit.
- **Code block**: dark in both themes, mono 13, line-height 1.8, scrolls sideways. Blocks meant to be copied (a fence
  with a language, a Codex path) get a "Copy" button in a column of their own, so it never covers the code; it reads
  "Copied" for 2 s. A sentence (fenced as `text`) wraps; commands stay on one line. Illustrations (a folder tree)
  get no button.
- **Size slider** (`.range`): a 2 px track and a 16 px square thumb, with the value in mono beside its label.
- **Metadata** (`.pet-meta`): a `dl` grid, terms in 13 px `--muted-2`, values in 14 px (13 px mono for file names).
- **State caption**: under the pet page's preview, attached to it (same border, no top border), on `--surface`,
  saying what the state shown means.
- **Eyebrow** (`.eyebrow`): mono 13 `--muted-2`, only where it informs (see Principles).
- **Focus**: the same square ring on everything focusable, `2px solid var(--accent)`, 2 px offset, keyboard only
  (`:focus-visible`); light on dark surfaces (code blocks, the Orca modal). Controls that share borders rise above
  their neighbours when focused, so the ring is never hidden.
- **"Preview in Orca" modal**: a native `<dialog>`, dark, imitating a generic agent IDE (title bar, worktree sidebar
  with a status dot, fake terminal, status bar) with the pet floating bottom right, over an almost opaque backdrop. On phones it fills the screen: the size and the
  close button on top, the state buttons two per row, the IDE in the height left. Generic on purpose: never copy
  Orca's real interface.

## Words

- English is the default; French is the other language. Interface text is sentence case, short, addressed to the
  reader ("you" / « tu »).
- "Pet" in English wherever you act or find your way (gallery, buttons, search), as in the apps; "companion" only to
  describe them. In French, « compagnon », except in the apps' own words and the format's term (see CLAUDE.md).
- Buttons say what happens: "Download .zip", "Preview in Orca", "Copy" → "Copied".
- The voice of the pets' lines: what they do "while your agents work / while they wait for you / when it's done".

## Don't

- Rounded corners, shadows, gradients, blur, or a second accent colour.
- A rule between sections, or a label that repeats the title under it.
- Smoothed (non-pixelated) sprites, or a scale that splits the art's pixels in a still image.
- Anything loaded from another domain (fonts, scripts, analytics): the legal notice says there is none.
- Controls that only work with JavaScript but show without it.
