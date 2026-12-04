# Fiches de Filles Éditables (`girlpacks/`)

Chaque sous-dossier correspond à un personnage du jeu et contient un fichier **`fiche.json`** éditable avec n'importe quel éditeur de texte (ou depuis le Studio en jeu).

## Champs modifiables pris en compte directement par le jeu
Dans `girl.physical` :
- `age` (nombre, ex. `20`)
- `height` (taille en cm, ex. `162`)
- `eyeColor` : `"BLUE"`, `"GREEN"`, `"BROWN"`, `"HAZEL"`, `"GREY"`, `"BLACK"`
- `hairColor` : `"BLOND"`, `"BRUNETTE"`, `"BLACK"`, `"RED"`, `"AUBURN"`, `"WHITE"`
- `bustType` : `"TINY"`, `"SMALL"`, `"MEDIUM"`, `"BIG"`, `"VERY_BIG"`
- `bodyType` : `"PETITE"`, `"ATHLETIC"`, `"AVERAGE"`, `"VOLUPTUOUS"`, `"THICK"`
- `skinComplexion` : `"PALE"`, `"LIGHT"`, `"OLIVE"`, `"MEDIUM"`, `"DARK"`
- `traits` : liste de tags (ex. `["blonde_hair", "blue_eyes", "exhibitionist"]`)

Dans `girl` :
- `firstName`, `lastName`, `bio`
- `memory.personalityPrompt` et `memory.speakingStyle` (utilisés par Alpaca)
- `portraits/` : placez des images `.webp`, `.png` ou `.jpg` nommées `clothed.webp`, `bikini.webp`, `portrait.webp`, `portrait50.webp`, etc. dans `girlpacks/<id>/portraits/` pour les utiliser automatiquement en jeu !

*(Note : ne placez pas de fichiers vidéo dans ce dossier si vous poussez sur Git ; conservez les vidéos dans vos dossiers locaux Linux Mint.)*
