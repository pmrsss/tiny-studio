"""Ce qu'on voit par la fenêtre, en style doux : des aplats fondus, une brume qui éloigne les plans, aucun
trait. Chaque paysage se dessine à plat, dans un cadre de 240 sur 290 (un centième de la pièce), puis une
seule transformation le pose sur le mur de droite. Trois moments, un groupe chacun : la page n'en montre
qu'un, selon l'heure (classes « vue-jour », « vue-soir », « vue-nuit »).

Le paysage : des toits de zinc, choisis par Pauline le 21 décembre 2026 (un jardin et la mer écartés).
"""
import random

import piece_par_defaut as P

L, H = 240, 290
NUMERO = [0]


class Dessin:
    """Des formes et leurs dégradés, ensemble : la fenêtre est hors du mobilier, elle porte ses définitions."""

    def __init__(self):
        self.defs, self.out = [], []

    def ident(self):
        NUMERO[0] += 1
        return f"vue-{NUMERO[0]}"

    def fondu(self, v0, v1, *stops):
        """Un dégradé vertical, de v0 à v1."""
        i, n = self.ident(), len(stops) - 1
        st = "".join(f'<stop offset="{k / n:.3f}" stop-color="{c[:7]}" stop-opacity="{int(c[7:] or "FF", 16) / 255:.2f}" />' for k, c in enumerate(stops))
        self.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{v0}" x2="0" y2="{v1}">{st}</linearGradient>')
        return f"url(#{i})"

    def rond(self, clair, fonce, op=1.0, fx=0.38, fy=0.32):
        """Un dégradé rond : un halo."""
        i = self.ident()
        self.defs.append(f'<radialGradient id="{i}" cx="0.5" cy="0.5" r="0.55" fx="{fx}" fy="{fy}"><stop offset="0" stop-color="{clair}" />'
                         f'<stop offset="1" stop-color="{fonce}" stop-opacity="{op}" /></radialGradient>')
        return f"url(#{i})"

    def trace(self, d, c, extra=""):
        self.out.append(f'<path d="{d}" fill="{c}"{extra} />')

    def rect(self, x, y, w, h, c, r=0.0, extra=""):
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{c}"{extra} />')

    def cercle(self, x, y, rx, c, ry=None, extra=""):
        self.out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{(ry or rx):.1f}" fill="{c}"{extra} />')

    def nuage(self, x, y, k, c, op):
        """Un nuage au ventre plat, d'un seul tenant."""
        d = (f"M{x:.1f} {y:.1f} h{58 * k:.1f} a{9 * k:.1f} {9 * k:.1f} 0 0 0 {1 * k:.1f} {-18 * k:.1f} a{13 * k:.1f} {13 * k:.1f} 0 0 0 {-19 * k:.1f} {-9 * k:.1f} "
             f"a{16 * k:.1f} {16 * k:.1f} 0 0 0 {-28 * k:.1f} {5 * k:.1f} a{11 * k:.1f} {11 * k:.1f} 0 0 0 {-12 * k:.1f} {22 * k:.1f} Z")
        self.trace(d, c, f' opacity="{op}"')

    def rendu(self):
        return "<defs>" + "".join(self.defs) + "</defs>" + "".join(self.out)


CIELS = dict(jour=("#B5D5E4", "#D3E6EA", "#F0F2E8"), soir=("#C9A9BE", "#EDBFB4", "#FADFB6"), nuit=("#3D4870", "#55638F", "#8189AC"))


def ciel(d, m, horizon):
    """Le ciel et ses astres : des nuages le jour, le soleil bas le soir, un croissant et des étoiles la nuit."""
    d.rect(-5, -5, L + 10, H + 10, d.fondu(0, horizon, *CIELS[m]))
    if m == "jour":
        d.nuage(48, 74, 1.0, d.fondu(40, 76, "#FFFFFF", "#F3F7F6"), 0.95)
        d.nuage(150, 116, 0.8, d.fondu(88, 118, "#FFFFFF", "#F3F7F6"), 0.85)
    elif m == "soir":
        y = horizon - 32
        d.cercle(152, y, 52, d.rond("#FFE9B8", "#FFDFA6", 0, 0.5, 0.5), extra=' opacity="0.8"')
        d.cercle(152, y, 15, "#FFEFC9")
        d.nuage(42, 70, 1.0, d.fondu(36, 72, "#F6D3CC", "#F3C3B6"), 0.8)
        d.nuage(150, 96, 0.8, d.fondu(68, 98, "#F9DDCF", "#F6CDB6"), 0.75)
    else:
        rng = random.Random(11)
        for k in range(11):
            x, y = 34 + (k * 61) % 190, rng.uniform(16, horizon - 62)
            if abs(x - 76) > 24 or abs(y - 62) > 24:
                d.cercle(x, y, rng.choice((1.3, 1.6, 2.0)), "#FBF3DA", extra=' class="etoile"')
        d.cercle(76, 62, 34, d.rond("#F7EFD2", "#C9CCE0", 0, 0.5, 0.5), extra=' opacity="0.35"')
        # Le croissant, d'un seul tracé : pas de rond de ciel posé par-dessus
        d.trace("M80 46 A16.5 16.5 0 1 0 92 70 A13.5 13.5 0 0 1 80 46 Z", "#FBF1D2")


