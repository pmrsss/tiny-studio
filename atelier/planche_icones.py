"""Planche des cinq icônes du tiroir, d'après les nouveaux meubles (22 décembre 2026) : les icônes
de la page et trois styles, chacun dans l'écran de l'iPhone, puis de près et en petit.

Usage, depuis maquette/ : python3 atelier/planche_icones.py ../planches/icones.html
"""
import re
import sys

import icones_meubles as I

page = open("studio.html", encoding="utf-8").read()
piece = re.search(r'<svg class="studio".*?</svg>', page, re.S).group(0)
vb = re.search(r'viewBox="([^"]*)"', piece).group(1)
LP, HP = vb.split()[2:]
sprite = re.search(r'<svg class="sprite".*?</svg>', page, re.S).group(0)
NOMS = dict(dressing="Dressing", bibliotheque="Bibliothèque", deco="Commode", coiffeuse="Coiffeuse", coffre="Coffre")
COMPTES = dict(dressing=3, bibliotheque=0, deco=2, coiffeuse=0, coffre=1)
piece = re.sub(r'data-compte="(\w+)"></text>', lambda m: f'data-compte="{m.group(1)}">{COMPTES.get(m.group(1), 0)}</text>', piece)
piece = re.sub(r' tabindex="0" role="button"', "", piece)

STYLES = (
    ("Choisies", "Les icônes d’origine, avec la commode et le coffre de la A.", lambda c: f'<svg viewBox="0 0 32 32" aria-hidden="true"><use href="#ic-{c}" /></svg>'),
    ("A. Le trait et le visage", "Les nouveaux meubles, dans le style du « + » et de la boutique.", lambda c: I.icone("trait", c)),
    ("B. De face, tout en douceur", "Sans trait ni visage, avec le noyer, l’osier et le chrome de la pièce.", lambda c: I.icone("doux", c)),
    ("C. En volume", "Le même angle que dans la pièce, réduit à l’essentiel.", lambda c: I.icone("volume", c)),
)


def carte(titre, texte, dessine):
    ic = {c: dessine(c) for c in I.CLES}
    cases = "".join(f'<div class="case"><span class="tuile">{ic[c]}<b class="nombre{"" if COMPTES[c] else " zero"}">{COMPTES[c]}</b></span><span class="nom">{NOMS[c]}</span></div>' for c in I.CLES)
    grandes = "".join(f'<span class="grande">{ic[c]}</span>' for c in I.CLES)
    petites = "".join(f'<span class="petite">{ic[c]}</span>' for c in I.CLES)
    return (f'<section class="variante"><h2>{titre}</h2><p>{texte}</p><div class="ecran">'
            f'<div class="haut"><span class="marque-e">Tiny Studio</span><span class="onglet-e"><svg viewBox="0 0 32 32"><use href="#ic-boutique" /></svg></span></div>'
            f'<svg class="piece-e" viewBox="0 0 {LP} {HP}" aria-hidden="true"><use href="#piece" width="{LP}" height="{HP}" /></svg>'
            f'<span class="plus-e"><svg viewBox="0 0 32 32"><use href="#ic-plus" /></svg></span><div class="tiroir">{cases}</div></div>'
            f'<h3>De près</h3><div class="rang">{grandes}</div><h3>En petit, dans le menu « Déplacer »</h3><div class="rang">{petites}</div></section>')


