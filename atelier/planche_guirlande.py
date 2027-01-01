"""Planche de la guirlande : les boules en papier de riz en style doux, dans la pièce validée par Pauline
(disposition E), le jour, le soir et la nuit, sur un écran d'iPhone. Elle n'écrit que la planche : studio.html et
l'iPhone ne changent pas tant que Pauline n'a pas choisi (21 décembre 2026).

Usage, depuis maquette/ : python3 atelier/planche_guirlande.py ../planches/guirlande.html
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
    """Le même dessin, cadré sur l'angle de la pièce et le haut des murs."""
    x, y = pdd.p(0, 0, 6.2)
    return re.sub(r'viewBox="[^"]+"', f'viewBox="{x - 95:.0f} {y - 40:.0f} 190 130"', svg, count=1)


MOMENTS = (("Le jour", "Éteinte : du papier mat, rien autour.", "jour"),
           ("Le soir", "Allumée, avec un halo léger autour des boules.", "soir"),
           ("La nuit", "Un halo un peu plus large, sans éclairer les murs.", "nuit"))
ecrans = ([(titre + ", de près", texte, de_pres(piece("E")), moment + '" data-pres="') for titre, texte, moment in MOMENTS]
          + [(titre, texte, piece("E"), moment) for titre, texte, moment in MOMENTS])
pdd.DISPOSITION = "B"

cartes = "".join(f'<div class="variante"><h3>{t}</h3><p>{x}</p><div class="ecran" data-moment="{m}"><div class="cadre">{s}</div></div></div>'
                 for t, x, s, m in ecrans)

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · la guirlande</title>
  <link rel="stylesheet" href="../maquette/style.css?v=4">
  <style>
    /* Généré par atelier/planche_guirlande.py */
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
    .ecran[data-pres] {{ height: 270px; overflow: hidden; }}
    .ecran[data-pres] .cadre {{ width: 100%; }}
    .ecran[data-pres] .studio {{ overflow: hidden; filter: none; }}
    .variante > p {{ min-height: 0; }}
  </style>
</head>
<body>
<main>
  <h1>La guirlande</h1>
  <p class="intro">De petites boules en papier de riz clair, cerclées de bambou, accrochées à un fil de lin en haut des deux murs.</p>
  <div class="rangee">{cartes}</div>
</main>
</body>
</html>
""")
print("ok")
