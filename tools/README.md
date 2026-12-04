# Outil Externe de Fusion GirlPacks (`merge-girlpacks.mjs`)

Cet outil CLI autonome (zéro dépendance externe, fonctionne avec Node.js) permet de **fusionner en un seul dossier unifié** les dossiers téléchargés séparément pour **Corrupted Academy** (`CorruptedSchool`) et **Venus's Club** (`Club-liberté`).

## Ce qu'il fait automatiquement
1. **Détecte les actrices communes** entre les deux jeux (`Elsa Jean` ↔ `elsa_jean` / `hex_elsa_jean`, etc.).
2. **Fusionne les métadonnées** (`girl_config.json` / `mother_config.json` + `Description.json` + `Bio.txt` + `manifest.json`) dans un `fiche.json` unifié (`corrupted-club-unified-v2`), avec calcul cohérent de la passerelle de stats.
3. **Range proprement les médias** dans `<out>/<actrice_id>/` :
   - `portraits/` : portraits clés (`clothed`, `bikini`, `underwear`, `topless`, `bare`, `portrait`, `portrait25..100`) détectés directement par le jeu, plus `portraits/academy/` et `portraits/club/` pour les photoshoots et images annexes.
   - `videos/academy/` et `videos/club/` + `videos_fichiers.txt` (en **liens symboliques** par défaut pour ne rien dupliquer sur ton disque Linux Mint, ou en copie complète avec `--videos=copy`, ou uniquement la liste avec `--videos=list-only`).

## Exemples d'utilisation sur Linux Mint

### 1. Prévisualiser la fusion sans rien écrire (`--dry-run`)
```bash
node tools/merge-girlpacks.mjs \
  --academy "/home/anonym/Téléchargements/CorruptedSchool/game" \
  --club "/home/anonym/Téléchargements/Club-liberté/Girlpacks" \
  --dry-run
```

### 2. Fusionner directement vers le dossier `girlpacks/` du jeu (liens symboliques vidéo)
```bash
node tools/merge-girlpacks.mjs \
  --academy "/home/anonym/Téléchargements/CorruptedSchool/game" \
  --club "/home/anonym/Téléchargements/Club-liberté/Girlpacks" \
  --out "./girlpacks" \
  --videos=symlink
```

### 3. Fusionner deux nouveaux dossiers téléchargés sur le web (même pour 1 seule actrice)
```bash
npm run merge-packs -- \
  --academy "/home/anonym/Téléchargements/NouveauxPacks_Academy" \
  --club "/home/anonym/Téléchargements/NouveauxPacks_Club" \
  --out "./girlpacks" \
  --videos=copy
```

Ensuite, dans le jeu (**GirlPacks & Stats**), clique simplement sur **« Recharger les fiches depuis les dossiers »** pour importer et appliquer immédiatement les nouvelles fiches fusionnées !
