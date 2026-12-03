# PianoGlow Hub

Site communautaire **non officiel** pour [PianoGlow](https://pianoglow.com). Il propose une base de morceaux et d'exercices MusicXML, des astuces de réglage et des outils, c'est-à-dire tout ce que le jeu ne propose pas déjà.

En ligne : https://decarvalhoe.github.io/pianoglow-hub/ (GitHub Pages, branche `main`, publié à chaque push).

Ce site n'est ni affilié à PianoGlow ni approuvé par ses créateurs.

## Contenu

| Chemin | Rôle |
|---|---|
| `index.html`, `morceaux.html`, `astuces.html`, `outils.html` | Pages du site (HTML statique, sans framework) |
| `en/` | Version anglaise des pages (`index`, `songs`, `tips`, `tools`) |
| `assets/` | Feuille de style et script de la base de morceaux |
| `content/morceaux/<pack>/*.musicxml`, `*.mid` | Les morceaux téléchargeables |
| `content/morceaux/meta.json` | Difficulté et auteur original de chaque morceau |
| `content/meta-manuel.json` | Les mêmes informations pour les fichiers sans fiche Workshop (contributions MIDI) |
| `data/morceaux.json` | Index généré, lu par la page Morceaux |
| `scripts/` | Import des morceaux et construction de l'index |
| `outils/generateurs/` | Générateurs Python des exercices, des grilles et des fiches Workshop |

## Voir le site en local

La page Morceaux charge `data/morceaux.json` : il faut donc un serveur web, pas un simple double-clic sur le fichier.

```sh
python -m http.server 8000
# puis ouvrir http://localhost:8000
```

## Ajouter ou régénérer des morceaux

```sh
# 1. Générer les fichiers dans un dossier de travail (structure "1 - Echauffement", "4 - Jazz"…)
cd outils/generateurs
python gen_exercices.py ../../build
python gen_jazz.py ../../build
python gen_bossa.py ../../build
cd ../..

# 2. Les importer dans content/morceaux/ (noms de fichiers sans espaces ni accents)
python scripts/importer.py build

# 3. Reconstruire l'index du site
python scripts/construire_index.py
```

Les difficultés et les auteurs sont lus dans les fiches `Workshop/**/fiches/*.txt` produites par les scripts `gen_workshop*.py` (ces scripts demandent Pillow pour les miniatures). Un morceau ajouté à la main dans `content/morceaux/` apparaît aussi, après l'étape 3.

## Règles de contenu

- Chaque fichier vérifie l'étendue du clavier et la durée de chaque mesure. Le pack de départ tient entièrement sur 37 touches (MIDI 48 à 84).
- Pour les morceaux protégés par le droit d'auteur, on publie seulement la grille d'accords, sans mélodie ni paroles, sous le titre « Grille type … » ou « accompagnement … ».
- Une grille doit venir d'une source vérifiable, avec les mesures (Real Book, songbook, grille publiée), ou d'un accompagnement MIDI en accords seuls relevé mesure par mesure. Pas de grille recopiée de mémoire.
- Pas de logo, d'image ni de texte repris du jeu ou du site officiel.

## Licences

- Code (HTML, CSS, JavaScript, Python) : [MIT](LICENSE).
- Contenu (morceaux, exercices, textes) : [CC BY 4.0](LICENSE-CONTENU.md). Les compositions d'origine des « Grille type … » restent à leurs auteurs.

## À décider

- Nom de domaine.
