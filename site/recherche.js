// La recherche dans « Toutes les envies » (L1-07, 24 décembre 2026) : retrouver et trier les articles,
// tous meubles confondus. Sans accès à la page, pour se tester seule (tests/recherche.test.js). L'iPhone suit
// les mêmes règles (ios/TinyStudio/Modele/Recherche.swift).
(function (racine) {
  "use strict";

  // Sans accents, sans majuscules, les apostrophes et les ligatures ramenées à leur forme simple
  function simple(texte) {
    return String(texte || "").toLowerCase().replace(/œ/g, "oe").replace(/æ/g, "ae").replace(/[’‘]/g, "'")
      .normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, " ").trim();
  }

  // Chaque mot tapé doit se trouver quelque part, dans n'importe quel ordre : « robe maje » trouve la
  // robe de Maje
  function correspond(champs, demande) {
    const texte = simple(champs.join(" "));
    return simple(demande).split(" ").every(function (mot) { return texte.includes(mot); });
  }

  // « 1 095,50 € » donne 1095.5 ; « 34 à 35 € », 34 ; sans prix, null
  function montant(prix) {
    const lu = String(prix || "").replace(/(\d)[\s\u00a0\u202f](?=\d{3}(?!\d))/g, "$1").match(/\d+(?:[.,]\d{1,2})?/);
    return lu ? Number(lu[0].replace(",", ".")) : null;
  }

  // Le tri garde l'ordre reçu, du plus récent au plus ancien ; par prix, un article sans prix finit la liste
  function trier(articles, tri) {
    if (tri !== "croissant" && tri !== "decroissant") return articles.slice();
    const sens = tri === "croissant" ? 1 : -1;
    return articles.map(function (a) { return { a: a, m: montant(a.prix) }; }).sort(function (x, y) {
      if (x.m === null || y.m === null) return (x.m === null) - (y.m === null);
      return sens * (x.m - y.m);
    }).map(function (x) { return x.a; });
  }

  const api = { simple: simple, correspond: correspond, montant: montant, trier: trier };
  racine.TinyRecherche = api;
  if (typeof module === "object" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
