---
title: Installer un pet dans Codex et Orca
slug: installer
description: "Installe un pet animé dans Codex ou Orca en une minute : télécharge son zip, dézippe-le, puis importe-le dans Orca ou copie-le dans le dossier des pets de Codex. Sous macOS, Linux et Windows."
lead: "Un compagnon (un « pet », dans Codex et Orca), c'est un dossier avec deux fichiers, pet.json et spritesheet.webp. Télécharge-le, dézippe-le et confie-le à ton outil : c'est l'affaire d'une minute."
eyebrow: Installation
layout: guide
toc: false
---

## 1. Télécharge un compagnon

Choisis un compagnon dans la [galerie](../gallery/) : sa page montre toutes ses animations et propose un bouton
**Télécharger le .zip**. Tu obtiens un fichier comme `braise.agent-pet.zip` : un bundle `.codex-pet`, zippé.

## 2. Dézippe-le

Le zip contient deux fichiers, `pet.json` et `spritesheet.webp`, sans dossier autour. La plupart des systèmes les
dézippent dans un dossier au nom du zip ; garde-les ensemble dans un dossier, idéalement au nom du compagnon (`braise`).

## 3. Importe-le

### Dans Orca

Ouvre le menu Pet de la barre d'état, choisis « Import .codex-pet bundle… » et sélectionne le dossier. Le
compagnon apparaît tout de suite.

Sous Windows, le sélecteur n'affiche que les dossiers. Si Orca répond « Le bundle ne contient pas pet.json », copie
les deux fichiers dans un sous-dossier et importe ce sous-dossier.

### Dans Codex

Copie le dossier dans le dossier des pets de Codex, puis va dans Réglages, Pets, Refresh :

- macOS et Linux : `~/.codex/pets/braise/`
- Windows : `%USERPROFILE%\.codex\pets\braise\`

Sous macOS et Linux, une seule commande dézippe le téléchargement directement au bon endroit :

```sh
unzip ~/Downloads/braise.agent-pet.zip -d ~/.codex/pets/braise
```

## Crée le tien

Chaque compagnon d'ici est une planche de sprites au format .codex-pet. Le [guide](../creer-un-pet-pour-codex-et-orca/)
explique comment en dessiner un, à la main, en code ou avec un agent IA, et comment le partager dans la galerie.
