// Les visuels des articles : la photo du produit (champ « image »), par son adresse ; à défaut,
// une vignette neutre, l'icône du meuble.
const dessins = {};  // les dessins des premiers articles, remplacés par les packshots le 19 octobre 2026, sont dans l'historique Git

// Les cinq meubles, vides au départ : en ligne, le studio s'ouvre vide (décision de Pauline,
// 19 octobre 2026). Chaque meuble donne sa teinte à son panneau.

const meubles = {
  dressing: {
    nom: "Le dressing",
    teinte: "#F3C3CC",
    vide: "Ton prochain coup de cœur mode ira ici.",
    articles: []
  },
  bibliotheque: {
    nom: "La bibliothèque",
    teinte: "#D9A877",
    vide: "Le prochain livre qui te fait envie ira ici.",
    articles: []
  },
  deco: {
    nom: "La commode déco",
    teinte: "#A9B9F0",
    vide: "Ta prochaine trouvaille déco ira ici.",
    articles: []
  },
  coffre: {
    nom: "Le coffre fourre-tout",
    teinte: "#C98A52",
    vide: "Tout ce qui ne va dans aucun meuble ira ici.",
    articles: []
  },
  coiffeuse: {
    nom: "La coiffeuse",
    teinte: "#EED3AE",
    vide: "Ton prochain soin ou ton prochain rouge à lèvres ira ici.",
    articles: []
  }
};


// Les articles enregistrés dans le navigateur (issue n° 3, 19 octobre 2026) : à la première visite,
// les articles de départ ci-dessus ; ensuite, ce que l'on a rangé, retiré ou déplacé. Les photos
// restent enregistrées par leur adresse, comme prévu dans le choix technique du 15 octobre 2026.
const CLE_ARTICLES = "tiny-studio-articles";
let stockageOk = true;

function lireArticles() {
  try {
    localStorage.setItem("tiny-studio-essai", "1");
    localStorage.removeItem("tiny-studio-essai");
    const enregistres = JSON.parse(localStorage.getItem(CLE_ARTICLES));
    if (!enregistres) return;
    Object.keys(meubles).forEach(function (cle) {
      if (Array.isArray(enregistres[cle])) meubles[cle].articles = enregistres[cle];
    });
  } catch (e) {
    stockageOk = false;
  }
}

function enregistrerArticles() {
  const contenu = {}, aSoi = function (a) { return !a.exemple; };
  // Le studio d'essai : les exemples ne s'enregistrent pas, et laissent la place au premier article rangé
  const commence = Object.keys(meubles).some(function (cle) { return meubles[cle].articles.some(aSoi); });
  Object.keys(meubles).forEach(function (cle) {
    contenu[cle] = meubles[cle].articles.filter(aSoi);
    if (commence) meubles[cle].articles = contenu[cle];
  });
  try {
    localStorage.setItem(CLE_ARTICLES, JSON.stringify(contenu));
    stockageOk = true;
  } catch (e) {
    stockageOk = false;
  }
  signalerStockage();
}

// Si le navigateur refuse d'enregistrer (navigation privée, stockage plein), un message discret le
// dit sous le logo ; l'app reste utilisable le temps de la visite
function signalerStockage() {
  document.getElementById("alerte-stockage").hidden = stockageOk;
}

// Le meuble qui contient un article : les articles de départ ne portent pas le champ « meuble »
function meubleDe(article) {
  return Object.keys(meubles).find(function (cle) { return meubles[cle].articles.indexOf(article) !== -1; });
}

lireArticles();

// Le studio d'essai (L4-15, 1er janvier 2027) : « Essayer le studio », sur la vitrine, ouvre ?essai. Le studio est
// rempli de nos exemples, jamais vide (règle de Pauline, 31 décembre 2026) : des articles sans marque, avec nos propres
// photos. Ils laissent la place dès le premier article rangé (enregistrerArticles)
const ESSAI = {
  dressing: [
    { nom: "Robe noire plissée", prix: "44,90 €", prixBarre: "59,90 €", remise: "-25 %", image: "robe" },
    { nom: "Trench beige", prix: "119,90 €", image: "trench" },
    { nom: "Veste en jean", prix: "69,90 €", image: "jean" },
    { nom: "Pull en laine", prix: "59,90 €", image: "pull" },
    { nom: "T-shirt blanc", prix: "19,90 €", image: "tshirt" }
  ],
  deco: [
    { nom: "Lampe boule", prix: "59,90 €", image: "lampe" },
    { nom: "Tulipes et vase", prix: "34,90 €", image: "tulipes" },
    { nom: "Tabouret rouge", prix: "49,90 €", image: "tabouret" }
  ],
  bibliotheque: [
    { nom: "Romans d’occasion", prix: "24,50 €", image: "romans" },
    { nom: "Cadre photo", prix: "17,90 €", image: "cadre" }
  ]
};

function aDesArticles() {
  try {
    const ranges = JSON.parse(localStorage.getItem(CLE_ARTICLES)) || {};
    return Object.keys(ranges).some(function (cle) { return Array.isArray(ranges[cle]) && ranges[cle].length > 0; });
  } catch (e) { return false; }
}

const enEssai = new URLSearchParams(location.search).has("essai") && !aDesArticles();
if (enEssai) {
  Object.keys(meubles).forEach(function (cle) {
    meubles[cle].articles = (ESSAI[cle] || []).map(function (a) {
      return Object.assign({ id: "exemple-" + a.image, exemple: true, marque: "Marque" }, a, { image: "vitrine/exemples/" + a.image + ".webp" });
    });
  });
  document.getElementById("avis-essai").hidden = false;
}
signalerStockage();

// Le tag « Acheté » : il se coche et se décoche sur chaque fiche, et le navigateur s'en souvient
const CLE_ACHATS = "tiny-studio-achats";

function lireAchats() {
  try { return JSON.parse(localStorage.getItem(CLE_ACHATS)) || {}; } catch (e) { return {}; }
}

function enregistrerAchats(achats) {
  // Un exemple de l'essai coché « Acheté » s'oublie avec lui
  const gardes = Object.fromEntries(Object.entries(achats).filter(function (a) { return a[0].indexOf("exemple-") !== 0; }));
  try { localStorage.setItem(CLE_ACHATS, JSON.stringify(gardes)); } catch (e) { stockageOk = false; }
  signalerStockage();
}

let achats = lireAchats();

function estAchete(article) {
  return article.id in achats ? achats[article.id] : Boolean(article.achete);
}

function libelleNombre(n) {
  if (n === 0) return "Aucun article";
  return n === 1 ? "1 article" : n + " articles";
}

// Les pastilles de nombre, sur les meubles et sur les boutons
function afficherCompteurs() {
  // Le studio vide (issue n° 4) : sans message d'accueil depuis le 24 décembre 2026 (Pauline), c'est le
  // bouton « + » qui dit quoi faire, en s'élargissant avec le mot « Ajouter » (style.css)
  const studioVide = Object.keys(meubles).every(function (cle) { return meubles[cle].articles.length === 0; });
  document.documentElement.classList.toggle("studio-vide", studioVide);
  // Le nombre d'articles en toutes lettres, dans la carte des meubles, et pour les lecteurs d'écran dans le tiroir ;
  // « Vide » plutôt qu'« Aucun article » (choix de Pauline, 19 octobre 2026)
  document.querySelectorAll("[data-compte-texte]").forEach(function (element) {
    const n = meubles[element.dataset.compteTexte].articles.length;
    element.textContent = n === 0 ? "Vide" : libelleNombre(n);
  });
  // Les pastilles posées sur les meubles de la pièce
  document.querySelectorAll("[data-compte]").forEach(function (element) {
    const n = meubles[element.dataset.compte].articles.length;
    element.textContent = n;
    element.classList.toggle("zero", n === 0);
  });
  document.querySelectorAll(".meuble").forEach(function (element) {
    const meuble = meubles[element.dataset.meuble];
    const promo = meuble.articles.some(function (a) { return a.remise; });
    element.setAttribute("aria-label", "Ouvrir " + meuble.nom.toLowerCase() + ", " + libelleNombre(meuble.articles.length).toLowerCase()
      + (promo ? ", dont un article en promotion" : ""));
    element.classList.toggle("est-vide", meuble.articles.length === 0);
  });
  // La pièce dorée « % » : sur l'épingle du meuble et sur sa case dans la barre, s'il contient un article remisé
  document.querySelectorAll("[data-meuble]").forEach(function (element) {
    element.classList.toggle("en-promo", meubles[element.dataset.meuble].articles.some(function (a) { return a.remise; }));
  });
}

// Le panneau : il montre ce qui est rangé dans le meuble choisi
const panneau = document.getElementById("panneau");
const liste = document.getElementById("articles");
const vide = document.getElementById("vide");
let meubleOuvert = null;  // le meuble dont le panneau est ouvert, proposé pour ranger un nouvel article
// Le mode « Sélectionner » du panneau, et les articles cochés (20 novembre 2026)
let enSelection = false;
const selection = new Set();
const boutonSelectionner = document.getElementById("selectionner");

