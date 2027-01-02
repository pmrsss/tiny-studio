"""Les images de la vitrine (L4-15) : elles partent des captures de planches/vitrine/img/ et des photos d'exemple,
et arrivent en WebP dans maquette/vitrine/. L'icône de la feuille de partage d'iOS y est remplacée par la vraie.
Usage, depuis maquette/ : python3 atelier/images_vitrine.py <dossier des photos>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

SOURCE, SORTIE = Path("../planches/vitrine/img"), Path("vitrine")
ICONE = Image.open("../planches/icone-application/brique/AppIcon.png").convert("RGB")

for nom in ["grande-jour", "grande-soir", "grande-nuit", "robe", "studio-fond", "studio", "studio-robe", "boutique", "menu", "dressing", "liste", "maison"]:
    (SORTIE / f"{nom}.webp").write_bytes((SOURCE / f"{nom}.webp").read_bytes())
# Dans la barre, l'icône de l'application, aux mêmes proportions, ses coins arrondis en plus
coins = Image.new("L", ICONE.size, 0)
ImageDraw.Draw(coins).rounded_rectangle((0, 0, 1023, 1023), 230, fill=255)
barre = ICONE.convert("RGBA")
barre.putalpha(coins)
barre.resize((216, 216), Image.LANCZOS).save(SORTIE / "icone.webp", quality=92)

# La feuille de partage : l'ancienne icône, repérée à sa couleur miel, laisse sa place à la nouvelle
feuille = Image.open(SOURCE / "partager.webp").convert("RGBA")
points = [(x, y) for y in range(270, 440) for x in range(560, 740)
          if all(abs(a - b) < 9 for a, b in zip(feuille.getpixel((x, y))[:3], (246, 226, 198)))]
x0, y0 = min(p[0] for p in points), min(p[1] for p in points)
x1, y1 = max(p[0] for p in points) + 1, max(p[1] for p in points) + 1
cote, y0 = max(x1 - x0, y1 - y0), (y0 + y1 - max(x1 - x0, y1 - y0)) // 2 - 1  # à la hauteur de ses voisines
masque = Image.new("L", (cote * 4, cote * 4), 0)
ImageDraw.Draw(masque).rounded_rectangle((0, 0, cote * 4 - 1, cote * 4 - 1), cote * 4 * .235, fill=255)
feuille.paste(ICONE.resize((cote, cote), Image.LANCZOS), (x0, y0), masque.resize((cote, cote), Image.LANCZOS))
feuille.save(SORTIE / "partager.webp", quality=88)

for nom in ["robe", "trench", "jean", "pull", "tshirt", "lampe", "tulipes", "tabouret", "romans", "cadre"]:
    photo = Image.open(Path(sys.argv[1]) / f"{nom}.jpg").convert("RGB")
    photo.thumbnail((600, 600), Image.LANCZOS)
    photo.save(SORTIE / "exemples" / f"{nom}.webp", quality=82)
