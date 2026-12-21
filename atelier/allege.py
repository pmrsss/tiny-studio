"""Allège le dessin de la pièce sans que l'œil le voie : les paliers d'un dégradé et les points d'un contour
que leurs voisins suffisent à retrouver sont retirés. Les volumes doux en calculent bien plus qu'il n'en
faut (21 décembre 2026 : la page passait de 265 Ko à 1,3 Mo).
"""
import re

ECART_COULEUR = 1.6   # sur 255
ECART_TRACE = 0.035   # en unités du dessin : un dixième de pixel sur l'iPhone


def simplifie(points, ecart, garde):
    """Douglas et Peucker : garde les bouts, et tout point qui s'écarte trop de la ligne entre eux."""
    gardes, pile = {0, len(points) - 1}, [(0, len(points) - 1)]
    while pile:
        a, b = pile.pop()
        pire, k = 0.0, None
        for i in range(a + 1, b):
            e = ecart(points[a], points[b], points[i])
            if e > pire:
                pire, k = e, i
        if k is not None and pire > garde:
            gardes.add(k)
            pile += [(a, k), (k, b)]
    return [points[i] for i in sorted(gardes)]


def ecart_couleur(a, b, m):
    t = (m[0] - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0
    return max(abs(x + (y - x) * t - z) for x, y, z in zip(a[1], b[1], m[1]))


def ecart_trace(a, b, m):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((m[0] - a[0]) * dx + (m[1] - a[1]) * dy) / l2)) if l2 else 0.0
    return ((a[0] + t * dx - m[0]) ** 2 + (a[1] + t * dy - m[1]) ** 2) ** 0.5


PALIER = re.compile(r'<stop offset="([\d.]+)" stop-color="(#[0-9A-Fa-f]{6})" />')
SUITE = re.compile(r"[ML] ?(-?[\d.]+) (-?[\d.]+)(?: ?L ?-?[\d.]+ -?[\d.]+){3,}")


def degrade_leger(m):
    paliers = PALIER.findall(m.group(2))
    if len(paliers) < 4 or PALIER.sub("", m.group(2)).strip():
        return m.group(0)
    pts = [(float(o), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)), c) for o, c in paliers]
    st = "".join(f'<stop offset="{f"{o:.3f}".rstrip("0").rstrip(".")}" stop-color="{c}" />' for o, _, c in simplifie(pts, ecart_couleur, ECART_COULEUR))
    return m.group(1) + st + m.group(3)


def suite_legere(m):
    pts = [(float(a), float(b)) for a, b in re.findall(r"(-?[\d.]+) (-?[\d.]+)", m.group(0))]
    # Un contour fermé revient sur lui-même : on le coupe à son point le plus lointain
    loin = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    gardes = (simplifie(pts[:loin + 1], ecart_trace, ECART_TRACE)[:-1] if loin else []) + simplifie(pts[loin:], ecart_trace, ECART_TRACE)
    return m.group(0)[0] + "L".join(f"{a:g} {b:g}" for a, b in gardes)


def allege(svg):
    svg = re.sub(r"(<linearGradient\b[^>]*>)(.*?)(</linearGradient>)", degrade_leger, svg, flags=re.S)
    return re.sub(r'(<path\b[^>]*? d=")([^"]*)"', lambda m: m.group(1) + SUITE.sub(suite_legere, m.group(2)) + '"', svg)