// Les règles de mise en forme des photos (décision de Pauline, 19 octobre 2026) :
// 1. la case prend la couleur du fond de la photo ;
// 2. le produit est recadré à son contour, puis centré ; les ombres portées ne comptent pas dans
//    le contour, sinon le produit paraît décalé du côté opposé à son ombre ;
// 3. il occupe 80 % de la case dans sa plus grande dimension, la même marge pour tous ;
// 4. si le fond n'est pas uni, ou si le site interdit de lire la photo, elle remplit toute la case ;
// 5. si le produit touche deux bords de la photo ou plus, la photo est déjà cadrée serré : elle est
//    montrée entière, centrée, sans recadrage (20 octobre 2026) ;
// 6. les articles de la bibliothèque (livres, BD, carnets, agendas, papeterie) sont montrés comme un
//    livre posé : la couverture entière, centrée, sur fond blanc, sans analyse (20 octobre 2026).
// L'analyse se fait une fois, et ses résultats (« fond », « cadre » ou « plein ») s'enregistrent avec
// l'article, avec le numéro de la règle (« analyse ») : quand la règle change, la photo est relue.
const VERSION_ANALYSE = 3;  // 2 : les ombres ne comptent plus dans le contour (19 octobre 2026) ;
                            // 3 : une photo déjà cadrée serré n'est plus recadrée (20 octobre 2026)
function analyserPhoto(adresse, rappel) {
  const sonde = new Image();
  sonde.crossOrigin = "anonymous";
  sonde.addEventListener("load", function () {
    try {
      // La photo réduite à 160 pixels au plus suffit pour trouver le fond et le contour
      const echelle = Math.min(1, 160 / Math.max(sonde.naturalWidth, sonde.naturalHeight));
      const w = Math.max(8, Math.round(sonde.naturalWidth * echelle));
      const h = Math.max(8, Math.round(sonde.naturalHeight * echelle));
      const toile = document.createElement("canvas");
      toile.width = w;
      toile.height = h;
      const ctx = toile.getContext("2d");
      ctx.drawImage(sonde, 0, 0, w, h);
      const pixels = ctx.getImageData(0, 0, w, h).data;
      const pixel = function (x, y) { const i = (y * w + x) * 4; return [pixels[i], pixels[i + 1], pixels[i + 2]]; };
      // Le fond, c'est la couleur que partagent au moins cinq des huit points du bord : le produit
      // peut toucher un bord, et un fond de studio a souvent un léger dégradé
      const xs = [1, Math.round(w / 2), w - 2], ys = [1, Math.round(h / 2), h - 2];
      const points = [[xs[0], ys[0]], [xs[2], ys[0]], [xs[0], ys[2]], [xs[2], ys[2]], [xs[1], ys[0]], [xs[1], ys[2]], [xs[0], ys[1]], [xs[2], ys[1]]].map(function (p) { return pixel(p[0], p[1]); });
      const ecart = function (p, q) { return Math.max(Math.abs(p[0] - q[0]), Math.abs(p[1] - q[1]), Math.abs(p[2] - q[2])); };
      const groupes = points.map(function (p) { return points.filter(function (q) { return ecart(p, q) <= 16; }); });
      const groupe = groupes.reduce(function (a, g) { return g.length > a.length ? g : a; });
      if (groupe.length < 5) { rappel(null); return; }
      const fond = [0, 1, 2].map(function (i) {
        return Math.round(groupe.reduce(function (s, p) { return s + p[i]; }, 0) / groupe.length);
      });
      // Le contour du produit : tout ce qui s'écarte nettement du fond, sauf les ombres. Une ombre est
      // grise (ses trois couleurs restent proches), plus sombre que le fond, mais de peu
      const lum = function (p) { return (p[0] + p[1] + p[2]) / 3; };
      const ombre = function (p) {
        const assombri = lum(fond) - lum(p);
        return assombri > 0 && assombri < 70 && Math.max(p[0], p[1], p[2]) - Math.min(p[0], p[1], p[2]) < 20;
      };
      let x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          const p = pixel(x, y);
          if (ecart(p, fond) > 28 && !ombre(p)) {
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
            if (y < y0) y0 = y;
            if (y > y1) y1 = y;
          }
        }
      }
      // Le produit touche deux bords ou plus : la photo est déjà cadrée serré, et un produit clair sur
      // un fond clair ne se distingue que par ses motifs ; on la garde entière
      const marge = 0.03;  // à 3 % près du bord
      const bords = (x0 <= w * marge) + (y0 <= h * marge) + (x1 >= w * (1 - marge) - 1) + (y1 >= h * (1 - marge) - 1);
      const cadre = x1 < 0 || bords >= 2 ? [0, 0, 1, 1] : [x0 / w, y0 / h, (x1 + 1) / w, (y1 + 1) / h].map(function (v) { return Math.round(v * 1000) / 1000; });
      rappel({ fond: "#" + fond.map(function (v) { return v.toString(16).padStart(2, "0"); }).join("").toUpperCase(), cadre: cadre });
    } catch (e) {
      rappel(null);
    }
  });
  sonde.addEventListener("error", function () { rappel(null); });
  sonde.src = adresse;
}

// La boutique, sur un site qui vend plusieurs marques : la fiche dit « chez Zalando » à la suite de la marque
// (choix de Pauline, 20 novembre 2026, à côté du prix ; sur la ligne de la marque depuis le 24 novembre), sauf quand la marque est celle du site (ASOS DESIGN chez ASOS, Merci chez Merci).
// Seuls les sites connus pour vendre plusieurs marques sont nommés ; un autre s'ajoute quand la base de liens le montre
const BOUTIQUES = {
  "zalando.fr": "Zalando", "asos.com": "ASOS", "printemps.com": "Printemps", "amazon.fr": "Amazon",
  "vinted.fr": "Vinted", "sephora.fr": "Sephora", "placedestendances.com": "Place des Tendances",
  "joybuy.fr": "Joybuy", "fnac.com": "Fnac", "cultura.com": "Cultura", "courir.com": "Courir",
  "thecoolrepublic.com": "The Cool Republic", "merci-merci.com": "Merci"
};
function boutique(article) {
  let hote = "";
  try { hote = new URL(article.lien).hostname.replace(/^www\./, ""); } catch (e) { return ""; }
  const nom = BOUTIQUES[hote] || window.TinyMoteur.nomDuReseau(article.lien);
  if (!nom) return "";
  const simple = function (s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g, ""); };
  return simple(article.marque).includes(simple(nom)) ? "" : nom;
}

// Une photo portée, reconnue à son adresse : le mannequin en pied, tout petit une fois réduit à la case.
// Choix de Pauline (19 novembre 2026) : la photo de l'article seul d'abord (le moteur la prend quand le site
// en a une), sinon la photo portée recadrée. Zara nomme ses photos portées « -p » et « -a1 », « -a2 »…
function photoPortee(adresse) {
  return /^https:\/\/static\.zara\.net\/.*-(p|a\d+)\/[^/?]*$/.test(String(adresse).split("?")[0]);
}

// Place la photo pour que le contour du produit occupe 80 % de la case, centré
function cadrer(img, cadre) {
  function placer() {
    const W = img.naturalWidth, H = img.naturalHeight;
    if (!W || !H) return;
    // En pourcentages de la case, qui est carrée : le calcul ne dépend pas de sa taille à l'écran
    const cw = (cadre[2] - cadre[0]) * W, ch = (cadre[3] - cadre[1]) * H;
    const k = 80 / Math.max(cw, ch);
    img.classList.add("cadree");
    img.style.width = W * k + "%";
    img.style.height = H * k + "%";
    img.style.left = 50 - (cadre[0] * W + cw / 2) * k + "%";
    img.style.top = 50 - (cadre[1] * H + ch / 2) * k + "%";
  }
  if (img.complete) placer(); else img.addEventListener("load", placer);
}

