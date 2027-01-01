"""Les cinq icônes des meubles, d'après les meubles redessinés le 21 décembre 2026 : trois styles à
départager par Pauline (22 décembre 2026).

  trait   le style des autres icônes de l'application : trait brun rond, aplats pastel, petit visage
  doux    le meuble vu de face, sans trait ni visage, avec les matières de la pièce
  volume  le meuble vu comme dans la pièce, en volume, réduit à ce qui se lit à 36 points

icone(style, cle) rend un <svg> complet. La planche : atelier/planche_icones.py.

Choix de Pauline, 22 décembre 2026 : les icônes d'avant restent, sauf la commode et le coffre, qui prennent
le style « trait ». Pour les poser dans la page, depuis maquette/ : python3 atelier/icones_meubles.py studio.html
L'iPhone reprend ensuite les icônes de la page, avec atelier/exporte_piece.swift.
"""
import re
import sys

import style_doux as S
import piece_par_defaut as P

CHOISIES = ("deco", "coffre")  # celles qui remplacent l'icône d'avant dans la page
CLES = ("dressing", "bibliotheque", "deco", "coiffeuse", "coffre")


# ---------- A. Le trait et le visage ----------

def visage(x, y, e=2.4):
    yeux = "".join(f'<circle cx="{x + s * e:.2f}" cy="{y:.2f}" r="1" class="ic-yeux" />'
                   f'<ellipse cx="{x + s * (e + 1.6):.2f}" cy="{y + 1.8:.2f}" rx="1.3" ry="0.8" class="ic-joue" />' for s in (-1, 1))
    return f'<g>{yeux}<path d="M{x - 1:.2f} {y + 1.1:.2f} Q{x:.2f} {y + 2.2:.2f} {x + 1:.2f} {y + 1.1:.2f}" class="ic-bouche" /></g>'


def bloc(x, y, l, h, r, c, classe="ic"):
    return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}" fill="{c}" class="{classe}" />'


def filet(d, c, w=1.3):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" />'


def vetement(x, l, bas, c, evase=0.0):
    """Un vêtement pendu à la tringle, épaules rondes, posé sur son axe."""
    d = l / 2
    return (f'<path d="M{x} 5.4 V8.2" class="ic-trait" />'
            f'<path d="M{x - 1.1} 8.2 Q{x} 9.4 {x + 1.1} 8.2 L{x + d - 0.5:.2f} 9.2 Q{x + d:.2f} 9.5 {x + d:.2f} 10.4 L{x + d + evase:.2f} {bas - 1} '
            f'Q{x + d + evase:.2f} {bas} {x + d + evase - 1:.2f} {bas} H{x - d - evase + 1:.2f} Q{x - d - evase:.2f} {bas} {x - d - evase:.2f} {bas - 1} '
            f'L{x - d:.2f} 10.4 Q{x - d:.2f} 9.5 {x - d + 0.5:.2f} 9.2 Z" fill="{c}" class="ic" />')


def trait_dressing():
    return ('<path d="M4.4 3.4 Q4.4 5.4 6.4 5.4 H25.6 Q27.6 5.4 27.6 3.4" class="ic-trait" />'
            + vetement(10.4, 7, 17.2, "#8A8492", 0.8) + vetement(21.4, 7.6, 16.4, "#A9BEDA")
            + bloc(4.6, 18.6, 22.8, 9.9, 3, "#FFF8EF") + filet("M7.6 21.6 H9.6 M22.4 21.6 H24.4", "#D9BF9C") + visage(16, 22.6))


def trait_bibliotheque():
    return (bloc(4, 7, 4.8, 16.6, 1.6, "#BFC79A") + bloc(8.8, 7, 4.8, 16.6, 1.6, "#C98A9A") + bloc(13.6, 7, 10.4, 16.6, 2, "#F5DFB6") + bloc(24, 7, 4.4, 16.6, 1.6, "#DE9F85")
            + filet("M6.4 10.6 V13.2 M26.2 10.6 V13.2 M11.2 10.6 V13.2", "#FFF8EF", 1.5)
            + filet("M17.3 10.4 H20.3", "#D3AE79", 1.3) + visage(18.8, 15.6, 1.9)
            + bloc(2.8, 23.6, 26.4, 4.4, 2, "#FFF8EF"))


