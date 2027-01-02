"""Planche de la refonte de la pièce : la pièce telle que la dessine piece_par_defaut.py, au jour, au soir
et à la nuit, sur un écran d'iPhone de 393 points, à côté de la pièce encore publiée dans studio.html.
Elle n'écrit que la planche : studio.html ne change pas tant que Pauline n'a pas validé (20 décembre 2026).

Usage, depuis maquette/ : python3 atelier/planche_piece.py ../planches/piece-8x8.html
"""
import re
import sys

import genere_piece

COMPTES = dict(dressing=4, bibliotheque=2, deco=3, coiffeuse=1, coffre=2, ranger=5)


def remplis(svg):
    """Des nombres dans les épingles, comme dans l'application."""
    return re.sub(r'data-compte="(\w+)"></text>', lambda m: f'data-compte="{m.group(1)}">{COMPTES.get(m.group(1), 0)}</text>', svg)


page = open("studio.html", encoding="utf-8").read()
publiee = page[page.index("<!-- PIECE -->") + len("<!-- PIECE -->"):page.index("<!-- /PIECE -->")].strip()

ecrans = [("Aujourd’hui · 12 × 12", "jour", remplis(publiee))]
for titre, disposition, moment in (("A · la coiffeuse à droite", "A", "jour"), ("B · la coiffeuse à gauche", "B", "jour"),
                                   ("B · la nuit", "B", "nuit")):
    genere_piece.piece_par_defaut.DISPOSITION = disposition
    ecrans.append((titre, moment, remplis(genere_piece.dessine_svg())))

cartes = "".join(f'<div class="variante"><h3>{t}</h3><div class="ecran" data-moment="{m}"><div class="cadre">{s}</div></div></div>'
                 for t, m, s in ecrans)

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Refonte de la pièce · 8 × 8</title>
  <link rel="stylesheet" href="../maquette/style.css">
  <style>
    /* Généré par atelier/planche_piece.py : la pièce en cours de refonte, avant tout envoi sur le web */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 1720px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h3 {{ font: 700 19px/1.2 Fredoka, sans-serif; margin: 0 0 12px; }}
    .intro {{ max-width: 680px; margin: 0; color: #85674F; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; }}
    .ecran {{ width: 393px; max-width: 100%; height: 600px; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); display: flex; align-items: center; justify-content: center; }}
    .cadre {{ width: 93%; }}
  </style>
</head>
<body>
<main>
  <h1>La pièce en 8 × 8</h1>
  <p class="intro">Les cinq meubles de la wishlist et le carton « À ranger », dans la pièce plus petite : la fenêtre centrée, la bibliothèque en colonne, une étagère à la place de la commode, et deux façons de placer la coiffeuse et le coffre. La déco attend : le fauteuil, la table, le cactus, le tapis, la guirlande et le voilage reviendront ensemble, une fois les meubles repensés.</p>
  <div class="rangee">{cartes}</div>
</main>
</body>
</html>
""")
print("ok")