function fiche(article) {
  const ligne = document.createElement("li");
  const achete = estAchete(article);
  ligne.className = "article" + (achete ? " achete" : "");

  // Le visuel : la photo du produit si on l'a, sinon le dessin d'exemple. Avec un lien, il ouvre
  // lui aussi le site du produit dans un nouvel onglet (19 octobre 2026)
  const avecLien = article.lien && !enSelection;  // en sélection, toucher la fiche la coche
  const visuel = document.createElement(avecLien ? "a" : "span");
  visuel.className = "visuel";
  if (avecLien) {
    visuel.href = article.lien;
    visuel.target = "_blank";
    visuel.rel = "noopener";
    visuel.tabIndex = -1;  // le nom porte déjà le lien au clavier
  }
  // Sans photo, ou si la photo ne se charge pas : une vignette neutre, l'icône du meuble
  const cleMeuble = article.meuble || meubleDe(article) || "coffre";
  const neutre = '<svg class="vignette-neutre"><use href="#ic-' + cleMeuble + '" /></svg>';
  if (article.image && cleMeuble === "bibliotheque" && !article.exemple) {
    // Un livre, un carnet : la couverture entière, centrée, posée sur fond blanc, avec une ombre douce
    visuel.style.background = "#FFFFFF";
    visuel.classList.add("visuel-livre");
    const img = document.createElement("img");
    img.src = article.image;
    img.alt = "";
    img.loading = "lazy";
    img.addEventListener("error", function () { visuel.style.background = ""; visuel.classList.remove("visuel-livre"); visuel.innerHTML = neutre; });
    visuel.appendChild(img);
  } else if (article.image && photoPortee(article.image)) {
    // Une photo portée par un mannequin : elle remplit la case, cadrée sur le haut, où est l'article
    visuel.classList.add("visuel-plein", "visuel-portee");
    const img = document.createElement("img");
    img.src = article.image;
    img.alt = "";
    img.loading = "lazy";
    img.addEventListener("error", function () { visuel.classList.remove("visuel-plein", "visuel-portee"); visuel.innerHTML = neutre; });
    visuel.appendChild(img);
  } else if (article.image) {
    // La case prend la couleur du fond de la photo : le produit y flotte, centré, sans toucher les bords
    visuel.style.background = article.fond || "#FFFFFF";
    visuel.classList.toggle("visuel-plein", Boolean(article.plein));
    const img = document.createElement("img");
    img.src = article.image;
    const aJour = article.analyse === VERSION_ANALYSE;
    if (article.cadre && aJour) cadrer(img, article.cadre);
    // La photo n'a pas encore été analysée, ou avec une règle plus ancienne : elle l'est, et le résultat s'enregistre
    if (!aJour) {
      analyserPhoto(article.image, function (resultat) {
        article.analyse = VERSION_ANALYSE;
        delete article.plein;
        if (resultat) {
          article.fond = resultat.fond;
          article.cadre = resultat.cadre;
          visuel.style.background = resultat.fond;
          visuel.classList.remove("visuel-plein");
          cadrer(img, resultat.cadre);
        } else {
          article.plein = true;
          visuel.classList.add("visuel-plein");
        }
        enregistrerArticles();
      });
    }
    img.alt = "";
    img.loading = "lazy";
    img.addEventListener("error", function () { visuel.style.background = ""; visuel.innerHTML = neutre; });
    visuel.appendChild(img);
  } else {
    visuel.innerHTML = dessins[article.dessin] || neutre;
  }
  visuel.setAttribute("aria-hidden", "true");
  ligne.appendChild(visuel);

  // Le texte : un lien vers le site du produit quand il existe
  const texte = document.createElement(avecLien ? "a" : "div");
  texte.className = "article-texte";
  if (avecLien) {
    texte.href = article.lien;
    texte.target = "_blank";
    texte.rel = "noopener";
  }
  texte.innerHTML = '<p class="article-marque"></p><p class="article-nom"></p><p class="article-ligne"><span class="article-prix"></span><span class="article-lien"></span></p>';
  if (article.marque) {
    texte.querySelector(".article-marque").insertAdjacentHTML("beforeend", '<span class="marque-nom"></span>');
    texte.querySelector(".marque-nom").textContent = article.marque;
  }
  texte.querySelector(".article-nom").textContent = article.nom;
  texte.querySelector(".article-prix").textContent = article.prix;
  // En promotion : le prix du moment en rose, l'ancien barré, la pastille de la remise, une précision
  if (article.prixBarre) {
    const prix = texte.querySelector(".article-prix");
    prix.classList.add("prix-promo");
    prix.insertAdjacentHTML("afterend", '<span class="prix-barre"></span><span class="remise"></span>');
    texte.querySelector(".prix-barre").textContent = article.prixBarre;
    texte.querySelector(".prix-barre").setAttribute("aria-label", "au lieu de " + article.prixBarre);
    texte.querySelector(".remise").textContent = article.remise || "";
  }
  const chez = boutique(article);
  if (chez) {
    texte.querySelector(".article-marque").insertAdjacentHTML("beforeend", '<span class="article-boutique"></span>');
    texte.querySelector(".article-boutique").textContent = (window.TinyMoteur.nomDuReseau(article.lien) ? "sur " : "chez ") + chez;  // une ancienne publication
  }
  if (article.precision) {
    texte.querySelector(".article-ligne").insertAdjacentHTML("beforeend", '<span class="precision"></span>');
    texte.querySelector(".precision").textContent = article.precision;
  }
  // Le lien vers le site porte sur toute la fiche, sans mention (retirée le 19 octobre 2026) ;
  // un exemple sans lien garde la mention « Exemple fictif »
  if (article.lien) {
    texte.querySelector(".article-lien").remove();
  } else {
    texte.querySelector(".article-lien").textContent = "Exemple fictif";
    texte.querySelector(".article-lien").className = "article-exemple";
  }
  ligne.appendChild(texte);

  // En sélection (20 novembre 2026) : une case ronde à droite de la carte, toute la fiche la coche ; la
  // fiche se resserre, sans ses boutons (21 novembre)
  if (enSelection) {
    const caseACocher = document.createElement("input");
    caseACocher.type = "checkbox";
    caseACocher.className = "case-selection";
    caseACocher.checked = selection.has(article);
    caseACocher.setAttribute("aria-label", "Sélectionner « " + article.nom + " »");
    ligne.prepend(caseACocher);
    ligne.classList.add("selectionnable");
    ligne.classList.toggle("selectionnee", caseACocher.checked);
    caseACocher.addEventListener("change", function () {
      if (caseACocher.checked) selection.add(article); else selection.delete(article);
      ligne.classList.toggle("selectionnee", caseACocher.checked);
      majSelection();
    });
    ligne.addEventListener("click", function (evenement) {
      if (evenement.target !== caseACocher) caseACocher.click();
    });
  }

  // Le bouton « Acheté »
  const bouton = document.createElement("button");
  bouton.type = "button";
  bouton.className = "bouton-achete";
  bouton.setAttribute("aria-pressed", achete ? "true" : "false");
  bouton.textContent = achete ? "Acheté ✓" : "Marquer comme acheté";
  bouton.addEventListener("click", function () {
    achats[article.id] = !estAchete(article);
    enregistrerAchats(achats);
    const nouvelle = ficheAffichee(article);
    ligne.replaceWith(nouvelle);
    nouvelle.querySelector(".bouton-achete").focus();
  });
  // Les actions de la fiche (issue n° 5, 20 octobre 2026) : « Marquer comme acheté » en texte, puis
  // trois boutons-icônes ronds, Modifier, Déplacer et Retirer, chacun nommé pour les lecteurs d'écran
  const actions = document.createElement("div");
  actions.className = "article-actions";
  function boutonIcone(classe, icone, action) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "bouton-icone " + classe;
    b.innerHTML = '<svg aria-hidden="true"><use href="#ic-' + icone + '" /></svg>';
    b.setAttribute("aria-label", action + " « " + article.nom + " »");
    b.title = action;
    return b;
  }
  const modification = boutonIcone("bouton-modifier", "crayon", "Modifier");
  modification.setAttribute("aria-haspopup", "dialog");
  modification.addEventListener("click", function () { ouvrirFenetre(article, null); });
  const deplacement = boutonIcone("bouton-deplacer", "deplacer", "Déplacer");
  deplacement.setAttribute("aria-expanded", "false");
  const retrait = boutonIcone("bouton-poubelle", "poubelle", "Retirer");
  retrait.addEventListener("click", function () { montrerConfirmation(true); });
  const icones = document.createElement("span");
  icones.className = "article-icones";
  icones.append(modification, deplacement, retrait);
  actions.append(bouton, icones);
  ligne.appendChild(actions);

  // Le choix du meuble d'arrivée : les autres meubles, et « Annuler »
  const choix = document.createElement("div");
  choix.className = "choix-meuble";
  choix.setAttribute("role", "group");
  choix.setAttribute("aria-label", "Déplacer « " + article.nom + " » vers");
  choix.hidden = true;
  choix.innerHTML = '<span class="choix-titre" aria-hidden="true">Vers :</span>';
  Object.keys(meubles).forEach(function (cle) {
    if (meubles[cle].articles.indexOf(article) !== -1) return;
    const vers = document.createElement("button");
    vers.type = "button";
    vers.className = "bouton-meuble";
    vers.innerHTML = '<svg aria-hidden="true"><use href="#ic-' + cle + '" /></svg><span></span>';
    vers.querySelector("span").textContent = meubles[cle].nom;
    vers.addEventListener("click", function () { deplacer(article, cle); });
    choix.appendChild(vers);
  });
  const renoncer = document.createElement("button");
  renoncer.type = "button";
  renoncer.className = "bouton-retirer";
  renoncer.textContent = "Annuler";
  choix.appendChild(renoncer);
  ligne.appendChild(choix);

  function montrerChoix(ouvert) {
    choix.hidden = !ouvert;
    deplacement.setAttribute("aria-expanded", ouvert ? "true" : "false");
    (ouvert ? choix.querySelector(".bouton-meuble") : deplacement).focus();
  }
  deplacement.addEventListener("click", function () { montrerChoix(choix.hidden); });
  renoncer.addEventListener("click", function () { montrerChoix(false); });

  // La confirmation avant de retirer (piste A, choisie par Pauline le 20 octobre 2026) : la ligne
  // d'actions laisse place à la question, « Retirer » ou « Garder » ; le focus va à « Garder »
  const confirmation = document.createElement("div");
  confirmation.className = "confirmation-retrait";
  confirmation.setAttribute("role", "group");
  confirmation.setAttribute("aria-label", "Retirer « " + article.nom + " » ?");
  confirmation.hidden = true;
  confirmation.innerHTML = '<span class="confirmation-texte">Retirer cet article ?</span>'
    + '<span class="confirmation-boutons"><button class="bouton-confirmer" type="button">Retirer</button>'
    + '<button class="bouton-garder" type="button">Garder</button></span>';
  confirmation.querySelector(".bouton-confirmer").addEventListener("click", function () { retirer(article); });
  confirmation.querySelector(".bouton-garder").addEventListener("click", function () { montrerConfirmation(false); });
  ligne.appendChild(confirmation);

  function montrerConfirmation(ouvert) {
    confirmation.hidden = !ouvert;
    actions.hidden = ouvert;
    if (ouvert) {
      choix.hidden = true;
      deplacement.setAttribute("aria-expanded", "false");
    }
    (ouvert ? confirmation.querySelector(".bouton-garder") : retrait).focus();
  }
  if (enSelection) actions.inert = true;
  return ligne;
}

// « Toutes les envies » (L1-07, 24 décembre 2026) : le même panneau, tous meubles confondus, avec la
// recherche à la place du bouton rose
const TOUTES = "toutes";
const recherche = document.getElementById("recherche");
const champRecherche = document.getElementById("recherche-texte");
const triRecherche = document.getElementById("recherche-tri");
const filtres = document.getElementById("filtres");
let meubleCherche = "";  // vide : tous les meubles

