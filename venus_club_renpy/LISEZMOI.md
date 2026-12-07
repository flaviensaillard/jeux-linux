# Venus's Club — édition Ren'Py autonome

Cette édition ne lance que la partie Venus's Club : gestion du club, équipe adulte, cabines, Salon privé (Lounge), 26 politiques, travaux, planning, garde-robe, Nicole et rendez-vous, services criminels/Power Broker, et galerie vidéo des GirlPacks.

Elle réutilise le code de systèmes déjà présent dans le portage Ren'Py unifié, mais possède son propre dossier `game`, son écran d'accueil, sa navigation, sa sauvegarde et son lanceur. L'Académie n'est pas accessible dans cette édition. Les fiches provenant de l'ancien jeu unifié sont converties en candidates de rue au démarrage; les personnes de moins de 18 ans sont exclues des listes jouables.

## Lancement sous Linux

Depuis le dossier du dépôt :

```bash
./lancer-venus-club-renpy.sh
```

Le script relie les images et fiches du dépôt dans le projet autonome et réutilise Ren'Py 8 présent dans `CorruptedSchool`, s'il existe. Sinon, il accepte le SDK Ren'Py installé dans `RENPY_HOME` ou la commande système `renpy`.

Les sauvegardes de cette version sont séparées dans `~/.renpy/VenusClubOnly-2026/`. Le lancement ne modifie ni l'installation Unity originale, ni ses sauvegardes.

## Vidéos GirlPacks

L'écran **Vidéos** utilise le lecteur vidéo Ren'Py. Il repère les dossiers GirlPacks depuis les chemins Linux usuels et depuis les chemins `videoFolderClub` de `girlpacks/*/fiche.json`, y compris `/home/anonym/Téléchargements/VenusClub-Linux/Girlpacks`. Les fichiers MP4/WebM sont lus directement par le runtime Ren'Py; aucun fichier source n'est converti ou modifié. La lecture réelle dépend toujours des codecs compris par le runtime installé.

Le projet comprend une pagination de 40 vidéos pour ne pas afficher plusieurs milliers de boutons simultanément. **Actualiser** vide le cache de la liste vidéo.

## Portée

C'est une réimplémentation Ren'Py des mécaniques et contenus portés dans ce dépôt, pas une copie bit à bit du jeu Unity original. Elle ne peut reprendre que les systèmes, illustrations et fiches effectivement présents ou accessibles localement. Les règles, prix et valeurs conservées sont celles du code de portage existant.