def trait_deco():
    return ('<path d="M7.6 26 V28.6 M24.4 26 V28.6" class="ic-trait" />'
            # La lampe un peu vers l'intérieur : la pastille « % » de la case, en haut à gauche, ne la touche pas
            + bloc(8.8, 13.6, 4.4, 4, 1, "#DDE3E8") + '<circle cx="11" cy="9.9" r="4.5" fill="#FFF3DC" class="ic" />' + filet("M12 7.5 Q13.3 8.1 13.5 9.5", "#FFFFFF", 1.5)
            + bloc(17.8, 13.7, 8.9, 3.6, 1.4, "#C98A9A") + bloc(18.7, 10.1, 7.1, 3.6, 1.4, "#FFF8EF")
            + bloc(3, 17.3, 26, 9.2, 3, "#DDAA80")
            + filet("M9.3 18.6 V25.2 M22.7 18.6 V25.2", "#B07A52", 1.3) + visage(16, 21, 2.4))


def trait_coiffeuse():
    return (bloc(12.4, 2.8, 14.4, 21.4, 4.6, "#DCE9F2")
            + filet("M15.2 8 L17 6.2", "#FFFFFF", 1.5) + visage(19.6, 11, 2.2)
            + '<path d="M6.6 13.4 V10.6" class="ic-tige" />'
            + '<path d="M3 4.6 L4.9 6 L6.6 3.8 L8.3 6 L10.2 4.6 Q11 10.6 6.6 10.6 Q2.2 10.6 3 4.6 Z" fill="#C4708A" class="ic" />'
            + bloc(4, 13.2, 5.2, 4.6, 1.4, "#FFFFFF")
            + bloc(2.8, 17.2, 26.4, 5.4, 2.2, "#DDAA80") + filet("M8.4 19.9 H11.6 M20.4 19.9 H23.6", "#B07A52", 1.3)
            + '<path d="M16 27 V29 M23 27 V29" class="ic-trait" />' + bloc(13.8, 23.6, 11.4, 4.2, 2, "#DB7A6C"))


def trait_coffre():
    brins = "M6.6 18.6 q1.2 -1 2.4 0 M6.6 24.6 q1.2 -1 2.4 0 M23 18.6 q1.2 -1 2.4 0 M23 24.6 q1.2 -1 2.4 0"
    return (bloc(4.4, 13.6, 23.2, 14, 3.4, "#F0D3A2") + filet(brins, "#CFA468", 1.2)
            + bloc(3, 7.6, 26, 7, 3.2, "#F0D3A2") + filet("M14 11 q1 -0.9 2 0 q1 0.9 2 0", "#CFA468", 1.2)
            + "".join(bloc(x, 7.6, 3, 11.6, 0.8, "#C98F64") for x in (8.6, 20.4)) + visage(16, 20.4))


# ---------- B. Le doux, de face ----------
# Chaque matière est un dégradé vertical très court ; l'arête du haut prend la lumière, comme dans la pièce

MATIERES = dict(creme=("#F6EAD3", "#DBC59F"), noyer=("#BC845C", "#98633F"), chrome=("#C9D0D6", "#98A2AB"), verre=("#DCEAF1", "#B7D0DD"),
                osier=("#E9CB98", "#CDA56C"), cuir=("#B9855B", "#95653F"), rouge=("#D8776A", "#AF4B3D"), anthracite=("#6D6771", "#47444D"), jean=("#A6BBD6", "#7890B2"),
                beige=("#EED9B4", "#CDB085"), sauge=("#B2BB94", "#8F9A70"), bordeaux=("#B0607A", "#8A3F55"), terre=("#CB8569", "#A96249"),
                sable=("#E2C99E", "#C6A878"), opaline=("#FFFAF0", "#EAD5B6"), blanc=("#F7F1E7", "#CFC2AD"), vert=("#94A272", "#74824F"))


def defs_doux():
    return "".join(f'<linearGradient id="mat-{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" /><stop offset="1" stop-color="{b}" /></linearGradient>'
                   for n, (a, b) in MATIERES.items())