// Du plus récent au plus ancien : l'identifiant d'un article ajouté porte sa date ; dans un meuble, le
// dernier rangé est en tête
function toutesLesEnvies() {
  const date = function (a) { return Number((/^ajout-(\d+)/.exec(a.id) || [])[1]) || 0; };
  return Object.keys(meubles).reduce(function (tout, cle) { return tout.concat(meubles[cle].articles); }, [])
    .sort(function (a, b) { return date(b) - date(a); });
}

// Dans « Toutes les envies », la fiche dit où l'article est rangé, sauf quand un meuble est déjà choisi
function ficheAffichee(article) {
  const ligne = fiche(article);
  if (meubleOuvert === TOUTES && !meubleCherche) {
    const ou = document.createElement("span");
    ou.className = "precision";
    ou.textContent = "Dans " + meubles[meubleDe(article)].nom.toLowerCase();
    ligne.querySelector(".article-ligne").appendChild(ou);
  }
  return ligne;
}

function articlesAffiches() {
  if (meubleOuvert !== TOUTES) return meubles[meubleOuvert].articles;
  const trouves = toutesLesEnvies().filter(function (a) {
    return (!meubleCherche || meubleDe(a) === meubleCherche)
      && TinyRecherche.correspond([a.nom, a.marque, boutique(a), a.precision], champRecherche.value);
  });
  return TinyRecherche.trier(trouves, triRecherche.value);
}

function remplirPanneau(cle) {
  const partout = cle === TOUTES;
  recherche.hidden = !partout;
  panneau.classList.toggle("toutes", partout);
  if (partout) { remplirRecherche(); return; }
  document.getElementById("vide-titre").textContent = "Rien ici pour l’instant";
  const meuble = meubles[cle];
  document.getElementById("panneau-icone").setAttribute("href", "#ic-" + cle);
  document.getElementById("panneau-titre").textContent = meuble.nom;
  document.getElementById("panneau-compte").textContent = libelleNombre(meuble.articles.length);
  // « Sélectionner » n'a de sens qu'à partir de deux articles ; la poubelle d'une fiche suffit pour un seul
  if (enSelection && meuble.articles.length === 0) quitterSelection(false);
  boutonSelectionner.hidden = !enSelection && meuble.articles.length < 2;
  document.querySelector(".ajout").hidden = enSelection;

  liste.innerHTML = "";
  meuble.articles.forEach(function (article) { liste.appendChild(fiche(article)); });

  const estVide = meuble.articles.length === 0;
  liste.hidden = estVide;
  vide.hidden = !estVide;
  const note = document.getElementById("panneau-note");
  note.hidden = estVide || meuble.articles.every(function (a) { return a.lien; });
  if (enEssai) note.textContent = "Les exemples laisseront la place à ton premier article.";
  document.getElementById("vide-texte").textContent = meuble.vide;
}

function remplirRecherche() {
  const articles = articlesAffiches();
  document.getElementById("panneau-icone").setAttribute("href", "#ic-loupe");
  document.getElementById("panneau-titre").textContent = "Toutes les envies";
  document.getElementById("panneau-compte").textContent = libelleNombre(articles.length);
  boutonSelectionner.hidden = true;
  document.querySelector(".ajout").hidden = true;
  filtres.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.filtre === meubleCherche ? "true" : "false"); });
  liste.innerHTML = "";
  articles.forEach(function (article) { liste.appendChild(ficheAffichee(article)); });
  liste.hidden = articles.length === 0;
  vide.hidden = articles.length > 0;
  document.getElementById("panneau-note").hidden = true;
  const demande = champRecherche.value.trim();
  document.getElementById("vide-titre").textContent = demande ? "Rien pour «\u00A0" + demande + "\u00A0»" : "Rien ici pour l’instant";
  document.getElementById("vide-texte").textContent = demande
    ? (meubleCherche ? "Essaie un autre mot ou cherche dans tous les meubles." : "Essaie un autre mot.")
    : (meubleCherche ? meubles[meubleCherche].vide : "Ta première envie ira ici.");
}

[["", "maison", "Tout"]].concat(Array.from(document.querySelectorAll(".barre-meubles [data-meuble]")).map(function (b) {
  const cle = b.dataset.meuble;
  // « Bibliothèque » ne tient pas à six sur une ligne, comme dans l'ajout sur iPhone
  return [cle, cle, cle === "bibliotheque" ? "Livres" : b.querySelector(".nom").textContent];
})).forEach(function (f) {
  const b = document.createElement("button");
  b.type = "button";
  b.dataset.filtre = f[0];
  b.innerHTML = '<span class="tuile"><svg aria-hidden="true"><use href="#ic-' + f[1] + '" /></svg></span><span></span>';
  b.lastChild.textContent = f[2];
  b.addEventListener("click", function () { meubleCherche = f[0]; remplirRecherche(); });
  filtres.appendChild(b);
});
let minuterieRecherche = null;
champRecherche.addEventListener("input", function () {
  remplirRecherche();
  // Le résultat est dit aux lecteurs d'écran une fois la frappe finie
  clearTimeout(minuterieRecherche);
  minuterieRecherche = setTimeout(function () { annonce.textContent = document.getElementById("panneau-compte").textContent; }, 700);
});
// Entrée range le clavier du téléphone et laisse voir les résultats
champRecherche.addEventListener("keydown", function (evenement) { if (evenement.key === "Enter") champRecherche.blur(); });
triRecherche.addEventListener("change", remplirRecherche);

document.getElementById("bouton-recherche").addEventListener("click", function () {
  meubleCherche = "";
  champRecherche.value = "";
  triRecherche.value = "recent";
  ouvrir(TOUTES);
  // Sur un écran tactile, le clavier attend qu'on touche le champ, comme dans la fenêtre d'un article
  if (!window.matchMedia("(pointer: coarse)").matches) champRecherche.focus();
});

// La boutique, annoncée
const fenetreBoutique = document.getElementById("boutique");
document.getElementById("bouton-boutique").addEventListener("click", function () {
  fenetreBoutique.showModal();
  document.getElementById("vitrine-titre").focus();
});
document.getElementById("fermer-boutique").addEventListener("click", function () { fenetreBoutique.close(); });
fenetreBoutique.addEventListener("click", function (evenement) {
  if (evenement.target !== fenetreBoutique) return;
  const cadre = fenetreBoutique.getBoundingClientRect();
  if (evenement.clientX < cadre.left || evenement.clientX > cadre.right ||
      evenement.clientY < cadre.top || evenement.clientY > cadre.bottom) fenetreBoutique.close();
});

function ouvrir(cle) {
  meubleOuvert = cle;
  quitterSelection(false);
  remplirPanneau(cle);
  panneau.showModal();
  // Le focus va au titre du meuble, pas à la croix : sur téléphone, la croix s'affichait entourée
  // de pointillés dès l'ouverture (retour de Pauline, 19 octobre 2026). Au clavier, Tab y mène.
  document.getElementById("panneau-titre").focus();
}

// Survoler une case de la barre, ou un meuble de la liste, soulève le meuble dans la pièce (19 octobre 2026)
document.querySelectorAll(".barre-meubles [data-meuble], .liste-meubles [data-meuble]").forEach(function (bouton) {
  const meubleDansLaPiece = document.querySelector('.meuble[data-meuble="' + bouton.dataset.meuble + '"]');
  ["mouseenter", "focus"].forEach(function (type) {
    bouton.addEventListener(type, function () { meubleDansLaPiece.classList.add("survole"); });
  });
  ["mouseleave", "blur"].forEach(function (type) {
    bouton.addEventListener(type, function () { meubleDansLaPiece.classList.remove("survole"); });
  });
});

// Un clic, ou Entrée et Espace au clavier, ouvre le meuble
document.querySelectorAll("[data-meuble]").forEach(function (element) {
  element.addEventListener("click", function () { ouvrir(element.dataset.meuble); });
  if (element.tagName.toLowerCase() === "g") {
    element.addEventListener("keydown", function (evenement) {
      if (evenement.key === "Enter" || evenement.key === " ") {
        evenement.preventDefault();
        ouvrir(element.dataset.meuble);
      }
    });
  }
});

// Fermer : le bouton, la touche Échap (gérée par le navigateur) ou un clic à côté du panneau
document.getElementById("fermer").addEventListener("click", function () { panneau.close(); });
panneau.addEventListener("click", function (evenement) {
  // Seul un clic sur le fond lui-même compte : un clic lancé au clavier (Entrée, Espace) arrive en
  // (0, 0) et passerait pour un clic à côté (corrigé le 19 octobre 2026)
  if (evenement.target !== panneau) return;
  const cadre = panneau.getBoundingClientRect();
  const dehors = evenement.clientX < cadre.left || evenement.clientX > cadre.right ||
                 evenement.clientY < cadre.top || evenement.clientY > cadre.bottom;
  if (dehors) panneau.close();
});

const surTelephone = window.matchMedia("(max-width: 600px)");

afficherCompteurs();

// Le moment de la journée, d'après l'heure de l'utilisateur : le jour de 7 h à 18 h, le soir de
// 18 h à 21 h et à l'aube, de 6 h à 7 h, la nuit le reste du temps. La fenêtre et l'ambiance de la
// pièce suivent (style.css). Pour essayer un moment : ?moment=jour, soir ou nuit dans l'adresse.
const momentForce = new URLSearchParams(location.search).get("moment");

function momentDuJour(heure) {
  if (heure >= 7 && heure < 18) return "jour";
  if ((heure >= 18 && heure < 21) || heure === 6) return "soir";
  return "nuit";
}

function appliquerMoment() {
  const moment = ["jour", "soir", "nuit"].includes(momentForce) ? momentForce : momentDuJour(new Date().getHours());
  document.documentElement.dataset.moment = moment;
}

appliquerMoment();
setInterval(appliquerMoment, 60000);