def fenetres(d, xs, y, w, h, eteinte, allumee, lesquelles, cadre):
    for k, x in enumerate(xs):
        d.rect(x - 1.4, y - 1.4, w + 2.8, h + 2.8, cadre, 1.8)
        d.rect(x, y, w, h, allumee if k in lesquelles else eteinte, 1)


def toits(d, m):
    """Des toits de zinc et des façades crème, un dôme au loin ; les fenêtres s'allument avec le soir."""
    ciel(d, m, 176)
    c = dict(
        jour=dict(loin="#C6D3D8", zinc="#A9BAC4", zinc2="#94A8B4", mur="#F4E8D5", mur2="#EADBC3", pot="#D19A83", vitre="#A7BEC8", lum="#A7BEC8", cadre="#FBF5EA"),
        soir=dict(loin="#D9B2B2", zinc="#B09CA8", zinc2="#9A8898", mur="#F0D2B8", mur2="#E2BDA3", pot="#BE7E6C", vitre="#A894A2", lum="#FFE0A0", cadre="#F7E0CB"),
        nuit=dict(loin="#6D779E", zinc="#56628A", zinc2="#48547A", mur="#7C819F", mur2="#6B7192", pot="#705F7C", vitre="#4B5678", lum="#FFDD93", cadre="#8D92AE"))[m]
    # Les fenêtres allumées : combles et étage à gauche, combles et étage à droite
    allume = {"jour": ((), (), (), ()), "soir": ((1,), (), (), (0,)), "nuit": ((0,), (0, 1), (1,), (0, 1))}[m]
    # Au loin, dans la brume : la ligne des toits et un dôme
    flou = d.fondu(140, 214, c["loin"], melange(c["loin"], CIELS[m][2], 0.55))
    d.trace("M-5 190 V178 H22 V170 H44 V180 H84 V172 H92 C92 156 100 148 107 146 V139 H109 V146 C116 148 124 156 124 172 H132 V178 H168 V168 H190 V176 H245 V295 H-5 Z", flou)
    # L'immeuble de gauche. Deux grandes fenêtres par étage : à la taille de l'iPhone, trois se perdaient
    d.rect(18, 212, 104, 84, d.fondu(212, 290, c["mur"], c["mur2"]))
    d.rect(60, 160, 15, 20, c["mur2"], 1)
    for x in (61.5, 68.5):
        d.rect(x, 151, 5, 11, c["pot"], 1.3)
    d.trace("M14 214 L25 178 Q26.500 174 30 174 H110 Q113.500 174 115 178 L126 214 Z", d.fondu(174, 214, c["zinc"], c["zinc2"]))
    d.rect(12, 211, 116, 5.5, c["cadre"], 2)
    fenetres(d, (47, 81), 186, 16, 20, c["vitre"], c["lum"], allume[0], c["cadre"])
    fenetres(d, (45, 81), 229, 19, 34, c["vitre"], c["lum"], allume[1], c["cadre"])
    # L'immeuble de droite, plus proche et plus haut
    d.rect(134, 196, 118, 104, d.fondu(196, 290, melange(c["mur"], "#FFFFFF", 0.12 if m != "nuit" else 0.0), c["mur2"]))
    d.rect(174, 134, 20, 22, c["mur"], 1)
    for x in (176, 182, 188):
        d.rect(x, 124, 4.5, 12, c["pot"], 1.3)
    d.trace("M128 198 L140 156 Q141.500 151 146 151 H250 V198 Z", d.fondu(151, 198, melange(c["zinc"], c["zinc2"], 0.3), melange(c["zinc2"], c["zinc"], 0.1)))
    d.rect(126, 195, 124, 6.5, c["cadre"], 2)
    fenetres(d, (150, 180, 214), 166, 17, 22, c["vitre"], c["lum"], allume[2], c["cadre"])
    fenetres(d, (147, 179, 214), 214, 20, 38, c["vitre"], c["lum"], allume[3], c["cadre"])
    # Un balcon fleuri sous les fenêtres de droite
    vert = dict(jour="#8FB07C", soir="#8E8F6E", nuit="#465672")[m]
    for x in (148, 157, 166, 180, 189, 198):
        d.cercle(x, 252, 6.2, vert)


def melange(a, b, t):
    va, vb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(va, vb))


def vues_douces(xa, xb, za, zb):
    """Les trois moments des toits, posés sur le mur de droite."""
    k = P.S / 100
    kx, kz = (xb - xa) * 100 / L * k, (zb - za) * 100 / H * k
    ox, oy = P.p(xa, 0.012, zb)
    mat = f"matrix({kx * P.C30:.4f} {kx * 0.5:.4f} 0 {kz:.4f} {ox:.2f} {oy:.2f})"
    vues = []
    for m in ("jour", "soir", "nuit"):
        d = Dessin()
        toits(d, m)
        vues.append(f'<g class="vue vue-{m}"><g transform="{mat}">{d.rendu()}</g></g>')
    return vues
