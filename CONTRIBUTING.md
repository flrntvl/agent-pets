# Contributing

Contributions are welcome: a new pet for the gallery above all, but also fixes to the site and the scripts.
Everything in the repository (code, docs, commit messages, pull requests) is written in English.

## Adding a pet

### What the gallery accepts

- **An original character.** No brands or logos, no copyrighted characters (turn a well-known one into a design of
  your own), and no copy of another artist's pet.
- **A complete sprite sheet** in the `.codex-pet` format: all 9 animations drawn, a transparent background, no pixel
  touching the edge of its cell. The validator checks all of it.
- **A pet that reads well at 60 px and at 360 px**, Orca's smallest and largest sizes: its face must stay legible
  when small, and every pixel shows when large.
- **An open license** that lets anyone use, share and adapt it. CC BY 4.0 is recommended (the other pets use it);
  CC0 1.0 or CC BY-SA 4.0 are fine too. Licenses that forbid commercial use or changes (NC, ND) are not accepted.
  Write its [SPDX identifier](https://spdx.org/licenses/) in `meta.json`: `CC-BY-4.0`, `CC0-1.0`, `CC-BY-SA-4.0`.
  A `draw.py`, if there is one, is under the pet's license, since running it reproduces the artwork.
- **One pet per pull request.** A colour variant of it can come along (see `variant_of` below).

Drawn by hand, in code or with an AI agent: all three are welcome.

### Steps

1. Fork the repository and create `pets/<id>/`, the id in lower case, digits and dashes. The README's
   [Adding a pet](README.md#adding-a-pet) shows the three ways to draw it, and the
   [guide](https://pets.flrntvl.dev/en/make-a-pet-for-codex-and-orca/) explains the format and its 9 animations.
2. Fill in `pet.json`, with exactly its 4 fields, and `meta.json`: `author` (your GitHub handle), `license`, `kind`
   and `summary`. Another version of an existing pet (a colour variant, a redrawn version) adds `"variant_of"` with
   the id of the original. The French translations (`kind_fr`, `summary_fr`, `description_fr`) are optional: the
   maintainer can add them.
3. Look at it at 60 and 360 px. With a `draw.py`, `python3 scripts/build_pet.py <id> --preview` writes an animated
   GIF and the pet at both sizes to `out/`; otherwise, import it in Orca or Codex (see "Try it in Codex and Orca" in
   the guide).
4. Check it as the repository will: `python3 scripts/validate_pets.py <id>`. The scripts need Pillow:
   `python3 -m pip install -r requirements.txt`.
5. Open a pull request whose title follows the format of [commit messages](#commit-messages), for instance
   `feat(pets): add hedgehog`. A GIF of the pet in its description helps the review.

### What happens next

- The checks (the validator, then the site's build) start once the maintainer approves them, as for any outside
  contributor.
- The maintainer looks at the pet and may suggest changes, often to its face.
- Pull requests are squash-merged. Within minutes of the merge, the pet has its own page, its download and its place
  in the gallery, with your name.

## Other contributions

- **Bugs and ideas**: open an issue.
- **The site and the scripts**: the README explains how to [run the site locally](README.md#running-the-site-locally)
  and the [Python scripts](README.md#python-scripts). The scripts run with Pillow only, without numpy. A change to
  the drawing toolkit (`scripts/drawing/`) or to a `draw.py` that isn't meant to change how a pet looks must leave
  `python3 scripts/build_pet.py --all --check` at "identical" for every pet.

By contributing, you agree that your code is released under the [MIT license](LICENSE), like the site and the
scripts, and your pet under the license written in its `meta.json`.

## Commit messages

They follow [Conventional Commits](https://www.conventionalcommits.org/): `type(scope): description`, in the
imperative and in lower case, for instance `feat(pets): add hedgehog` or `fix(site): keep the footer at the bottom`.

- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`.
- Scopes: `site`, `pets`, `scripts`, `skills`, `ci`.
- An issue goes in the footer, never in the subject: `Closes #12` if the change resolves it, `Refs #12` if it only
  contributes.

With squash merges, the pull request's title becomes the commit's subject: give it the same format.