// La fenêtre d'un article (issue n° 5, 20 octobre 2026) : le formulaire sort du panneau pour servir à
// trois portes d'entrée. « Ajouter un article » dans un meuble l'ouvre avec ce meuble déjà choisi ;
// « Modifier » sur une fiche l'ouvre rempli ; le bouton « + » l'ouvre vide, et l'on choisit le meuble.
// (Le formulaire d'ajout date de l'issue n° 2, le choix « Ranger dans » du 19 octobre 2026.)
const boutonAjouter = document.getElementById("ajouter");
const boutonPlus = document.getElementById("bouton-plus");
const fenetre = document.getElementById("fenetre");
const formulaire = document.getElementById("formulaire-ajout");
const boutonValider = document.getElementById("valider");
const annonce = document.getElementById("annonce");
const CHAMPS = {
  lien: document.getElementById("champ-lien"),
  nom: document.getElementById("champ-nom"),
  marque: document.getElementById("champ-marque"),
  prix: document.getElementById("champ-prix"),
  photo: document.getElementById("champ-photo"),
  meuble: document.getElementById("champ-meuble")
};
CHAMPS.meuble.add(new Option("Choisis un meuble", ""));
Object.keys(meubles).forEach(function (cle) { CHAMPS.meuble.add(new Option(meubles[cle].nom, cle)); });
let articleModifie = null;  // l'article en cours de modification, ou null pour un nouvel article

function adresseWeb(texte) {
  try {
    const url = new URL(texte);
    return url.protocol === "https:" || url.protocol === "http:";
  } catch (e) {
    return false;
  }
}

function montrerErreur(cle, message) {
  const champ = CHAMPS[cle];
  const erreur = document.getElementById("erreur-" + cle);
  champ.setAttribute("aria-invalid", message ? "true" : "false");
  erreur.textContent = message || "";
  erreur.hidden = !message;
}

// Un prix tapé en chiffres seuls prend le symbole de l'euro : « 29,9 » devient « 29,90 € », « 29 » devient « 29 € »
function prixAffiche(texte) {
  const propre = texte.trim();
  if (!/^\d+([.,]\d{1,2})?$/.test(propre)) return propre;
  const [euros, centimes] = propre.replace(".", ",").split(",");
  return centimes ? euros + "," + centimes.padEnd(2, "0") + " €" : euros + " €";
}

// Ouvre la fenêtre : vide pour un nouvel article (le meuble éventuellement déjà choisi), ou remplie
// avec les informations de l'article à modifier
function ouvrirFenetre(article, cleMeuble) {
  articleModifie = article || null;
  promoLue = null;
  formulaire.reset();
  cacherPrix(false);
  montrerPhotos([]);
  ["lien", "nom", "photo", "meuble"].forEach(function (cle) { montrerErreur(cle, ""); });
  document.getElementById("ajout-titre").textContent = article ? "Modifier l'article" : "Nouvel article";
  boutonValider.textContent = article ? "Enregistrer" : "Ranger l'article";
  if (article) {
    CHAMPS.lien.value = article.lien || "";
    CHAMPS.nom.value = article.nom || "";
    CHAMPS.marque.value = article.marque || "";
    CHAMPS.prix.value = article.prix || "";
    CHAMPS.photo.value = article.image || "";
    CHAMPS.meuble.value = meubleDe(article);
  } else {
    CHAMPS.meuble.value = cleMeuble || "";
  }
  fenetre.showModal();
  // Sur un écran tactile, le clavier ne s'ouvre qu'au toucher d'un champ : le focus va au titre de la
  // fenêtre, pas au champ du lien (retour de Pauline sur iPhone, 21 octobre 2026). À la souris, le
  // curseur attend dans le champ du lien, prêt pour le collage
  if (window.matchMedia("(pointer: coarse)").matches) document.getElementById("ajout-titre").focus();
  else CHAMPS.lien.focus();
}

// Après un enregistrement, le focus va à la fiche concernée, pour le clavier et les lecteurs d'écran.
// Au doigt, il va au titre du panneau, qui n'a pas de cadre : le cadre en pointillés rose apparaissait
// sur la fiche à peine rangée (essai de Pauline sur iPhone, 19 novembre 2026)
function rendreFocus(element) {
  if (window.matchMedia("(pointer: coarse)").matches) document.getElementById("panneau-titre").focus({ preventScroll: true });
  else if (element) element.focus();
}

// Le remplissage automatique (issues n° 9 et 10, contrat docs/api.md) : un lien collé est lu par la
// fonction /api/produit, qui rend la fiche du produit ; seuls les champs encore vides se remplissent,
// et tout reste modifiable. Si le site refuse la lecture, un message invite à remplir à la main
const etatLecture = document.getElementById("etat-lecture");
let lectureEnCours = null;
let dernierLu = "";
let minuterieLien = null;
// Le prix barré lu sur la page (23 novembre 2026) : il n'a pas de champ, il suit le prix lu, et part si
// le prix est changé à la main, la remise n'étant alors plus sûre
let promoLue = null;

// Le prix et les photos lus sur la page (Pauline, 23 novembre 2026) : le prix lu se garde sans champ, le
// champ revient quand la page n'en donne pas ; les photos se choisissent dans une rangée sous le lien, et
// le champ de l'adresse de la photo se cache tant qu'elle est là
const champPhotos = document.getElementById("champ-photos");
const vignettes = document.getElementById("vignettes");
const blocAdressePhoto = document.getElementById("bloc-adresse-photo");
const blocPrix = document.getElementById("bloc-prix");
const champsDuo = document.getElementById("champs-duo");

function cacherPrix(cache) {
  blocPrix.hidden = cache;
  champsDuo.classList.toggle("seul", cache);
}

function montrerPhotos(photos) {
  vignettes.textContent = "";
  const avecRangee = photos.length >= 2;
  champPhotos.hidden = !avecRangee;
  blocAdressePhoto.hidden = avecRangee;
  if (!avecRangee) return;
  if (photos.indexOf(CHAMPS.photo.value) === -1) CHAMPS.photo.value = photos[0];
  photos.forEach(function (adresse, rang) {
    const bouton = document.createElement("button");
    bouton.type = "button";
    bouton.className = "vignette-photo";
    bouton.setAttribute("role", "radio");
    bouton.setAttribute("aria-label", "Photo " + (rang + 1) + " sur " + photos.length);
    bouton.setAttribute("aria-checked", String(adresse === CHAMPS.photo.value));
    const img = document.createElement("img");
    img.alt = "";
    img.src = adresse;
    // Une photo qui ne s'affiche pas quitte la rangée, sauf la choisie
    img.addEventListener("error", function () { if (bouton.getAttribute("aria-checked") !== "true") bouton.remove(); });
    bouton.appendChild(img);
    bouton.addEventListener("click", function () {
      CHAMPS.photo.value = adresse;
      vignettes.querySelectorAll(".vignette-photo").forEach(function (b) { b.setAttribute("aria-checked", String(b === bouton)); });
    });
    vignettes.appendChild(bouton);
  });
}

function montrerLecture(texte, enCours) {
  etatLecture.textContent = texte || "";
  etatLecture.hidden = !texte;
  etatLecture.classList.toggle("en-cours", Boolean(enCours));
}

function remplirAvec(fiche) {
  [["nom", "nom"], ["marque", "marque"], ["prix", "prix"], ["photo", "image"]].forEach(function (paire) {
    const valeur = fiche[paire[1]];
    if (typeof valeur === "string" && valeur && !CHAMPS[paire[0]].value.trim()) CHAMPS[paire[0]].value = valeur;
  });
  if (fiche.meuble && meubles[fiche.meuble] && !CHAMPS.meuble.value) CHAMPS.meuble.value = fiche.meuble;
  if (typeof fiche.prix === "string" && fiche.prix) {
    if (blocPrix.hidden || CHAMPS.prix.value.trim() === fiche.prix) { CHAMPS.prix.value = fiche.prix; cacherPrix(true); }
  } else if (blocPrix.hidden) {
    CHAMPS.prix.value = "";
    cacherPrix(false);
  }
  const photos = Array.isArray(fiche.photos)
    ? fiche.photos.filter(function (u) { return typeof u === "string" && u.length <= 2048 && adresseWeb(u); }).slice(0, 8)
    : [];
  if (blocAdressePhoto.hidden && typeof fiche.image === "string" && fiche.image) CHAMPS.photo.value = fiche.image;
  montrerPhotos(photos);
  promoLue = typeof fiche.prixBarre === "string" && fiche.prixBarre && typeof fiche.prix === "string" && fiche.prix
    ? { prix: fiche.prix, prixBarre: fiche.prixBarre, remise: typeof fiche.remise === "string" ? fiche.remise : "" }
    : null;
}

// Les réseaux sociaux ne se rangent pas (Pauline, 24 décembre 2026) ; une publication déjà là se modifie toujours
function pasUnArticle(lien) {
  const reseau = articleModifie && articleModifie.lien === lien ? "" : window.TinyMoteur.nomDuReseau(lien);
  return reseau ? "C’est une publication " + reseau + ", pas un article. Colle plutôt la page de la boutique." : "";
}

