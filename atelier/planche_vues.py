"""Planche des vues à la fenêtre : les toits en style doux, le jour, le soir et la nuit, dans la pièce
validée par Pauline (disposition E). Elle n'écrit que la planche (21 décembre 2026).

Usage, depuis maquette/ : python3 atelier/planche_vues.py ../planches/vues.html
"""
import re
import sys

import genere_piece

pdd = genere_piece.piece_par_defaut
COMPTES = dict(dressing=4, bibliotheque=2, deco=3, coiffeuse=1, coffre=2, ranger=5)


def remplis(svg):
    """Des nombres dans les épingles, comme dans l'application."""
    return re.sub(r'data-compte="(\w+)"></text>', lambda m: f'data-compte="{m.group(1)}">{COMPTES.get(m.group(1), 0)}</text>', svg)


def piece(disposition):
    pdd.DISPOSITION = disposition
    return remplis(genere_piece.dessine_svg())


import style_doux


def de_pres(svg):
    """Le même dessin, cadré sur la fenêtre."""
    F = pdd.FENETRE
    x, y = pdd.p((F["xa"] + F["xb"]) / 2, 0, (F["za"] + F["zb"]) / 2)
    return re.sub(r'viewBox="[^"]+"', f'viewBox="{x - 44:.0f} {y - 74:.0f} 88 148"', svg, count=1)


MOMENTS = (("Jour", "jour"), ("Soir", "soir"), ("Nuit", "nuit"))
blocs = []
pres = "".join(f'<figure><div class="ecran pres" data-moment="{m}">{de_pres(piece("E"))}</div><figcaption>{t}</figcaption></figure>' for t, m in MOMENTS)
blocs.append(f'<div class="variante"><h3>De près</h3><p>Les fenêtres des voisins s’allument avec le soir.</p><div class="trois">{pres}</div></div>')
for t, m in MOMENTS:
    blocs.append(f'<div class="variante"><h3>{t}</h3><div class="ecran" data-moment="{m}"><div class="cadre">{piece("E")}</div></div></div>')
pdd.DISPOSITION = "B"
cartes = "".join(blocs)

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · les vues à la fenêtre</title>
  <link rel="stylesheet" href="../maquette/style.css?v=4">
  <style>
    /* Généré par atelier/planche_vues.py */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 1720px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h3 {{ font: 700 19px/1.25 Fredoka, sans-serif; margin: 0 0 8px; }}
    p {{ margin: 0; color: #85674F; }}
    .intro {{ max-width: 680px; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; display: flex; flex-direction: column; gap: 12px; }}
    .variante > p {{ min-height: 66px; }}
    .ecran {{ width: 393px; max-width: 100%; height: 560px; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); display: flex; align-items: center; justify-content: center; }}
    .cadre {{ width: 94%; }}
    .variante > p {{ min-height: 0; }}
    .trois {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}
    figure {{ margin: 0; }}
    figcaption {{ text-align: center; color: #85674F; padding-top: 8px; }}
    .ecran.pres {{ width: 100%; height: auto; aspect-ratio: 88 / 148; border-radius: 20px; overflow: hidden; }}
    .pres .studio {{ overflow: hidden; filter: none; height: 100%; }}
    .pres .badge {{ display: none; }}
  </style>
</head>
<body>
<main>
  <h1>Les vues à la fenêtre</h1>
  <p class="intro">Des toits de zinc, un dôme au loin et des façades crème, le jour, le soir et la nuit.</p>
  <div class="rangee">{cartes}</div>
</main>
</body>
</html>
""")
print("ok")
