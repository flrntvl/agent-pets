---
title: Créer un pet pour Codex et Orca
slug: creer-un-pet-pour-codex-et-orca
description: "Comment créer ton propre pet animé pour Codex et Orca : le format .codex-pet, la planche de sprites et ses 9 animations, trois façons de la dessiner, puis l'installer et le partager."
lead: "Un pet, c'est un petit compagnon animé qui réagit à ce que font tes agents de code, dans Codex, Orca et toutes les applications qui lisent le format .codex-pet. Il tient en deux fichiers : un pet.json et une planche de sprites. Voici le format, comment en dessiner un et comment l'essayer."
layout: guide
---

## De quoi est fait un pet

Un pet, c'est un dossier qui porte son identifiant, avec deux fichiers :

```
mon-pet/
├── pet.json
└── spritesheet.webp
```

`pet.json` donne son nom et l'emplacement de sa planche :

```json
{
  "id": "mon-pet",
  "displayName": "Mon Pet",
  "description": "Une phrase simple sur ton pet.",
  "spritesheetPath": "spritesheet.webp"
}
```

- `id` : minuscules, chiffres et tirets, comme le nom du dossier.
- `displayName` : le nom qu'affichent Codex et Orca.
- `description` : une phrase sur le pet.
- `spritesheetPath` : le nom du fichier de la planche, à côté de `pet.json`.

Garde exactement ces quatre champs : rien d'autre ne fait partie du format.

## La planche de sprites

La planche est une seule image de **1536 × 1872 px**, sur fond transparent, enregistrée en **WebP sans perte**.
C'est une grille de **8 colonnes et 9 rangées** de cases de 192 × 208 px. Chaque rangée contient une animation, ses
images se lisent de gauche à droite ; les cases qu'une rangée n'utilise pas restent entièrement transparentes.

{{< sheet pet="braise" >}}

Deux règles font la différence entre une planche qui marche et une planche qui déborde :

- **Aucun pixel ne doit toucher le bord de sa case.** Les applications découpent la planche selon la grille : un
  pixel sur le bord apparaîtrait dans l'image voisine. Garde une marge de quelques pixels.
- **Garde le personnage au même endroit d'une image à l'autre**, les pieds sur la même ligne, pour qu'il ne tremble
  pas quand une animation boucle ou quand l'application passe d'une rangée à une autre.

## Les 9 animations

Chaque rangée est un état du pet. Voici celles de Braise, en mouvement :

{{< sheet-rows pet="braise" >}}

Quelques repères avant de les dessiner :

- **`idle`** est jouée la plupart du temps : fais-la calme, une respiration, un clignement d'yeux. Dans Orca, ses
  6 images durent 1680, 660, 660, 840, 840 et 1920 ms : la première et la dernière sont tenues.
- **`running`, `waiting` et `review`** disent ce que font tes agents : ils bossent, ils t'attendent, c'est fini.
  Ce sont elles qui donnent sa personnalité au pet : laisse-le faire quelque chose à lui pendant que les agents
  travaillent.
- **Les autres rangées** sont jouées par Orca à un rythme régulier, autour de 120 à 150 ms par image, avec une dernière image
  plus longue.
- **`waving` et `failed`** font partie du format mais Orca ne les joue pas encore. Dessine-les quand même : une
  planche complète sera prête le jour où il les jouera.

Orca affiche le pet à n'importe quelle taille entre 60 et 360 px de haut, 180 par défaut. Regarde le tien aux deux
extrêmes : à 60 px, le visage doit rester lisible ; à 360 px, chaque pixel se voit.

## Trois façons de la dessiner

### À la main, dans un éditeur de pixel art