async function lireLien() {
  const lien = CHAMPS.lien.value.trim();
  if (articleModifie || !adresseWeb(lien) || lien === dernierLu || location.protocol === "file:") return;
  dernierLu = lien;
  if (lectureEnCours) lectureEnCours.abort();
  montrerErreur("lien", pasUnArticle(lien));
  if (pasUnArticle(lien)) { lectureEnCours = null; montrerLecture(""); return; }
  const controle = new AbortController();
  lectureEnCours = controle;
  montrerLecture("Recherche des informations du produit…", true);
  try {
    const r = await fetch("/api/produit?lien=" + encodeURIComponent(lien), { signal: controle.signal });
    const corps = await r.json();
    if (controle !== lectureEnCours) return;
    if (r.ok) {
      remplirAvec(corps);
      montrerLecture(corps.complet ? "Informations trouvées : vérifie-les avant de ranger l'article." : "Une partie des informations est trouvée : complète le reste.", false);
    } else {
      montrerLecture(corps.message || "Ce site ne se laisse pas lire. Remplis l'article à la main.", false);
    }
  } catch (e) {
    if (e.name !== "AbortError" && controle === lectureEnCours) montrerLecture("La recherche n'a pas abouti. Remplis l'article à la main.", false);
  } finally {
    if (controle === lectureEnCours) lectureEnCours = null;
  }
}

CHAMPS.lien.addEventListener("input", function () {
  montrerErreur("lien", "");
  clearTimeout(minuterieLien);
  minuterieLien = setTimeout(lireLien, 500);
});
CHAMPS.lien.addEventListener("change", function () {
  clearTimeout(minuterieLien);
  lireLien();
});
fenetre.addEventListener("close", function () {
  clearTimeout(minuterieLien);
  if (lectureEnCours) lectureEnCours.abort();
  lectureEnCours = null;
  dernierLu = "";
  montrerLecture("");
});

boutonAjouter.addEventListener("click", function () { ouvrirFenetre(null, meubleOuvert); });
boutonPlus.addEventListener("click", function () { ouvrirFenetre(null, ""); });
document.getElementById("annuler").addEventListener("click", function () { fenetre.close(); });
// Un clic sur le fond, à côté de la fenêtre, la ferme aussi
fenetre.addEventListener("click", function (evenement) {
  if (evenement.target !== fenetre) return;
  const cadre = fenetre.getBoundingClientRect();
  if (evenement.clientX < cadre.left || evenement.clientX > cadre.right ||
      evenement.clientY < cadre.top || evenement.clientY > cadre.bottom) fenetre.close();
});

formulaire.addEventListener("submit", function (evenement) {
  evenement.preventDefault();
  const lien = CHAMPS.lien.value.trim();
  const nom = CHAMPS.nom.value.trim();
  const photo = CHAMPS.photo.value.trim();
  const cle = CHAMPS.meuble.value;
  // Une photo des articles de départ a une adresse locale, dans le dossier des photos : elle reste valable telle quelle
  const photoInchangee = articleModifie && photo === articleModifie.image;
  const erreurs = {
    lien: !lien ? "Colle le lien de la page du produit." : (!adresseWeb(lien) ? "Ce lien ne fonctionne pas : il doit commencer par https://" : pasUnArticle(lien)),
    nom: !nom ? "Donne un nom à ton article." : "",
    meuble: !cle ? "Choisis le meuble où le ranger." : "",
    photo: photo && !photoInchangee && !adresseWeb(photo) ? "Cette adresse ne fonctionne pas : elle doit commencer par https://" : ""
  };
  Object.keys(erreurs).forEach(function (champ) { montrerErreur(champ, erreurs[champ]); });
  const premiere = ["lien", "nom", "meuble", "photo"].find(function (champ) { return erreurs[champ]; });
  if (premiere) {
    CHAMPS[premiere].focus();
    return;
  }
  const infos = { lien: lien, nom: nom, marque: CHAMPS.marque.value.trim(), prix: prixAffiche(CHAMPS.prix.value), image: photo };
  if (promoLue && infos.prix === promoLue.prix) {
    infos.prixBarre = promoLue.prixBarre;
    if (promoLue.remise) infos.remise = promoLue.remise;
  }

  if (articleModifie) {
    // Modifier : la fiche est mise à jour à sa place ; si le meuble change, l'article s'y déplace
    const article = articleModifie;
    const depart = meubleDe(article);
    // Un prix changé à la main fait partir le prix barré et la remise
    if (infos.prix !== article.prix) { delete article.prixBarre; delete article.remise; }
    if (article.image !== photo) {
      // Une nouvelle photo est relue selon les règles de mise en forme
      delete article.fond; delete article.cadre; delete article.plein; delete article.analyse;
    }
    Object.assign(article, infos);
    // Un exemple de l'essai, une fois modifié, a un vrai lien : il est à elle et s'enregistre
    if (article.exemple) { delete article.exemple; article.id = "ajout-" + Date.now(); article.meuble = cle; }
    if (cle !== depart) {
      meubles[depart].articles.splice(meubles[depart].articles.indexOf(article), 1);
      article.meuble = cle;
      meubles[cle].articles.unshift(article);
    }
    enregistrerArticles();
    fenetre.close();
    remplirPanneau(meubleOuvert);
    afficherCompteurs();
    if (cle !== depart) {
      annonce.textContent = "« " + nom + " » est modifié et déplacé dans " + meubles[cle].nom.toLowerCase() + ".";
      rendreFocus(liste.querySelector(".article-texte") || boutonAjouter);
    } else {
      annonce.textContent = "« " + nom + " » est modifié.";
      const rang = articlesAffiches().indexOf(article);
      // Le nouveau nom peut ne plus répondre à la recherche
      rendreFocus(liste.querySelectorAll(".bouton-modifier")[rang] || liste.querySelector(".article-texte") || champRecherche);
    }
    return;
  }

  // Ranger un nouvel article : il se range en tête du meuble choisi, et le panneau de ce meuble s'ouvre
  const article = Object.assign({ id: "ajout-" + Date.now(), ajoute: true, meuble: cle }, infos);
  meubles[cle].articles.unshift(article);
  enregistrerArticles();
  fenetre.close();
  meubleOuvert = cle;
  remplirPanneau(cle);
  afficherCompteurs();
  if (!panneau.open) panneau.showModal();
  annonce.textContent = "« " + nom + " » est rangé dans " + meubles[cle].nom.toLowerCase() + ".";
  rendreFocus(liste.querySelector(".article-texte"));
});

// Sortir un article de son meuble : le panneau se redessine, et le focus va à l'article qui prend
// sa place, ou au bouton d'ajout s'il n'y en a plus
function sortir(article) {
  const cle = meubleDe(article);
  const rang = articlesAffiches().indexOf(article);
  meubles[cle].articles.splice(meubles[cle].articles.indexOf(article), 1);
  remplirPanneau(meubleOuvert);
  afficherCompteurs();
  const suivants = liste.querySelectorAll(".article-texte");
  const suivant = suivants[Math.min(rang, suivants.length - 1)];
  if (suivant) suivant.focus();
  // Au doigt, le champ de recherche ouvrirait le clavier : le focus va au titre
  else if (meubleOuvert === TOUTES) rendreFocus(champRecherche);
  else boutonAjouter.focus();
}

// Retirer un article, ajouté ou de départ : il quitte le meuble, et ne revient pas au rechargement
function retirer(article) {
  delete achats[article.id];
  enregistrerAchats(achats);
  sortir(article);
  enregistrerArticles();
  annonce.textContent = "« " + article.nom + " » est retiré.";
}

// ---------- Retirer plusieurs articles d'un coup (choix de Pauline, 20 novembre 2026) ----------
// « Sélectionner », dans l'en-tête du meuble : chaque fiche prend une case, la barre qui remplace le
// bouton rose dit « Retirer 2 articles », puis demande confirmation, comme pour un seul article (le focus
// va à « Garder »). Le meuble garde sa place, seules les fiches se resserrent (21 novembre 2026)
const barreSelection = document.getElementById("barre-selection");
const actionsSelection = document.getElementById("selection-actions");
const confirmationSelection = document.getElementById("selection-confirmation");
const boutonTout = document.getElementById("tout-selectionner");
const boutonRetirerSelection = document.getElementById("retirer-selection");
const boutonDeplacerSelection = document.getElementById("deplacer-selection");
const versSelection = document.getElementById("selection-vers");

function nombreArticles(n) { return n + (n > 1 ? " articles" : " article"); }

function majSelection() {
  const meuble = meubles[meubleOuvert];
  const n = selection.size;
  boutonRetirerSelection.disabled = boutonDeplacerSelection.disabled = n === 0;
  const toutes = meuble && n === meuble.articles.length;
  boutonTout.textContent = toutes ? "Aucun" : "Tout";
  boutonTout.setAttribute("aria-label", toutes ? "Tout désélectionner" : "Tout sélectionner");
  // Le compte prend la place du nombre d'articles, comme sur l'iPhone
  document.getElementById("panneau-compte").textContent = n ? n + (n > 1 ? " choisis" : " choisi") : "Touche les articles";
  montrerVers(false);
}

// Les autres meubles, sous « Déplacer » (24 décembre 2026)
function montrerVers(ouvert) {
  versSelection.hidden = !ouvert;
  boutonDeplacerSelection.setAttribute("aria-expanded", ouvert ? "true" : "false");
  if (!ouvert) return;
  versSelection.textContent = "";
  // Dans l'ordre de la barre du bas
  Array.from(document.querySelectorAll(".barre-meubles [data-meuble]")).map(function (b) { return b.dataset.meuble; }).forEach(function (cle) {
    if (cle === meubleOuvert) return;
    const vers = document.createElement("button");
    vers.type = "button";
    vers.className = "bouton-meuble";
    vers.innerHTML = '<svg aria-hidden="true"><use href="#ic-' + cle + '" /></svg><span></span>';
    vers.querySelector("span").textContent = meubles[cle].nom;
    vers.addEventListener("click", function () { deplacerSelection(cle); });
    versSelection.appendChild(vers);
  });
  versSelection.firstChild.focus();
}

