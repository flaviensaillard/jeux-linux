# Prototype Ren’Py inspiré de Venus’s Club: Happy Hour

Ce dossier est une reconstruction jouable en cours, basée sur les ressources visuelles Unity extraites et le catalogue de gestion de `venus_club_renpy/`. Ce n’est ni une conversion complète, ni une copie fidèle à 100 % du jeu original.

## Aperçus JPEG

Les images de `previews/` sont des maquettes statiques — **pas des captures d’écran du jeu Unity et pas des captures de la version Ren’Py**. Les nouveaux écrans Ren’Py réutilisent les arrière-plans et portraits exportés dans `game/images/`. Les maquettes ajoutées avec les écrans jouables sont `05-hub-gameplay.jpeg` à `14-galerie.jpeg`; les montants et valeurs visibles sont des exemples illustratifs.

## Boucle de jeu implémentée

- Hub du club avec ressources, état du jour, cabines et navigation.
- Planning des employées : affectation/retrait des cabines, choix parmi les spécialités débloquées et limite de capacité.
- Service journalier simulé : clients, satisfaction, recettes, masse salariale, réputation, énergie et rapport de fin de journée.
- Fiches de l’équipe, recrutement de candidates adultes, libération d’employées et galerie de portraits.
- Catalogue des 26 politiques du club avec leurs coûts et seuils d’ouverture; l’adoption débloque les spécialités correspondantes.
- Catalogue d’améliorations de gestion, Lounge avec leçons, bureau et statistiques du club.

Lancer le projet avec Ren’Py SDK 8.x en ouvrant ce dossier. La logique de gestion se trouve dans `game/club_economy.py`; les écrans sont dans `game/screens.rpy`.

Tests locaux de la simulation :

```sh
cd portage-linux-vchh/renpy-unity-prototype
PYTHONPATH=game python3 -m unittest discover -s tests -v
```

## Limites et approximation

La liste des politiques et les tarifs d’améliorations documentés dans le dépôt sont repris autant que possible. La règle de salaire est structurée selon la formule Unity inspectée (`coût de base + floor(popularité × multiplicateur)`), mais les constantes numériques n’étaient pas confirmées. Les revenus par client, la satisfaction et la fatigue de la boucle de service sont des estimations de prototype, pas une reproduction du calcul Unity. Certains systèmes complets (vidéos, dialogues/scènes, santé, costumes détaillés, fonctions criminelles, sauvegardes Unity et animations) ne sont pas encore portés.

Validation réalisée : 8 tests Python de simulation réussis et lint Ren’Py 8.5.2 réussi. L’expérience interactive complète dans un SDK Ren’Py n’a pas encore été parcourue manuellement.