def mat(x, y, l, h, r, m, lueur=0.0):
    """Une forme pleine, et la lumière sur son arête du haut, qui suit ses coins."""
    s = f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}" fill="url(#mat-{m})" />'
    if lueur:
        s += filet(f"M{x + r} {y + 0.5} H{x + l - r}", "#FFFFFF", 0.7).replace(" />", f' opacity="{lueur}" />')
    return s


def sol(x, l, y=28.6):
    return f'<ellipse cx="{x}" cy="{y}" rx="{l / 2}" ry="1" fill="#6E4426" opacity="0.2" />'


def pendu(x, l, bas, m, evase=0.0):
    d = l / 2
    return (filet(f"M{x} 4.6 V7", "#9AA3AB", 0.9)
            + f'<path d="M{x - 1.1} 6.9 Q{x} 8 {x + 1.1} 6.9 L{x + d - 0.6:.2f} 7.9 Q{x + d:.2f} 8.2 {x + d:.2f} 9.2 L{x + d + evase:.2f} {bas - 0.8} '
              f'Q{x + d + evase:.2f} {bas} {x + d + evase - 0.8:.2f} {bas} H{x - d - evase + 0.8:.2f} Q{x - d - evase:.2f} {bas} {x - d - evase:.2f} {bas - 0.8} '
              f'L{x - d:.2f} 9.2 Q{x - d:.2f} 8.2 {x - d + 0.6:.2f} 7.9 Z" fill="url(#mat-{m})" />')


def doux_dressing():
    tiroirs = "".join(f'<rect x="{x}" y="{y}" width="9.6" height="3.6" rx="1" fill="#FFFAF0" stroke="#CDB690" stroke-width="0.6" />'
                      + filet(f"M{x + 3.2} {y + 1.3} H{x + 6.4}", "#B59C74", 0.8) for x in (6, 16.4) for y in (19.8, 24))
    return (sol(16, 24) + filet("M4 4.4 H28", "#99A2AA", 1.5) + filet("M4.4 4.1 H27.6", "#F4F6F8", 0.5)
            + pendu(7.6, 5, 17.2, "anthracite", 0.8) + pendu(13.4, 5.2, 13.6, "blanc") + pendu(18.9, 5.2, 14.2, "jean") + pendu(24.6, 5, 17, "beige", 0.4)
            + mat(4, 18.2, 24, 10.6, 2.4, "creme", 0.9) + tiroirs)


def doux_bibliotheque():
    def rangee(y, livres):
        x, s = livres[0], ""
        for l, m in livres[1:]:
            s += mat(x, y, l - 0.25, 9, 0.7, m) + filet(f"M{x + l / 2 - 0.12:.2f} {y + 1.9} V{y + 3.3}", "#FFF6E6", 0.8).replace(" />", ' opacity="0.7" />')
            x += l
        return s
    return (rangee(3.4, (5, (3.6, "sauge"), (4, "bordeaux"), (3.4, "sable"), (3.8, "terre"), (3.6, "sauge"), (3.6, "noyer")))
            + mat(3.4, 12.4, 25.2, 2.8, 1.2, "creme", 0.9)
            + rangee(17.2, (5, (3.8, "terre"), (3.4, "sable"), (3.8, "sauge"), (3.6, "noyer"), (3.8, "bordeaux"), (3.6, "sable")))
            + mat(3.4, 26.2, 25.2, 2.8, 1.2, "creme", 0.9))


def doux_deco():
    niche = lambda x, ms: (f'<rect x="{x}" y="18" width="5" height="7.4" rx="1" fill="#6F4529" />'
                           + "".join(mat(x + 0.5 + 1.35 * k, 19.2, 1.25, 6.2, 0.3, m) for k, m in enumerate(ms)))
    tiroirs = "".join(f'<rect x="10.4" y="{y}" width="11.2" height="3.4" rx="0.9" fill="#BD875F" stroke="#7B4D30" stroke-width="0.6" />'
                      + filet(f"M13.6 {y + 1.2} H18.4", "#7B4D30", 0.8) for y in (18, 22))
    return (sol(16, 25) + mat(5, 26, 22, 2.6, 0.8, "noyer")
            + mat(6.8, 13.4, 4.2, 2.4, 0.9, "chrome") + '<circle cx="8.9" cy="9.6" r="4.6" fill="url(#mat-opaline)" />'
            + '<circle cx="8.9" cy="9.6" r="4.4" fill="none" stroke="#DDC4A0" stroke-width="0.5" />' + '<ellipse cx="10.4" cy="7.6" rx="1.5" ry="1" fill="#FFFFFF" transform="rotate(35 10.4 7.6)" />'
            + mat(17.4, 13.3, 9, 2.5, 0.7, "bordeaux") + mat(18.4, 10.9, 7, 2.4, 0.7, "sable")
            + mat(2.6, 15.6, 26.8, 11.4, 2.6, "noyer", 0.35) + niche(4.4, ("sable", "bordeaux", "sauge")) + niche(22.6, ("sauge", "sable", "terre")) + tiroirs)


def doux_coiffeuse():
    tulipe = lambda x, y, a: (f'<path transform="translate({x} {y}) rotate({a})" d="M-1.6 -3 Q-2 0.3 0 0.3 Q2 0.3 1.6 -3 L0.8 -2.2 L0 -3.4 L-0.8 -2.2 Z" fill="url(#mat-bordeaux)" />')
    return (sol(16.5, 13) + mat(9.6, 2.2, 14, 23.4, 3.6, "chrome") + '<rect x="10.8" y="3.4" width="11.6" height="21" rx="2.6" fill="url(#mat-verre)" />'
            + filet("M13 8.4 L16 5.4 M13.2 11.4 L14.6 10", "#FFFFFF", 1).replace(" />", ' opacity="0.9" />')
            + filet("M5.8 13 L4.6 10.4 M5.8 13 L7.2 10", "#74824F", 0.7) + tulipe(4.2, 10.6, -14) + tulipe(7.6, 10.2, 14) + tulipe(5.9, 8.6, 0)
            + mat(4.4, 12.4, 2.8, 4.8, 1, "blanc")
            + mat(2.6, 17, 26.8, 5.2, 1.8, "noyer", 0.35)
            + "".join(f'<rect x="{x}" y="18.2" width="11.6" height="2.9" rx="0.8" fill="#BD875F" stroke="#7B4D30" stroke-width="0.5" />' + filet(f"M{x + 4} 19.3 H{x + 7.6}", "#7B4D30", 0.7) for x in (4, 16.4))
            + mat(12.6, 26, 1.7, 2.8, 0.7, "rouge") + mat(18.7, 26, 1.7, 2.8, 0.7, "rouge") + mat(11.4, 23.2, 10.2, 3.8, 1.8, "rouge", 0.4))


def doux_coffre():
    def tresse(x0, x1, ys):
        d = ""
        for k, y in enumerate(ys):
            x = x0 + (1.1 if k % 2 else 0)
            while x + 1.6 <= x1:
                d += f"M{x:.1f} {y} h1.4 "
                x += 2.3
        return filet(d, "#A97C45", 0.7).replace(" />", ' opacity="0.55" />')
    return (sol(16, 24) + mat(3.8, 14, 24.4, 14.6, 2.4, "osier") + tresse(5, 27.4, (17.4, 19.6, 21.8, 24, 26.2))
            + mat(2.8, 8, 26.4, 6.6, 2.8, "osier", 0.6) + tresse(5, 27.6, (10.2, 12))
            + mat(3.2, 13.8, 25.6, 1.4, 0.7, "cuir")
            + "".join(mat(x, 8, 2.4, 14, 0.7, "cuir") + mat(x - 0.4, 17.4, 3.2, 2.9, 0.7, "chrome") + f'<rect x="{x + 0.5}" y="18.3" width="1.4" height="1.1" rx="0.3" fill="#95653F" />' for x in (8.2, 21.4)))


# ---------- C. Le volume, comme dans la pièce ----------

def ombre(x0, x1, y0, y1, op=0.22):
    f = S.flou(3)
    return S.poly([(a, b, 0) for a, b in S.arrondi(x0 - 0.05, x1 + 0.22, y0 - 0.05, y1 + 0.16, 0.2)], "#6E4426", f' opacity="{op}" filter="url(#{f})"')


def facade(x, ya, yb, za, zb, c, joint, gorge=True):
    s = S.poly(S.panneau_x(x, ya, yb, za, zb, 0.07), joint) + S.poly(S.panneau_x(x + 0.003, ya + 0.045, yb - 0.045, za + 0.045, zb - 0.045, 0.05), c)
    if gorge:
        m, d = (ya + yb) / 2, (yb - ya) * 0.2
        s += S.ligne([(x + 0.005, m - d, zb - 0.16), (x + 0.005, m + d, zb - 0.16)], joint, 2.6)
    return s


def habit(y, demi, bas, ourlet, zh, clair, fonce, xm=0.5):
    """Un vêtement pendu en travers de la tringle : une épaisseur, puis sa face."""
    forme = [(xm - 0.09, zh), (xm, zh - 0.07), (xm + 0.09, zh), (xm + demi, zh - 0.13), (xm + demi + 0.02, zh - 0.3), (xm + ourlet, bas), (xm - ourlet, bas), (xm - demi - 0.02, zh - 0.3), (xm - demi, zh - 0.13)]
    s = S.ligne([(xm, y - 0.06, zh - 0.02), (xm, y - 0.06, zh + 0.2)], "#8E959D", 2.2)
    for k in range(8):
        s += S.poly([(u, y - 0.2 + 0.025 * k, z) for u, z in forme], fonce)
    return s + S.poly([(u, y, z) for u, z in forme], clair)


def volume_dressing():
    K, z0, zr = S.CREME_DOUX, 0.98, 2.78
    s = ombre(0, 1.05, 0, 2.3) + S.volume(0, 1.05, 0, 2.3, 0, z0, 0.2, dict(K, x="#F3E8D3", y="#D8C6A6"), roule=0.1, eclat=0.3)
    for (a, b) in ((0.16, 1.12), (1.18, 2.14)):
        for (c, d) in ((0.1, 0.45), (0.49, 0.84)):
            s += facade(1.054, a, b, c, d, "#FBF4E6", "#C4AC84")
    s += S.ligne([(0.5, 0.05, zr), (0.5, 2.25, zr)], "#8E959D", 4.6) + S.ligne([(0.5, 0.05, zr + 0.03), (0.5, 2.25, zr + 0.03)], "#F4F6F8", 1.4)
    for v in ((0.45, 0.3, 1.1, 0.36, "#EBD6B2", "#C4A878"), (0.98, 0.32, 1.62, 0.32, "#93AACB", "#6F88AC"), (1.5, 0.32, 1.62, 0.32, "#FFFFFF", "#D6CCBB"), (2.05, 0.27, 1.1, 0.4, "#57535C", "#3B3840")):
        s += habit(v[0], v[1], v[2], v[3], zr - 0.2, v[4], v[5])
    return s


def dos(y, l, z, h, c, x1=0.72, x0=0.12):
    face, cote, dessus = c, S.melange(c, "#4A3328", 0.24), S.melange(c, "#FFF6E6", 0.45)
    return (S.poly([(x1, y, z), (x1, y + l, z), (x1, y + l, z + h), (x1, y, z + h)], face)
            + S.poly([(x0, y + l, z), (x1, y + l, z), (x1, y + l, z + h), (x0, y + l, z + h)], cote)
            + S.poly([(x0, y, z + h), (x1, y, z + h), (x1, y + l, z + h), (x0, y + l, z + h)], dessus)
            + S.ligne([(x1 + 0.003, y + l / 2, z + h * 0.68), (x1 + 0.003, y + l / 2, z + h * 0.84)], "#FFF6E6", 2.2, 0.8))


def volume_bibliotheque():
    T = dict(haut="#FFFDF8", x="#F6EBD6", y="#DCCBAA", reflet="#FFFFFF")
    s = ""
    for z, cs in ((0.0, ("#A56B46", "#A9B389", "#D6BC90", "#9A4A60", "#A9B389", "#C47C60")), (1.32, ("#C47C60", "#D6BC90", "#A9B389", "#B8735A", "#9A4A60", "#D6BC90"))):
        s += S.volume(0, 0.86, 0, 2.3, z, z + 0.24, 0.12, T, roule=0.06, eclat=0.3)
        for k, c in enumerate(cs):
            s += dos(0.12 + 0.345 * k, 0.33, z + 0.24, 0.78, c)
    return s


def volume_deco():
    K = S.NOYER_DOUX
    z0 = 1.0
    s = ombre(0, 0.95, 0, 2.7) + S.volume(0.06, 0.85, 0.12, 2.58, 0, 0.14, 0.14, S.SOCLE, n=8) + S.volume(0, 0.95, 0, 2.7, 0.1, z0, 0.2, K, roule=0.1, eclat=0.15)
    for a, cs in ((0.15, ("#D6BC90", "#9A4A60", "#A9B389")), (2.05, ("#A9B389", "#D6BC90", "#C47C60"))):
        s += S.poly(S.panneau_x(0.953, a, a + 0.5, 0.2, 0.84, 0.06), "#6B4228")
        for k, c in enumerate(cs):
            y = a + 0.06 + 0.13 * k
            s += S.poly([(0.956, y, 0.24), (0.956, y + 0.115, 0.24), (0.956, y + 0.115, 0.72), (0.956, y, 0.72)], c)
    s += facade(0.953, 0.74, 1.96, 0.54, 0.86, "#B97F57", "#70452A") + facade(0.953, 0.74, 1.96, 0.18, 0.5, "#B97F57", "#70452A")
    s += S.volume(0.26, 0.74, 0.32, 1.12, z0, z0 + 0.17, 0.05, dict(haut="#BC6A7E", x="#A34E63", y="#82364A", reflet="#D08A9B"), roule=0.03, n=5)
    s += S.volume(0.3, 0.7, 0.4, 1.02, z0 + 0.17, z0 + 0.33, 0.05, dict(haut="#F3E3C6", x="#E3CDA5", y="#C9AF82", reflet="#FFFFFF"), roule=0.03, n=5)
    return s + S.globe(0.48, 2.05, z0, 0.42)


def volume_coiffeuse():
    K = S.NOYER_DOUX
    s = ombre(0.0, 0.2, 0.4, 1.9, 0.18)
    m = lambda x, e, r, c: S.poly(S.panneau_x(x, 0.42 + e, 1.88 - e, e, 3.0 - e, r - e, 12), c)
    s += m(0.0, 0, 0.3, "#A9B0B7") + m(0.08, 0, 0.3, "#D5DBE0") + m(0.082, 0.09, 0.3, "#CFE1EA")
    s += S.ligne([(0.09, 1.4, 2.35), (0.09, 1.0, 2.62)], "#FFFFFF", 4, 0.85) + S.ligne([(0.09, 1.4, 2.05), (0.09, 1.2, 2.18)], "#FFFFFF", 2.6, 0.85)
    s += S.volume(0, 0.7, 0, 2.3, 0.95, 1.35, 0.14, K, roule=0.08, eclat=0.15)
    s += facade(0.703, 0.12, 1.13, 1.0, 1.28, "#B97F57", "#70452A") + facade(0.703, 1.17, 2.18, 1.0, 1.28, "#B97F57", "#70452A")
    s += S.volume(0.22, 0.5, 1.8, 2.08, 1.35, 1.78, 0.14, S.VASE_BLANC, roule=0.03, n=10)
    ax, ay = P.p(0.36, 1.94, 1.78)
    for dx, dy, a, c in ((-8, -12, -20, "#8F3D51"), (8, -11, 20, "#8F3D51"), (0, -16, 0, "#A34E63")):
        s += (f'<path d="M{ax:.1f} {ay:.1f} L{ax + dx:.1f} {ay + dy:.1f}" stroke="#7E8A55" stroke-width="2.2" stroke-linecap="round" fill="none" />'
              f'<path transform="translate({ax + dx:.1f} {ay + dy:.1f}) rotate({a})" d="M-5.4 -9 Q-7 1 0 1 Q7 1 5.4 -9 L2.6 -6.4 L0 -10.4 L-2.6 -6.4 Z" fill="{c}" />')
    R = S.ROUGE_DOUX
    s += ombre(1.05, 1.65, 0.7, 1.3, 0.2)
    for dx, dy in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
        s += S.volume(1.32 + dx - 0.08, 1.32 + dx + 0.08, 1.0 + dy - 0.08, 1.0 + dy + 0.08, 0, 0.42, 0.08, R, n=8)
    return s + S.volume(0.9, 1.74, 0.58, 1.42, 0.34, 0.74, 0.42, R, roule=0.15, n=20, eclat=0.35)


def volume_coffre():
    O = S.OSIER
    s = ombre(0, 1.2, 0, 2.1) + S.volume(0, 1.2, 0, 2.1, 0, 0.92, 0.16, O, n=10)
    for k in range(4):
        z = 0.16 + 0.19 * k
        for j in range(8):
            y = 0.14 + 0.235 * j + (0.11 if k % 2 else 0)
            if y + 0.13 < 1.98:
                s += S.ligne([(1.204, y, z), (1.204, y + 0.13, z)], "#A97C45", 2.2, 0.55)
        for j in range(4):
            x = 0.16 + 0.26 * j + (0.1 if k % 2 else 0)
            if x + 0.13 < 1.08:
                s += S.ligne([(x, 2.104, z), (x + 0.13, 2.104, z)], "#8E6536", 2.2, 0.5)
    s += S.volume(-0.03, 1.23, -0.03, 2.13, 0.92, 1.28, 0.18, O, roule=0.14, eclat=0.35, n=12)
    s += S.ligne([(1.236, 0.14, 0.95), (1.236, 1.96, 0.95)], "#A06E45", 3) + S.ligne([(0.14, 2.136, 0.95), (1.06, 2.136, 0.95)], "#875A36", 3)
    for y in (0.5, 1.6):
        s += S.ligne([(0.1, y, 1.283), (1.08, y, 1.283), (1.19, y, 1.24), (1.236, y, 1.12), (1.236, y, 0.95), (1.21, y, 0.86), (1.21, y, 0.42)], "#A06E45", 6)
        s += S.poly(S.panneau_x(1.215, y - 0.13, y + 0.13, 0.52, 0.74, 0.04), "#E3E7EB") + S.poly(S.panneau_x(1.218, y - 0.05, y + 0.05, 0.58, 0.68, 0.02), "#A06E45")
    return s


def cadre(svg):
    """Le carré qui contient tout le dessin, avec un peu d'air."""
    corps = re.sub(r'<path transform=[^>]*>', "", svg)
    xs, ys = [], []
    for d in re.findall(r' d="([^"]*)"', corps):
        n = [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
        xs += n[0::2]
        ys += n[1::2]
    for x, y, r in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', corps):
        xs += [float(x) - float(r), float(x) + float(r)]
        ys += [float(y) - float(r), float(y) + float(r)]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    c = max(x1 - x0, y1 - y0) + 3
    return f"{(x0 + x1 - c) / 2:.1f} {(y0 + y1 - c) / 2:.1f} {c:.1f} {c:.1f}"


def icone(style, cle):
    dessin = globals()[f"{style}_{cle}"]
    if style != "volume":
        return f'<svg viewBox="0 0 32 32" aria-hidden="true">{dessin()}</svg>'
    corps = S.avec_defs(dessin)
    corps = re.sub(r'(id="|url\(#)', rf"\g<1>ico-{cle}-", corps)
    return f'<svg viewBox="{cadre(corps.split("</defs>")[1])}" aria-hidden="true">{corps}</svg>'


def pose(page):
    """La page, avec les icônes choisies à la place de celles d'avant."""
    for cle in CHOISIES:
        neuf = f'<symbol id="ic-{cle}" viewBox="0 0 32 32">{globals()[f"trait_{cle}"]()}</symbol>'
        page, n = re.subn(rf'<symbol id="ic-{cle}" .*?</symbol>', lambda _: neuf, page, flags=re.S)
        assert n == 1, (cle, n)
    return page


if __name__ == "__main__":
    texte = open(sys.argv[1], encoding="utf-8").read()
    open(sys.argv[1], "w", encoding="utf-8").write(pose(texte))
    print("posées :", ", ".join(CHOISIES))