// Les articles choisis se rangent en tête du meuble d'arrivée, dans leur ordre
function deplacerSelection(cle) {
  const depart = meubles[meubleOuvert];
  const lot = depart.articles.filter(function (a) { return selection.has(a); });
  depart.articles = depart.articles.filter(function (a) { return !selection.has(a); });
  lot.forEach(function (a) { a.meuble = cle; });
  meubles[cle].articles.unshift.apply(meubles[cle].articles, lot);
  quitterSelection(false);
  remplirPanneau(meubleOuvert);
  afficherCompteurs();
  enregistrerArticles();
  annonce.textContent = nombreArticles(lot.length) + (lot.length > 1 ? " déplacés dans " : " déplacé dans ") + meubles[cle].nom.toLowerCase() + ".";
  rendreFocus(liste.querySelector(".article-texte") || boutonAjouter);
}

function entrerSelection() {
  enSelection = true;
  selection.clear();
  // Le bouton garde la largeur de « Sélectionner » : le titre ne se replie pas autrement. Le meuble garde
  // sa hauteur, mesurée avant que les fiches se resserrent : le panneau ne descend pas
  boutonSelectionner.style.minWidth = boutonSelectionner.offsetWidth + "px";
  panneau.style.minHeight = panneau.offsetHeight + "px";
  panneau.classList.add("en-selection");
  boutonSelectionner.textContent = "Annuler";
  barreSelection.hidden = false;
  montrerConfirmationSelection(false, false);
  remplirPanneau(meubleOuvert);
  majSelection();
  annonce.textContent = "Touche les articles à déplacer ou à retirer.";
  const premiere = liste.querySelector(".case-selection");
  if (premiere) premiere.focus({ preventScroll: true });
}

function quitterSelection(redessiner) {
  if (!enSelection) return;
  enSelection = false;
  selection.clear();
  panneau.classList.remove("en-selection");
  boutonSelectionner.textContent = "Sélectionner";
  boutonSelectionner.style.minWidth = "";
  panneau.style.minHeight = "";
  barreSelection.hidden = true;
  if (redessiner) remplirPanneau(meubleOuvert);
}

function montrerConfirmationSelection(ouvert, donnerFocus) {
  montrerVers(false);
  confirmationSelection.hidden = !ouvert;
  actionsSelection.hidden = ouvert;
  if (ouvert) document.getElementById("selection-question").textContent = "Retirer " + nombreArticles(selection.size) + "\u00A0?";
  if (donnerFocus !== false) (ouvert ? document.getElementById("garder-selection") : boutonRetirerSelection).focus();
}

boutonSelectionner.addEventListener("click", function () {
  if (enSelection) {
    quitterSelection(true);
    boutonSelectionner.focus();
  } else {
    entrerSelection();
  }
});
boutonTout.addEventListener("click", function () {
  const meuble = meubles[meubleOuvert];
  const tout = selection.size === meuble.articles.length;
  selection.clear();
  if (!tout) meuble.articles.forEach(function (a) { selection.add(a); });
  liste.querySelectorAll(".case-selection").forEach(function (c) {
    c.checked = !tout;
    c.closest(".article").classList.toggle("selectionnee", !tout);
  });
  majSelection();
});
boutonDeplacerSelection.addEventListener("click", function () { montrerVers(versSelection.hidden); });
// Échap ou un toucher ailleurs referme la liste des meubles, sans fermer le panneau
versSelection.addEventListener("keydown", function (e) {
  if (e.key !== "Escape") return;
  e.preventDefault(); e.stopPropagation();
  montrerVers(false); boutonDeplacerSelection.focus();
});
panneau.addEventListener("click", function (e) {
  if (!versSelection.hidden && !e.target.closest("#selection-vers, #deplacer-selection")) montrerVers(false);
});
boutonRetirerSelection.addEventListener("click", function () { if (selection.size) montrerConfirmationSelection(true); });
document.getElementById("garder-selection").addEventListener("click", function () { montrerConfirmationSelection(false); });
document.getElementById("confirmer-selection").addEventListener("click", function () {
  const meuble = meubles[meubleOuvert];
  const n = selection.size;
  for (let i = meuble.articles.length - 1; i >= 0; i--) if (selection.has(meuble.articles[i])) meuble.articles.splice(i, 1);
  selection.forEach(function (a) { delete achats[a.id]; });
  enregistrerAchats(achats);
  quitterSelection(false);
  remplirPanneau(meubleOuvert);
  afficherCompteurs();
  enregistrerArticles();
  annonce.textContent = nombreArticles(n) + (n > 1 ? " retirés." : " retiré.");
  rendreFocus(liste.querySelector(".article-texte") || boutonAjouter);
});
panneau.addEventListener("close", function () { quitterSelection(false); });

// Déplacer un article : il quitte le meuble ouvert et se range en tête du meuble choisi
function deplacer(article, cle) {
  sortir(article);
  article.meuble = cle;
  meubles[cle].articles.unshift(article);
  afficherCompteurs();
  enregistrerArticles();
  // Dans « Toutes les envies », l'article déplacé reste dans la liste
  if (meubleOuvert === TOUTES) {
    remplirPanneau(TOUTES);
    // Avec un meuble choisi, l'article déplacé quitte la liste
    rendreFocus(liste.querySelectorAll(".article-texte")[articlesAffiches().indexOf(article)] || liste.querySelector(".article-texte") || champRecherche);
  }
  annonce.textContent = "« " + article.nom + " » est déplacé dans " + meubles[cle].nom.toLowerCase() + ".";
}


// ---------- La navigation sur téléphone (issue n° 7, 21 octobre 2026) ----------
// Mise au point avec Pauline dans planches/navigation.html.

// Le store de la boutique : une toile rayée en pente, tendue sous une barre de bois, qui finit en
// festons, un par rayure ; un pli d'ombre sous la barre, un reflet au milieu
function dessinerStore() {
  const L = 340, N = 10, haut = 12, bas = 52, retrait = 16, creux = 14;
  const couleurs = ["var(--rose)", "#FFF6EA"];
  let rayures = "", festons = "", ombres = "";
  for (let i = 0; i < N; i++) {
    const h0 = retrait + i * (L - 2 * retrait) / N, h1 = retrait + (i + 1) * (L - 2 * retrait) / N;
    const b0 = i * L / N, b1 = (i + 1) * L / N, c = couleurs[i % 2];
    rayures += '<polygon points="' + h0 + "," + haut + " " + h1 + "," + haut + " " + b1 + "," + bas + " " + b0 + "," + bas + '" fill="' + c + '" />';
    const feston = "M" + b0 + " " + bas + " L" + b1 + " " + bas + " Q" + (b0 + b1) / 2 + " " + (bas + 2 * creux) + " " + b0 + " " + bas + " Z";
    ombres += '<path d="' + feston + '" transform="translate(0 4)" fill="rgba(74, 51, 40, 0.18)" />';
    festons += '<path d="' + feston + '" fill="' + c + '" stroke="var(--brun)" stroke-width="2.5" stroke-linejoin="round" />';
  }
  const toile = retrait + "," + haut + " " + (L - retrait) + "," + haut + " " + L + "," + bas + " 0," + bas;
  document.getElementById("store").innerHTML = '<svg viewBox="-4 0 348 ' + (bas + creux + 10) + '">'
    + '<defs><linearGradient id="pli" x1="0" y1="' + haut + '" x2="0" y2="' + bas + '" gradientUnits="userSpaceOnUse">'
    + '<stop offset="0" stop-color="#4A3328" stop-opacity="0.32" /><stop offset="0.3" stop-color="#4A3328" stop-opacity="0" />'
    + '<stop offset="0.62" stop-color="#FFFFFF" stop-opacity="0.22" /><stop offset="0.8" stop-color="#FFFFFF" stop-opacity="0" />'
    + '<stop offset="1" stop-color="#4A3328" stop-opacity="0.12" /></linearGradient></defs>'
    + ombres + festons + rayures
    + '<polygon points="' + toile + '" fill="url(#pli)" />'
    + '<polygon points="' + toile + '" fill="none" stroke="var(--brun)" stroke-width="2.5" stroke-linejoin="round" />'
    + '<rect x="6" y="5" width="328" height="10" rx="5" fill="#7A5134" stroke="var(--brun)" stroke-width="2.5" />'
    + '<rect x="14" y="7.5" width="300" height="2.5" rx="1.25" fill="#FFFFFF" opacity="0.25" />'
    + '<circle cx="6" cy="10" r="6" fill="#7A5134" stroke="var(--brun)" stroke-width="2.5" />'
    + '<circle cx="334" cy="10" r="6" fill="#7A5134" stroke="var(--brun)" stroke-width="2.5" /></svg>';
}
dessinerStore();

// La porte d'entrée : à la première ouverture sur téléphone. En venant de la vitrine (?essai), elle s'ouvre toute
// seule : la vitrine a déjà dit ce que ses textes et son bouton disent
const CLE_PORTE = "tiny-studio-porte-vue";
const porte = document.getElementById("porte");
const racine = document.documentElement;

function porteDejaVue() {
  try { return localStorage.getItem(CLE_PORTE) === "1"; } catch (erreur) { return false; }
}

function retenirPorte() {
  try { localStorage.setItem(CLE_PORTE, "1"); } catch (erreur) { /* le navigateur refuse : elle reviendra */ }
}