cartes = "".join(carte(*s) for s in STYLES)
open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · les icônes du tiroir</title>
  <link rel="stylesheet" href="../maquette/style.css?v=6">
  <style>
    /* Généré par atelier/planche_icones.py. Le tiroir reprend les mesures de style.css sur téléphone */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 1720px; margin: 0 auto; padding: 40px 0 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 20px 12px; }}
    h2 {{ font: 700 19px/1.25 Fredoka, sans-serif; margin: 0 0 8px; }}
    h3 {{ font: 700 14.5px/1.3 Nunito, sans-serif; color: #85674F; margin: 28px 0 12px; }}
    main p {{ margin: 0; color: #85674F; font: 600 15px/1.45 Nunito, sans-serif; }}
    .intro {{ max-width: 680px; margin: 0 20px; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 40px 28px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; }}
    .variante > h2, .variante > p, .variante > h3 {{ padding: 0 20px; }}
    .variante > p {{ min-height: 44px; }}
    .ecran {{ position: relative; box-sizing: border-box; height: 700px; margin-top: 12px; border-radius: 40px; overflow: hidden; background: #F3EADF; box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); }}
    .haut {{ display: flex; align-items: center; justify-content: space-between; padding: 20px 20px 0; }}
    .marque-e {{ font: 700 28px/1 Fredoka, sans-serif; color: #4A3328; }}
    .onglet-e {{ width: 46px; height: 46px; box-sizing: border-box; border-radius: 15px; border: 2.5px solid #4A3328; background: #FFFBF5; box-shadow: 0 4px 0 #4A3328; display: grid; place-items: center; }}
    .onglet-e svg {{ width: 28px; height: 28px; }}
    .piece-e {{ display: block; width: 93%; margin: 48px auto 0; }}
    .plus-e {{ position: absolute; right: 16px; bottom: 100px; width: 58px; height: 58px; box-sizing: border-box; border-radius: 50%; background: var(--rose); border: 3px solid var(--brun); box-shadow: 0 4px 0 var(--brun); display: grid; place-items: center; }}
    .plus-e svg {{ width: 34px; height: 34px; }}
    .tiroir {{ position: absolute; left: 0; right: 0; bottom: 0; display: flex; box-sizing: border-box; padding: 5px 6px 10px; background: #F6E4C9; border-top: 3px solid var(--brun); border-radius: 26px 26px 0 0; }}
    .case {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 6px 1px 3px; }}
    .case .nom {{ font: 800 11px/1.35 Nunito, sans-serif; margin-top: 2px; color: var(--brun); }}
    .case .tuile {{ position: relative; box-sizing: border-box; width: 50px; height: 50px; border-radius: 17px; background: #FFFBF5; border: 1.5px solid rgba(74, 51, 40, 0.28); box-shadow: inset 0 -4px 0 #EBD3B0, 0 2px 0 rgba(74, 51, 40, 0.1); display: grid; place-items: center; }}
    .case .tuile svg {{ width: 36px; height: 36px; }}
    .case .nombre {{ position: absolute; top: -7px; right: -7px; min-width: 20px; box-sizing: border-box; padding: 0 5px; font: 800 11px/1.5 Nunito, sans-serif; color: #FFFFFF; background: var(--rose); border: 2px solid #FFFFFF; border-radius: 99px; box-shadow: 0 2px 0 rgba(74, 51, 40, 0.25); }}
    .case .nombre.zero {{ background: #EAD8C6; color: var(--brun-doux); }}
    .rang {{ display: flex; justify-content: space-between; padding: 0 20px; }}
    .grande {{ width: 64px; height: 64px; border-radius: 20px; background: #FFFBF5; display: grid; place-items: center; }}
    .grande svg {{ width: 52px; height: 52px; }}
    .petite {{ width: 64px; display: grid; place-items: center; }}
    .petite svg {{ width: 24px; height: 24px; }}
    #piece, .piece-e, .tuile svg, .grande svg, .petite svg {{ overflow: visible; }}
    .reserve {{ position: absolute; width: 0; height: 0; overflow: hidden; }}
  </style>
</head>
<body>
{sprite}
<div class="reserve" aria-hidden="true">{piece.replace('<svg class="studio"', '<svg id="piece" class="studio"', 1)}<svg><defs>{I.defs_doux()}</defs></svg></div>
<main>
  <h1>Les icônes du tiroir</h1>
  <p class="intro">Les cinq nouveaux meubles en icônes, dans trois styles, et celles qui sont choisies.</p>
  <div class="rangee">{cartes}</div>
</main>
</body>
</html>
""")
print("ok")