Dessine chaque image dans l'éditeur de ton choix, puis place les images sur la grille de 8 × 9. Une méthode pratique :
dessine en 48 × 52 px par image, puis agrandis toute la planche par 4 au plus proche voisin (sans lissage), pour que
chaque pixel du dessin devienne un carré net de 4 × 4. Si ton éditeur n'exporte pas en WebP sans perte, exporte un
PNG et convertis-le avec Python et [Pillow](https://python-pillow.org/) :

```sh
python3 -c "from PIL import Image; Image.open('planche.png').save('spritesheet.webp', lossless=True)"
```

### En code, à partir de la copie d'un pet existant

La plupart des pets de cette galerie sont dessinés en Python : chacun a un `draw.py` qui décrit le personnage et ses
9 animations, et un script en fait la planche. Clone le
[dépôt agent-pets](https://github.com/flrntvl/agent-pets), puis pars du pet le plus proche du tien :

```sh
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt   # Pillow
python3 scripts/new_pet.py herisson --from timini --name "Hérisson"
python3 scripts/build_pet.py herisson --preview
```

`new_pet.py` copie le code de dessin du pet dans `pets/herisson/`, avec un `pet.json` et un `meta.json` dont tu
remplis les `TODO` ; `build_pet.py` dessine la planche et écrit des aperçus dans `out/` : un GIF animé avec les
timings d'Orca, la planche entière, et le pet à 60, 180 et 360 px. Change d'abord la palette, puis les formes, puis ce
que fait le pet dans chaque état. Le [README](https://github.com/flrntvl/agent-pets#how-a-drawpy-works) (en anglais)
explique comment marche un `draw.py`.

### Avec un agent IA

Le dépôt fournit un skill `create-pet` qui guide un agent pas à pas, avec la méthode qui a dessiné les pets d'ici :
le brief, le pet le plus proche, la palette, le visage, puis les animations rangée par rangée, avec des aperçus au fil
de l'eau. Dans un clone du dépôt, ouvre Claude Code et tape :

```text
/create-pet un petit hérisson qui arrose ses plantes pendant que mes agents travaillent
```

L'agent te pose des questions sur le personnage, te montre son visage avant de l'animer, et te le fait voir à 60 et à
360 px avant de terminer. D'autres agents peuvent suivre les mêmes étapes dans `skills/create-pet/SKILL.md`.

## L'essayer dans Codex et Orca

- **Codex** : copie le dossier dans `~/.codex/pets/` (sous Windows, `%USERPROFILE%\.codex\pets\`), puis Réglages,
  Pets, Refresh.
- **Orca** : ouvre le menu Pet de la barre d'état, choisis « Import .codex-pet bundle… » et sélectionne le dossier.
  Sous Windows, si Orca répond « Le bundle ne contient pas pet.json », copie les deux fichiers dans un sous-dossier et
  importe ce sous-dossier.

Si tu as dessiné ton pet en code, `build_pet.py` peut écrire un dossier prêt à importer, avec son `pet.json` :

```sh
python3 scripts/build_pet.py herisson --out ~/Desktop/pets
```

## Le partager dans la galerie {#share}

La [galerie](../gallery/) est ouverte à tous, et chaque pet garde le nom de son auteur. Elle accueille :

- un personnage original : pas de marque, de logo ni de personnage protégé, et pas de copie du pet d'un autre artiste ;
- ses 9 animations, lisibles à 60 px comme à 360 px ;
- une licence libre qui permet à chacun de l'utiliser, de le partager et de le modifier : CC BY 4.0, comme les autres
  pets, ou CC0, CC BY-SA…

Pour y ajouter le tien, ouvre une pull request sur le [dépôt](https://github.com/flrntvl/agent-pets) avec un dossier `pets/<id>/` qui contient :

- `pet.json` et `spritesheet.webp` ;
- un `meta.json` pour le site, avec ton pseudo GitHub, la licence, le type du pet et un résumé d'une ligne ;
- son `draw.py`, si tu l'as dessiné en code.

Avant de l'ouvrir, vérifie ton pet comme le dépôt le fait à chaque pull request :

```sh
python3 scripts/validate_pets.py herisson
```

Une fois ta pull request fusionnée, ton pet a sa propre page, son téléchargement et sa place dans la galerie. Le
[CONTRIBUTING.md](https://github.com/flrntvl/agent-pets/blob/main/CONTRIBUTING.md) du dépôt (en anglais) donne le
détail : les licences, les étapes, et ce qui se passe une fois la pull request ouverte.
