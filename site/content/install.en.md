---
title: How to install a pet in Codex and Orca
slug: install
description: "Install an animated pet in Codex or Orca in a minute: download its zip, unzip it, then import it in Orca or copy it into Codex's pets folder. On macOS, Linux and Windows."
lead: "A pet is a folder with two files, pet.json and spritesheet.webp. Download one, unzip it and hand it to your app: it takes a minute."
eyebrow: Install
layout: guide
toc: false
---

## 1. Download a pet

Pick a pet in the [gallery](../gallery/): its page shows all of its animations and has a **Download the .zip** button.
You get a file like `braise.agent-pet.zip`: a `.codex-pet` bundle, zipped.

## 2. Unzip it

The zip holds two files, `pet.json` and `spritesheet.webp`, with no folder around them. Most systems unzip them into
a folder named after the zip; keep them together in a folder, ideally named after the pet (`braise`).

## 3. Import it

### In Orca

Open the Pet menu in the status bar, choose "Import .codex-pet bundle…" and select the folder. The pet shows up at
once.

On Windows, the picker only shows folders. If Orca says the bundle doesn't contain `pet.json`, copy both files into
a subfolder and import that subfolder.

### In Codex

Copy the folder into Codex's pets folder, then go to Settings, Pets, Refresh:

- macOS and Linux: `~/.codex/pets/braise/`
- Windows: `%USERPROFILE%\.codex\pets\braise\`

On macOS and Linux, one command unzips the download straight into the right place:

```sh
unzip ~/Downloads/braise.agent-pet.zip -d ~/.codex/pets/braise
```

## Make your own

Every pet here is a sprite sheet that follows the .codex-pet format. The [guide](../make-a-pet-for-codex-and-orca/)
shows how to draw one, by hand, in code or with an AI agent, and how to share it in the gallery.