// La pièce de la porte : une copie de la pièce du studio, et par-dessus elle, au même repère,
// l'immeuble vu de dehors. Les meubles y attendent, cachés, la fin du glissement
function preparerPorte() {
  const cadre = document.getElementById("porte-piece");
  cadre.textContent = "";
  const piece = document.querySelector(".cadre-piece svg.studio").cloneNode(true);
  piece.removeAttribute("role");
  piece.removeAttribute("aria-label");
  piece.querySelectorAll("[tabindex], [role]").forEach(function (element) {
    element.removeAttribute("tabindex");
    element.removeAttribute("role");
  });
  const immeuble = document.getElementById("immeuble").content.querySelector(".ext").cloneNode(true);
  piece.appendChild(immeuble);
  piece.setAttribute("viewBox", immeuble.getAttribute("data-viewbox"));
  // Le décor arrive d'un bloc, les meubles l'un après l'autre, de près
  let rang = 0;
  piece.querySelectorAll(".objets > *").forEach(function (objet) {
    objet.style.transitionDelay = objet.classList.contains("meuble") ? (0.04 + 0.03 * rang++) + "s" : "0s";
  });
  cadre.appendChild(piece);
  porte.classList.remove("sortie", "ouverte", "devoile", "fondu", "meubles");
}

function ouvrirPorte() {
  if (!surTelephone.matches) return;
  racine.classList.remove("porte-directe");  // rouverte par le nom, la porte a son bouton, même au studio d'essai
  preparerPorte();
  racine.classList.add("porte-ouverte", "avant-entree", "piece-cachee", "entree", "tiroir-creme");
  porte.hidden = false;
  window.scrollTo(0, 0);
  // Le focus va à la porte elle-même, sans contour : sur le bouton « Entrer », Safari dessinait un
  // cadre en pointillés (retour de Pauline sur iPhone, 21 octobre 2026)
  porte.focus({ preventScroll: true });
}

function fermerPorte() {
  porte.hidden = true;
  document.getElementById("porte-piece").textContent = "";
  racine.classList.remove("porte-ouverte", "avant-entree", "piece-cachee", "tiroir-creme");
  setTimeout(function () { racine.classList.remove("entree"); }, 1200);
}

function entrer() {
  retenirPorte();
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    fermerPorte();
    return;
  }
  const piece = porte.querySelector(".porte-piece svg");
  const a = piece.getBoundingClientRect();
  const studio = document.querySelector(".cadre-piece svg.studio");
  const b = studio.getBoundingClientRect();
  const vs = studio.getAttribute("viewBox").split(" ").map(Number);  // la taille de la pièce, lue dans le dessin
  const vb = piece.getAttribute("viewBox").split(" ").map(Number);
  const ka = a.width / vb[2];
  piece.style.transformOrigin = "0 0";
  // 1. Les battants s'ouvrent sur l'entrée éclairée, les textes s'effacent ; la vue ne bouge pas
  // (choix de Pauline, 21 octobre 2026 : pas de zoom sur la porte). Le fond de la porte s'efface tout
  // de suite et laisse place au dégradé du studio (retour de Pauline sur iPhone, 22 octobre 2026)
  porte.classList.add("sortie", "ouverte", "fondu");
  ouvrirBattants(piece, 450);
  // 2. La porte ouverte, la façade et le toit s'effacent et dévoilent le studio
  setTimeout(function () {
    porte.classList.add("devoile");
    racine.classList.remove("porte-ouverte");
  }, 450);
  // 3. La pièce prend sa place : le viewBox de la porte est plus grand que celui de la pièce
  // on cale le coin de la pièce, et sa largeur, sur la pièce du studio
  setTimeout(function () {
    const s = (b.width / vs[2]) / ka;
    const tx = b.left - a.left - s * (vs[0] - vb[0]) * ka, ty = b.top - a.top - s * (vs[1] - vb[1]) * ka;
    piece.style.transition = "transform 0.75s cubic-bezier(0.3, 0, 0.2, 1), filter 0.5s ease";
    piece.style.transform = "translate(" + tx + "px, " + ty + "px) scale(" + s + ")";
    racine.classList.remove("avant-entree");
  }, 650);
  // 4. Les meubles arrivent pendant la fin du mouvement ; le tiroir monte (0,55 s après la pièce) et
  // prend sa couleur à ce moment-là, la barre de Safari avec lui
  setTimeout(function () { porte.classList.add("meubles"); }, 1000);
  setTimeout(function () { racine.classList.remove("tiroir-creme"); }, 1200);
  // 5. La pièce de la porte est posée exactement sur celle du studio, meubles compris : on échange
  setTimeout(fermerPorte, 1450);
}

// Les battants pivotent sur leurs gonds, vers l'intérieur. Dans la vue isométrique, un battant du pan
// de gauche (plan y = D) qui tourne d'un angle t garde ses montants verticaux, et sa largeur, qui
// suivait l'axe x, s'oriente vers l'intérieur : à l'écran, une transformation affine (a, b, 0, 1)
// autour du gond, calculée angle par angle, que l'animation enchaîne
function ouvrirBattants(piece, duree) {
  const C30 = Math.cos(Math.PI / 6), fin = 80;
  ["battant-g", "battant-d"].forEach(function (classe) {
    const gauche = classe === "battant-g";
    const etapes = [];
    for (let k = 0; k <= 8; k++) {
      const t = (fin * k / 8) * Math.PI / 180, c = Math.cos(t), s = Math.sin(t);
      const a = gauche ? c + s : c - s;
      const b = gauche ? 0.5 * (c - s - 1) / C30 : 0.5 * (c + s - 1) / C30;
      // Il passe à l'ombre en tournant
      etapes.push({ transform: "matrix(" + a + ", " + b + ", 0, 1, 0, 0)", filter: "brightness(" + (1 - 0.35 * k / 8) + ")" });
    }
    const battant = piece.querySelector("." + classe);
    if (battant) battant.animate(etapes, { duration: duree, easing: "cubic-bezier(0.4, 0, 0.3, 1)", fill: "forwards" });
  });
}

document.getElementById("porte-entrer").addEventListener("click", entrer);

// Le nom ramène à la porte d'entrée, sur téléphone
const nomApp = document.querySelector(".marque");
function brancherNomApp() {
  if (surTelephone.matches) {
    nomApp.setAttribute("role", "button");
    nomApp.tabIndex = 0;
    nomApp.setAttribute("aria-label", "Revoir l'accueil de Tiny Studio");
  } else {
    nomApp.removeAttribute("role");
    nomApp.removeAttribute("tabindex");
    nomApp.removeAttribute("aria-label");
  }
}
nomApp.addEventListener("click", ouvrirPorte);
nomApp.addEventListener("keydown", function (evenement) {
  if (surTelephone.matches && (evenement.key === "Enter" || evenement.key === " ")) {
    evenement.preventDefault();
    ouvrirPorte();
  }
});
surTelephone.addEventListener("change", brancherNomApp);
brancherNomApp();

// Un article qui arrive du favori (#ajout=… : la fiche lue sur la page ouverte, après le « # » que le
// serveur ne reçoit pas) ou d'un lien (?lien=… : le lien est collé et sa lecture lancée). La fiche
// venue de l'adresse est traitée comme une saisie : du texte dans les champs, rien d'autre
function arriverAvecUnArticle() {
  if (location.hash.indexOf("#ajout=") === 0) {
    let recue = null;
    try { recue = JSON.parse(decodeURIComponent(location.hash.slice(7))); } catch (e) { recue = null; }
    history.replaceState(null, "", location.pathname + location.search);
    if (!recue || typeof recue !== "object") return false;
    const fiche = {};
    ["lien", "nom", "marque", "prix", "prixBarre", "remise", "image", "meuble"].forEach(function (cle) {
      if (typeof recue[cle] === "string") fiche[cle] = recue[cle].trim().slice(0, 2048);
    });
    if (Array.isArray(recue.photos)) fiche.photos = recue.photos;
    if (!fiche.lien || !adresseWeb(fiche.lien)) return false;
    if (fiche.image && !adresseWeb(fiche.image)) delete fiche.image;
    // Un favori installé garde le moteur du jour de son installation : le nom est remis en forme ici, et
    // un favori plus ancien que le moteur du studio est signalé, avec le lien pour le réinstaller
    const moteur = window.TinyMoteur;
    if (moteur && typeof moteur.nomPropre === "function" && fiche.nom) fiche.nom = moteur.nomPropre(fiche.nom);
    const ancien = Boolean(moteur && moteur.VERSION && recue.v !== moteur.VERSION);
    if (fenetre.open) fenetre.close();
    ouvrirFenetre(null, meubles[fiche.meuble] ? fiche.meuble : "");
    CHAMPS.lien.value = fiche.lien;
    remplirAvec(fiche);
    dernierLu = fiche.lien;
    montrerErreur("lien", pasUnArticle(fiche.lien));
    if (pasUnArticle(fiche.lien)) return true;
    montrerLecture("Informations lues sur la page : vérifie-les avant de ranger l'article.", false);
    if (ancien) {
      etatLecture.appendChild(document.createTextNode(" Ton favori date d'une version précédente : "));
      const lienFavori = document.createElement("a");
      lienFavori.href = "favori";
      lienFavori.textContent = "réinstalle-le";
      etatLecture.appendChild(lienFavori);
      etatLecture.appendChild(document.createTextNode(" pour avoir les dernières lectures."));
    }
    return true;
  }
  const lienRecu = new URLSearchParams(location.search).get("lien");
  if (lienRecu && adresseWeb(lienRecu)) {
    history.replaceState(null, "", location.pathname + location.hash);
    if (fenetre.open) fenetre.close();
    ouvrirFenetre(null, "");
    CHAMPS.lien.value = lienRecu;
    lireLien();
    return true;
  }
  return false;
}
const arriveeAvecArticle = arriverAvecUnArticle();
window.addEventListener("hashchange", arriverAvecUnArticle);

if (surTelephone.matches && !porteDejaVue() && !arriveeAvecArticle) {
  ouvrirPorte();
  if (enEssai) { racine.classList.add("porte-directe"); setTimeout(entrer, 600); }  // sans ses étapes ni son bouton
}
