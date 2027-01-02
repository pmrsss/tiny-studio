# Atelier

Les outils qui fabriquent la maquette de Tiny Studio. Ce dossier ne se publie pas.

- `genere_piece.py` pose le socle, le sol et l'épaisseur des murs, puis insère la pièce dans `studio.html`, entre les marqueurs `<!-- PIECE -->` et `<!-- /PIECE -->`.
- `piece_par_defaut.py` dessine la pièce elle-même, dans sa version par défaut : les murs, les cinq meubles de la wishlist, le fauteuil, la table d'appoint et la déco. Seuls les choix retenus y sont ; les variantes essayées restent dans l'historique Git.

- `immeuble.py` dessine l'immeuble de la porte d'entrée, sur téléphone : le studio fermé, vu de dehors, au même repère que la pièce. Il l'insère dans `studio.html`, entre les marqueurs `<!-- IMMEUBLE -->` et `<!-- /IMMEUBLE -->` (issue n° 7).

- `exporte_piece.swift` fait rendre la pièce par WebKit pour l'application iPhone (décembre 2026) : un calque par meuble et par décor intercalé, aux trois moments de la journée, plus les icônes du sprite. Il écrit les imagesets dans `../ios/TinyStudio/Assets.xcassets/` et la place des calques dans `../ios/TinyStudio/piece.json`. À relancer après chaque retouche de la pièce : `swift atelier/exporte_piece.swift ../ios/TinyStudio/Assets.xcassets/Piece ../ios/TinyStudio/piece.json`

Pour retoucher la pièce ou l'immeuble, on modifie ces scripts puis on relance, depuis `maquette/` :

```
python3 atelier/genere_piece.py studio.html
python3 atelier/immeuble.py studio.html
```
