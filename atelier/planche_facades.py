"""Planche des façades de l'écran de démarrage, en style doux, chacune dans l'écran entier de l'iPhone, à côté
de l'immeuble d'aujourd'hui (21 décembre 2026). Elle n'écrit que la planche.

Usage, depuis maquette/ : python3 atelier/planche_facades.py ../planches/facades.html
"""
import re
import sys

import facades_douces

page = open("studio.html", encoding="utf-8").read()
# L'immeuble du 22 octobre, redessiné par son générateur : la page porte désormais la façade choisie
import immeuble
actuel = immeuble.svg
etapes = re.search(r'<ol class="porte-etapes">.*?</ol>', page, re.S).group(0)
accroche = re.search(r'<p class="porte-accroche">.*?</p>', page, re.S).group(0)

VARIANTES = (
    ("Avant", "L’immeuble du 22 octobre, dessiné pour l’ancienne pièce.", actuel),
    ("A. L’immeuble, adouci", "Le même, à la taille de la nouvelle pièce, avec moins de détails.", facades_douces.dessine("immeuble", "145 -62 490 692")),
    ("B. La maison au toit de zinc", "Elle reprend les toits qu’on voit par la fenêtre du studio.", facades_douces.dessine("maison", "145 -30 490 660")),
    ("C. Le studio seul", "Un seul étage : la grande fenêtre, le voilage et la guirlande se voient de dehors.", facades_douces.dessine("studio", "145 62 490 568")),
    ("Choisie", "Le toit de zinc de la B sur le rez-de-chaussée de la A.", facades_douces.dessine("choisie", facades_douces.VIEWBOX)),
)
cartes = "".join(
    f'<section class="variante"><h2>{t}</h2><p>{d}</p><div class="ecran"><div class="porte-titre"><p class="porte-marque">Tiny Studio</p>{accroche}</div>'
    f'<div class="porte-piece">{svg}</div>{etapes}<span class="porte-entrer">Entrer</span></div></section>' for t, d, svg in VARIANTES)

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · les façades de l’écran de démarrage</title>
  <link rel="stylesheet" href="../maquette/style.css?v=5">
  <style>
    /* Généré par atelier/planche_facades.py */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 1720px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h2 {{ font: 700 19px/1.25 Fredoka, sans-serif; margin: 0 0 8px; }}
    main p {{ margin: 0; }}
    .intro, .variante > p {{ color: #85674F; font: 600 15px/1.45 Nunito, sans-serif; }}
    .intro {{ max-width: 680px; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 40px 28px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; }}
    .variante > p {{ min-height: 44px; }}
    .ecran {{ box-sizing: border-box; width: 393px; max-width: 100%; height: 852px; margin-top: 12px; border-radius: 40px; overflow: hidden;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px; padding: 24px 22px; text-align: center;
      background: radial-gradient(120% 70% at 50% 42%, #FCF8F1 0, #F5EDE2 58%, #F3EADF 100%); box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); }}
    .porte-entrer {{ box-sizing: border-box; display: block; }}
  </style>
</head>
<body>
<main>
  <h1>Les façades de l’écran de démarrage</h1>
  <p class="intro">Trois façades dans le style de la nouvelle pièce, à côté de l’ancienne, et celle qui est choisie.</p>
  <div class="rangee">{cartes}</div>
</main>
</body>
</html>
""")
print("ok")
