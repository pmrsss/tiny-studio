// Le moteur de Tiny Studio (issues n° 9 et 10, contrat docs/api.md, « Deux portes, un seul moteur »).
// Il prend le HTML d'une page de produit et son adresse, et rend la fiche du produit : nom, marque,
// prix, photo, catégorie et meuble. Le même fichier sert à la fonction de Cloudflare (lien collé),
// au favori (page ouverte dans le navigateur) et aux essais sur la base de liens. Il ne lit que du
// texte : pas de réseau, pas d'IA. Seule « lirePage » regarde aussi l'écran, pour les prix barrés.
(function (racine) {
  "use strict";

  // La version du moteur, À CHANGER À CHAQUE MODIFICATION : un favori installé garde le moteur du jour
  // de son installation. Il envoie sa version au studio, qui demande de le réinstaller quand elle a changé
  const VERSION = "2026-12-26.2";

  // Les catégories d'objets et leur meuble (contrat, validées par Pauline le 4 novembre 2026, complétées
  // le 19). Les mots se comparent sans accents ni majuscules, au singulier comme au pluriel, en français
  // et en anglais. Quand plusieurs mots d'un même texte répondent, le plus long l'emporte : « lampe de
  // table » est de la déco, « tapis de yoga » va au coffre ; à longueur égale, l'ordre de la liste décide.
  const CATEGORIES = [
    { cle: "papeterie", meuble: "bibliotheque", mots: ["papeterie", "carnet", "agenda", "cahier", "stylo", "feutre", "crayon", "bloc-notes", "blocs-notes", "planner", "notebook", "weeks", "pen"] },
    { cle: "livres", meuble: "bibliotheque", mots: ["livre", "roman", "bd", "bande dessinee", "manga", "beau livre", "litterature", "poesie", "essai", "book", "novel", "paperback"] },
    { cle: "autre", meuble: "coffre", mots: ["chaise", "table", "etagere", "canape", "fauteuil", "tabouret", "meuble", "parure de lit", "housse de couette", "drap", "linge de lit", "linge de maison", "serviette de bain", "literie", "ensemble de literie", "tapis de yoga", "yoga mat", "haltere", "raquette", "velo", "ballon"] },
    { cle: "chaussures", meuble: "dressing", mots: ["chaussure", "botte", "bottine", "basket", "sneaker", "sandale", "escarpin", "mocassin", "sabot", "clog", "boot", "mule", "ballerine", "derby", "chausson", "slipper", "espadrille"] },
    { cle: "sacs", meuble: "dressing", mots: ["sac", "cabas", "pochette", "besace", "sac a dos", "sac porte epaule", "bag", "tote", "tote bag", "handbag", "backpack", "clutch"] },
    { cle: "accessoires", meuble: "dressing", mots: ["bijou", "collier", "boucle d'oreille", "boucles d'oreilles", "bague", "bracelet", "montre", "ceinture", "echarpe", "foulard", "bonnet", "chapeau", "casquette", "lunette", "lunettes de soleil", "lunettes de vue", "ring", "necklace", "earring", "jewelry", "jewellery", "scarf", "sunglasses", "glasses", "belt"] },
    { cle: "maquillage", meuble: "coiffeuse", mots: ["maquillage", "rouge a levres", "baume a levres", "baume teinte", "blush", "mascara", "fond de teint", "fard", "palette", "vernis", "gloss", "eyeliner", "anticernes", "enlumineur", "lipstick", "makeup", "concealer", "highlighter"] },
    { cle: "soins-parfums", meuble: "coiffeuse", mots: ["soin", "creme", "serum", "parfum", "eau de parfum", "eau de toilette", "shampooing", "masque", "nettoyant", "huile", "lotion", "gel douche", "baume", "perfume", "fragrance", "skincare", "moisturizer"] },
    { cle: "deco", meuble: "deco", mots: ["deco", "decoration", "bougie", "vase", "cadre", "affiche", "poster", "coussin", "plaid", "miroir", "lampe", "lampe de table", "lampadaire", "luminaire", "suspension", "eclairage", "vaisselle", "bol", "plat", "plats de service", "assiette", "tasse", "mug", "candle", "mirror", "lamp", "print", "cushion", "throw"] },
    { cle: "vetements", meuble: "dressing", mots: ["vetement", "robe", "jupe", "pull", "gilet", "chemise", "t-shirt", "tshirt", "top", "jean", "pantalon", "manteau", "veste", "blouson", "legging", "brassiere", "soutien-gorge", "chaussette", "short", "sweat", "hoodie", "cardigan", "blouse", "combinaison", "maillot", "lingerie", "dress", "skirt", "sweater", "shirt", "trousers", "pants", "jacket", "coat", "sock", "bra"] }
  ];

  // Les sites multimarques : leur nom n'est jamais la marque d'un produit (contrat, « La marque, pas le site »)
  const PLATEFORMES = ["vinted", "asos", "zalando", "laredoute", "veepee", "placedestendances", "galerieslafayette",
    "amazon", "joybuy", "printemps", "courir", "thecoolrepublic", "sephora", "fnac", "cultura", "bonmarche",
    "lebonbon", "etsy", "leboncoin", "smallable", "24s", "mytheresa", "farfetch", "ssense", "net-a-porter",
    // Ajoutées avec le corpus par segments (L1-05, 23 décembre 2026)
    "auchan", "cdiscount", "easypara", "atida", "nocibe", "marionnaud", "notino", "madeindesign", "decathlon", "rakuten", "ebay",
    "backmarket", "vestiairecollective", "manomano", "funbooker", "wecandoo", "tiqets", "getyourguide", "fnacspectacles", "airbnb", "leroymerlin"];

  // Les sites qui vendent des expériences : une séance, un billet, un atelier. Leurs mots (« soin », « book
  // online ») trompent la recherche de catégorie, et rien de ce qu'ils vendent n'est un objet
  const EXPERIENCES = ["smartbox", "wonderbox", "funbooker", "wecandoo", "tiqets", "getyourguide", "fnacspectacles",
    "ticketmaster", "billetreduc", "feverup", "treatwell", "airbnb"];

  // Les réseaux sociaux : une publication n'est pas un article, le studio ne la range pas (Pauline, 24 décembre
  // 2026). Même liste que Envie.swift, dans l'application iPhone : les deux se changent ensemble
  const RESEAUX = {
    "tiktok.com": "TikTok", "instagram.com": "Instagram", "instagr.am": "Instagram", "pin.it": "Pinterest",
    "facebook.com": "Facebook", "fb.me": "Facebook", "fb.watch": "Facebook", "threads.net": "Threads", "threads.com": "Threads",
    "youtube.com": "YouTube", "youtu.be": "YouTube", "snapchat.com": "Snapchat", "x.com": "X", "twitter.com": "X"
  };

  // Les boutiques qui ont demandé à ne plus être lues (L4-05) : leur adresse sans « www. », « exemple.fr », vaut
  // aussi pour « m.exemple.fr ». Leur envie garde le lien et se remplit à la main. Le service du site suit cette
  // liste dès sa mise en ligne ; l'iPhone et l'extension l'embarquent avec leur version suivante
  const RETIREES = [];

  // Les paramètres d'une adresse qui désignent une variante (couleur, modèle) : deux couleurs d'un même
  // sac sont deux envies, le lien canonique les garde. Les autres ne servent pas à reconnaître l'article
  // quand la boutique déclare elle-même son adresse
  const PARAMETRES_VARIANTE = ["variant", "v1", "option", "color", "colorid", "colour", "couleur", "id_c", "sku"];
  const PARAMETRES_SUIVI = ["gclid", "gclsrc", "gbraid", "wbraid", "dclid", "fbclid", "msclkid", "ttclid", "igshid",
    "igsh", "epik", "srsltid", "awc", "irclickid", "_branch_match_id", "_gl"];
  const PREFIXES_SUIVI = ["utm_", "mc_", "pk_", "at_"];

  // Les règles propres à un site, seulement quand la base de liens montre que les règles générales s'y
  // trompent. Chacune reçoit le HTML et la fiche déjà lue, et la corrige
  const REGLES_SITES = {
    // Aesop déclare « AES » comme marque (essai du favori, 19 novembre 2026)
    "aesop.fr": function (html, fiche) { fiche.marque = "Aesop"; },
    "aesop.com": function (html, fiche) { fiche.marque = "Aesop"; },
    // Zara Home déclare « zarahome » (essai de Pauline, 23 décembre 2026)
    "zarahome.com": function (html, fiche) { fiche.marque = "Zara Home"; },
    // The Masie déclare « Thm FR » comme marque (relevé du 19 novembre 2026)
    "themasie.com": function (html, fiche) { fiche.marque = "The Masie"; },
    // Amazon ne déclare ni données de produit ni balises de partage (relevés du 4 et du 19 novembre)
    "amazon.fr": function (html, fiche) {
      const titre = texteDe(capturer(html, /<span[^>]*id="productTitle"[^>]*>([\s\S]*?)<\/span>/i));
      if (titre) fiche.nom = titre;
      const ligne = texteDe(capturer(html, /<(?:div|span|a)[^>]*id="bylineInfo"[^>]*>([\s\S]*?)<\/(?:div|span|a)>/i));
      if (ligne) {
        const auteurs = ligne.match(/([^,(]+?)\s*\((?:Auteur|Author)/i);
        const marque = auteurs ? auteurs[1] : ligne.replace(/^(Visiter la boutique|Marque\s*:|Visit the|Brand:)\s*/i, "").replace(/\s*(Store|Boutique)$/i, "");
        if (marque && marque.length < 60) fiche.marque = marque.replace(/^(de|par|by)\s+/i, "").trim();
      }
      if (!fiche.prix) {
        // Quand le prix lu à voix haute est vide, il est écrit dans l'étiquette d'à côté (24 décembre 2026)
        const prix = texteDe(capturer(html, /id="corePrice[\s\S]{0,4000}?class="a-offscreen">\s*([^<\s][^<]*)</i)
          || capturer(html, /id="corePrice[\s\S]{0,6000}?id="apex-pricetopay-accessibility-label"[^>]*>\s*(\d[\d\s.,]*€)/i));
        if (prix) fiche.prix = formaterPrix(prix.replace(/[^\d,.]/g, "").replace(/\.(?=\d{3})/g, "").replace(",", "."), /\$/.test(prix) ? "USD" : "EUR");
      }
      if (!fiche.image) {
        const image = capturer(html, /"hiRes":"(https:[^"]+)"/) || capturer(html, /id="landingImage"[^>]*data-old-hires="(https:[^"]+)"/i);
        if (image) fiche.image = image;
      }
    },
    // Vinted : la marque et le prix de l'annonce sont dans les données de la page (relevé du 19 novembre)
    "vinted.fr": function (html, fiche) {
      const marque = capturer(html, /\\?"brand_dto\\?":\{[^}]*?\\?"title\\?":\\?"([^"\\]+)/);
      if (marque) fiche.marque = decoder(marque);
      const prix = html.match(/\\?"price\\?":\{\\?"amount\\?":\\?"([\d.]+)\\?",\\?"currency_code\\?":\\?"([A-Z]{3})/);
      if (prix && !fiche.prix) fiche.prix = formaterPrix(prix[1], prix[2]);
      // Le prix gardé est celui qu'on paie, frais Vinted inclus : le total affiché sous le prix du vendeur, dans
      // le bloc de l'annonce, jamais celui d'une annonce voisine (choix de Pauline, 24 décembre 2026)
      const total = texteDe(capturer(html, /data-testid="item-sidebar-price-container"[\s\S]{0,3000}?data-testid="total-combined-price"[^>]*>([^<]*\d[^<]*)</));
      if (/€/.test(total)) poserPrix(fiche, total, "EUR");
    },
    // ASOS : le prix n'est pas dans ses données de produit (relevé du 19 novembre)
    // ASOS : ses données de produit ne déclarent qu'une photo, portée ; la galerie de la page en a
    // d'autres, nommées « <numéro du produit>-2 », « -3 »…, que Pauline peut choisir (23 novembre 2026)
    "asos.com": function (html, fiche, contexte) {
      // La page donne aussi le prix d'autres articles : celui du lien se reconnaît à son numéro (23 décembre 2026)
      const numero = capturer(fiche.lien, /\/prd\/(\d+)/);
      const sien = numero && html.match(new RegExp('"productId":' + numero + ',"productPrice":\\{"current":\\{"value":([\\d.]+)[^}]*\\}(?:,"previous":\\{"value":([\\d.]+))?'));
      const prix = sien || (/"productPrice":/.test(html) ? null : html.match(/"price":\{"current":\{"value":([\d.]+)/));
      if (prix && !fiche.prix) poserPrix(fiche, prix[1], "EUR", prix[2]);
      if (!numero) return;
      const motif = new RegExp("https:\\/\\/images\\.asos-media\\.com\\/products\\/[a-z0-9-]+\\/" + numero + "-(\\d+)(?:-[a-z0-9]+)?(?=[\"'?$&\\\\\\s])", "gi");
      const rangs = {};
      let m;
      while ((m = motif.exec(html))) { if (!rangs[m[1]]) rangs[m[1]] = m[0]; }
      const galerie = Object.keys(rangs).sort(function (a, b) { return a - b; }).map(function (r) { return rangs[r]; });
      if (galerie.length > 1) contexte.photos = galerie;
    },
    // Zara : la première photo est portée par un mannequin ; celles dont le nom finit par « -e1 », « -e2 »…
    // montrent l'article seul, sur fond clair. On prend la première de la fiche choisie (choix de Pauline,
    // 19 novembre 2026). Sans elle, la photo portée reste, et l'application la recadre (photoPortee)
    "zara.com": function (html, fiche, contexte) {
      const packshot = contexte.images.find(function (u) { return /-e\d+\/[^/?]*$/.test(u.split("?")[0]); });
      if (packshot) fiche.image = packshot;
    },
    // Zalando écrit le nom « MODÈLE - type - couleur » : on garde le modèle, choix de Pauline du 20 novembre
    // 2026. La photo de l'article seul porte « filter=packshot » ; les photos déclarées font 200 px de large,
    // on les demande en 800, comme l'image de partage du site
    // Printemps : la galerie de la page (« main-media »). Ses données de produit ne déclarent qu'une photo,
    // souvent portée, et le packshot, quand il existe, n'a pas de place fixe : Pauline le choisit (23 novembre 2026)
    "printemps.com": function (html, fiche, contexte) {
      const galerie = [];
      String(html).replace(/<img\b[^>]*data-product-element="main-media"[^>]*>/gi, function (balise) {
        // La photo moyenne (571 px de large), ni le zoom ni l'image d'attente des photos pas encore chargées
        const adresse = capturer(balise, /data-src="(https:[^"]+)"/i) || capturer(balise, /\ssrc="(https:[^"]+\.jpe?g[^"]*)"/i) || capturer(balise, /data-src-zoom="(https:[^"]+)"/i);
        if (adresse) galerie.push(decoder(adresse));
        return balise;
      });
      if (galerie.length) contexte.photos = galerie;
    },
    "zalando.fr": function (html, fiche, contexte) {
      const modele = String(fiche.nom || "").split(" - ")[0].trim();
      if (modele) fiche.nom = modele;
      const packshot = contexte.images.find(function (u) { return /[?&]filter=packshot\b/.test(u); });
      if (packshot) fiche.image = packshot;
      if (fiche.image) fiche.image = fiche.image.replace(/([?&]imwidth=)\d+/, "$1800");
    }
  };
  // Uniqlo écrit le prix dans les données de la page, avec sa promotion (23 décembre 2026)
  REGLES_SITES["uniqlo.com"] = function (html, fiche) {
    if (fiche.prix) return;
    const m = html.match(/"prices":\{"base":\{"currency":\{"code":"([A-Z]{3})"[^}]*\},"value":([\d.]+)\}(?:,"promo":\{"currency":\{"code":"[A-Z]{3}"[^}]*\},"value":([\d.]+)\})?/);
    if (!m) return;
    poserPrix(fiche, m[3] || m[2], m[1], m[3] ? m[2] : null);
  };
  // Yves Rocher ne déclare aucune photo : elles sont dans les données de sa galerie (23 décembre 2026)
  REGLES_SITES["yves-rocher.fr"] = function (html, fiche, contexte) {
    const bloc = capturer(html, /<script[^>]*id="yr-product-gallery-payload[^>]*>([\s\S]*?)<\/script>/i);
    const galerie = (bloc.match(/"imageUrl":"https:[^"]+"/g) || []).map(function (t) { return decoder(t.slice(12, -1)); });
    if (!galerie.length) return;
    if (!fiche.image) fiche.image = galerie[0];
    contexte.galerie = galerie;
  };
  // La Fnac nomme ses livres « série : titre de la couverture » : on garde ce qui suit « : » (choix de
  // Pauline, 24 novembre 2026), seulement quand le premier mot qui suit est déjà dans ce qui précède
  // (« ACOTAR »), pour ne pas couper un vrai titre (« Sapiens : Une brève histoire de l'humanité »)
  // Nocibé déclare la teinte à la place du nom (« 00 », 26 décembre 2026) : le nom est le titre affiché
  REGLES_SITES["nocibe.fr"] = function (html, fiche) {
    fiche.nom = texteDe(capturer(html, /<h1\b[^>]*>([\s\S]*?)<\/h1>/i)) || fiche.nom;
  };

  // Desenio ne dit pas quel format désigne le lien (« ?option=104398 ») : son prix est dans les données de la
  // page, avec sa promotion (26 décembre 2026)
  REGLES_SITES["desenio.fr"] = function (html, fiche, contexte, lien) {
    const option = capturer(lien, /[?&]option=(\d+)/);
    const m = option && html.replace(/\\"/g, "\"").match(new RegExp("\"id\":" + option + ",[^{}]{0,600}?\"price\":([\\d.]+)(?:,\"campaignPrice\":([\\d.]+))?"));
    if (!m) return;
    fiche.prixBarre = ""; fiche.remise = "";
    poserPrix(fiche, m[2] || m[1], "EUR", m[2] ? m[1] : null);
  };

  REGLES_SITES["fnac.com"] = function (html, fiche) {
    const morceaux = String(fiche.nom || "").split(" : ");
    if (morceaux.length !== 2) return;
    const premier = normaliser(morceaux[1]).trim().split(" ")[0];
    if (premier.length > 3 && normaliser(morceaux[0]).indexOf(" " + premier + " ") !== -1) fiche.nom = morceaux[1].trim();
  };
  // Place des Tendances est bâtie comme Printemps : même galerie, même règle
  REGLES_SITES["placedestendances.com"] = REGLES_SITES["printemps.com"];

  // ---------------------------------------------------------------------------------------------
  // Outils

  function sansAccents(texte) {
    return String(texte).normalize("NFD").replace(/[̀-ͯ]/g, "");
  }

  // Un texte comparable : sans accents ni majuscules, les apostrophes droites, le reste en espaces
  function normaliser(texte) {
    return " " + sansAccents(texte).toLowerCase().replace(/[’‘`]/g, "'").replace(/[^a-z0-9'\-]+/g, " ").replace(/\s+/g, " ").trim() + " ";
  }

  const ENTITES = { amp: "&", lt: "<", gt: ">", quot: "\"", apos: "'", nbsp: " ", ndash: "–", mdash: "-", rsquo: "’", lsquo: "‘", eacute: "é", egrave: "è", agrave: "à", ccedil: "ç" };
  function decoder(texte) {
    return String(texte).replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, function (tout, code) {
      if (code[0] === "#") {
        const n = code[1] === "x" || code[1] === "X" ? parseInt(code.slice(2), 16) : parseInt(code.slice(1), 10);
        return isFinite(n) ? String.fromCodePoint(n) : tout;
      }
      return Object.prototype.hasOwnProperty.call(ENTITES, code.toLowerCase()) ? ENTITES[code.toLowerCase()] : tout;
    });
  }

  function texteDe(html) {
    if (!html) return "";
    return decoder(String(html).replace(/<[^>]+>/g, " ")).replace(/\s+/g, " ").trim();
  }

  function capturer(html, motif) {
    const m = html.match(motif);
    return m ? m[1] : "";
  }

  function liste(valeur) {
    if (valeur === undefined || valeur === null) return [];
    return Array.isArray(valeur) ? valeur : [valeur];
  }

  function chaine(valeur) {
    if (valeur === undefined || valeur === null) return "";
    if (typeof valeur === "string" || typeof valeur === "number") return decoder(String(valeur)).replace(/\s+/g, " ").trim();
    if (Array.isArray(valeur)) return chaine(valeur[0]);
    if (typeof valeur === "object") return chaine(valeur.name || valeur["@value"] || valeur.url || valeur.contentUrl || "");
    return "";
  }

  function typesDe(objet) {
    return liste(objet && objet["@type"]).map(function (t) { 
      // Cdiscount écrit « product » sans majuscule (23 décembre 2026)
      const type = String(t).replace(/^.*[/#]/, "");
      return type.charAt(0).toUpperCase() + type.slice(1);
    });
  }

  function hoteDe(adresse) {
    try { return new URL(adresse).hostname.toLowerCase().replace(/^www\d?\./, ""); } catch (e) { return ""; }
  }

  // « zalando.fr », « asos.com » : le nom du site, sans son extension
  function nomDuSite(hote) {
    const morceaux = hote.split(".");
    return morceaux.length > 1 ? morceaux[morceaux.length - 2] : hote;
  }

  function absolue(adresse, base) {
    if (!adresse) return "";
    try {
      const url = new URL(decoder(String(adresse)).trim(), base);
      if (url.protocol === "http:") url.protocol = "https:";
      return url.protocol === "https:" ? url.toString() : "";
    } catch (e) {
      return "";
    }
  }

  function sansPrefixe(hote) { return hote.replace(/^(www\d?|m|fr)\./, ""); }

  function adresseDe(texte) {
    try {
      const u = new URL(String(texte).trim());
      return u.protocol === "https:" || u.protocol === "http:" ? u : null;
    } catch (e) { return null; }
  }

  // « TikTok » pour l'adresse d'une publication, rien pour une boutique
  function nomDuReseau(lien) {
    const u = adresseDe(lien);
    if (!u) return "";
    if (/(^|\.)pinterest\.[a-z]{2,3}(\.[a-z]{2})?$/.test(u.hostname)) return "Pinterest";
    return RESEAUX[Object.keys(RESEAUX).find(function (h) { return u.hostname === h || u.hostname.endsWith("." + h); })] || "";
  }

  function boutiqueRetiree(lien) {
    const u = adresseDe(lien), hote = u ? u.hostname.replace(/\.+$/, "") : "";
    return RETIREES.some(function (h) { return hote === h || hote.endsWith("." + h); });
  }

  // Le dernier morceau utile d'un chemin : « /p/sac-kat-A6997.html » donne « sac-kat-a6997 »
  function morceauxDuChemin(u) {
    let chemin = u.pathname;
    try { chemin = decodeURIComponent(chemin); } catch (e) { /* chemin mal encodé, gardé tel quel */ }
    return sansAccents(chemin).toLowerCase().split("/").map(function (m) { return m.replace(/\.[a-z]{3,5}$/, ""); }).filter(Boolean);
  }
  function references(u) {
    return (morceauxDuChemin(u).join("/").match(/[a-z0-9]{5,}/g) || []).filter(function (m) { return (m.match(/\d/g) || []).length >= 4; });
  }

  // Deux adresses d'un même site mènent-elles au même article ? Elles partagent une référence, ou au moins
  // la moitié des mots du nom
  function memeArticle(a, b) {
    if (a.pathname.replace(/\/+$/, "") === b.pathname.replace(/\/+$/, "")) return true;
    const refs = references(a), autres = references(b);
    if (refs.some(function (r) { return autres.indexOf(r) !== -1; })) return true;
    const mots = function (u) { return (morceauxDuChemin(u).pop() || "").split(/[^a-z0-9]+/).filter(function (m) { return m.length > 2; }); };
    const deA = mots(a), deB = mots(b);
    return deA.length > 0 && deA.filter(function (m) { return deB.indexOf(m) !== -1; }).length >= deA.length / 2;
  }

  // Un article retiré renvoie souvent vers une liste ou l'accueil de la boutique, dont le moteur tirait une
  // fausse fiche (« Robes, 195 € », Maje, 23 décembre 2026). Un lien raccourci change de site : lui est bon
  function articleDisparu(lien, finale) {
    const a = adresseDe(lien), b = adresseDe(finale);
    if (!a || !b || sansPrefixe(a.hostname) !== sansPrefixe(b.hostname)) return false;
    // Un lien sans nom ni référence (un lien de partage) ne dit pas quel article il visait
    const dernier = morceauxDuChemin(a).pop() || "";
    if (!references(a).length && dernier.split("-").length < 3) return false;
    return !memeArticle(a, b);
  }

  // L'adresse d'un article débarrassée de ce qui change d'un partage à l'autre. Même règle que
  // LienCanonique.swift, dans l'application iPhone : les deux se changent ensemble
  function nettoyerLien(lien) {
    const u = adresseDe(lien);
    if (!u) return "";
    const gardes = [];
    u.searchParams.forEach(function (valeur, nom) {
      const n = nom.toLowerCase();
      if (PARAMETRES_SUIVI.indexOf(n) === -1 && !PREFIXES_SUIVI.some(function (p) { return n.indexOf(p) === 0; })) gardes.push([nom, valeur]);
    });
    return ecrireLien(u, gardes);
  }
  function ecrireLien(u, parametres) {
    const hote = u.hostname.toLowerCase().replace(/^(www|m)\./, "");
    // Amazon écrit le nom de l'article dans l'adresse ou l'oublie : seule sa référence compte
    const asin = /^amazon\./.test(hote) && u.pathname.match(/\/(?:dp|gp\/product)\/([A-Z0-9]{10})(?=\/|$)/i);
    if (asin) return "https://" + hote + "/dp/" + asin[1].toUpperCase();
    const tries = parametres.slice().sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0; });
    const suite = tries.map(function (p) { return encodeURIComponent(p[0]) + "=" + encodeURIComponent(p[1]); }).join("&");
    return "https://" + hote + u.pathname.replace(/\/+$/, "") + (suite ? "?" + suite : "");
  }

  // Le lien canonique : l'adresse que la boutique déclare, avec la variante du lien, seulement quand elle
  // désigne le même article ; sinon le lien nettoyé
  function lienCanonique(html, lien) {
    const propre = nettoyerLien(lien), page = adresseDe(lien);
    if (!page) return "";
    const balise = (String(html).match(/<link\b[^>]*\brel\s*=\s*["']?canonical\b[^>]*>/i) || [""])[0];
    const declaree = adresseDe(absolue(capturer(balise, /\bhref\s*=\s*["']([^"']+)["']/i), lien));
    if (!declaree || sansPrefixe(declaree.hostname) !== sansPrefixe(page.hostname) || declaree.pathname === "/" || !memeArticle(page, declaree)) return propre;
    const gardes = [], vus = {};
    [declaree, page].forEach(function (u) {
      u.searchParams.forEach(function (valeur, nom) {
        const n = nom.toLowerCase();
        if (PARAMETRES_VARIANTE.indexOf(n) !== -1 && !vus[n]) { vus[n] = true; gardes.push([nom, valeur]); }
      });
    });
    return ecrireLien(declaree, gardes);
  }

  // Le nom de la boutique, pour « chez … » : celui qu'elle déclare, sinon celui de son adresse
  function nomBoutique(html, lien) {
    // Sans le slogan (« Leroy Merlin - Bricolage, déco, maison, jardin »)
    const declare = sansMention(chaine(lireBalises(String(html || ""))["og:site_name"])).split(/\s+[-\u2013\u2014|:]\s+/)[0];
    if (declare && declare.length <= 40 && !/\.[a-z]{2,}$/i.test(declare)) return declare;
    const site = nomDuSite(hoteDe(lien));
    return site.charAt(0).toUpperCase() + site.slice(1);
  }

  // « Maje – Site Officiel » : la mention n'est pas dans le nom
  function sansMention(nom) {
    return String(nom || "").replace(/\s*[-\u2013\u2014|:]?\s*(site officiel|boutique officielle|official (site|store|website|online store)|boutique en ligne)\s*$/i, "").trim();
  }

  // ---------------------------------------------------------------------------------------------
  // Lire la page

  // Les blocs de données de produit (JSON-LD) : chaque bloc illisible est ignoré
  function lireDonnees(html) {
    const blocs = [];
    const motif = /<script[^>]*type\s*=\s*["']?application\/ld\+json["']?[^>]*>([\s\S]*?)<\/script>/gi;
    let m;
    while ((m = motif.exec(html))) {
      const texte = m[1].trim().replace(/^<!\[CDATA\[|\]\]>$/g, "");
      try { blocs.push(JSON.parse(texte)); } catch (e) {
        try { blocs.push(JSON.parse(texte.replace(/[\u0000-\u001f]+/g, " "))); } catch (e2) { /* bloc ignoré */ }
      }
    }
    return blocs;
  }

  // Les produits déclarés, sans descendre dans les listes de produits voisins (« vous aimerez aussi »)
  // Une librairie peut ranger le prix d'un livre dans l'action d'achat de chaque édition, papier ou numérique
  // (Eyrolles, 26 décembre 2026) : celui de l'édition du lien, sinon la première
  function livreAvecPrix(livre) {
    const prixDe = function (edition) {
      return liste(edition && edition.potentialAction).map(function (a) { return liste(a && a.expectsAcceptanceOf)[0]; }).find(function (o) { return o && aUnPrix(o.price); });
    };
    const editions = [livre].concat(liste(livre.workExample)).filter(prixDe);
    const sienne = editions.find(function (e) { return e.url && e.url === livre.url; }) || editions[0];
    return sienne ? Object.assign({}, livre, { offers: prixDe(sienne) }) : livre;
  }

  function rassembler(objet, produits, ariane, profondeur) {
    if (!objet || typeof objet !== "object" || profondeur > 6) return;
    if (Array.isArray(objet)) { objet.forEach(function (o) { rassembler(o, produits, ariane, profondeur + 1); }); return; }
    const types = typesDe(objet);
    if (types.indexOf("Product") !== -1 || types.indexOf("ProductGroup") !== -1 || types.indexOf("Book") !== -1 || types.indexOf("IndividualProduct") !== -1) produits.push(types.indexOf("Book") !== -1 && !objet.offers ? livreAvecPrix(objet) : objet);
    if (types.indexOf("BreadcrumbList") !== -1) ariane.push(objet);
    ["@graph", "mainEntity", "mainEntityOfPage", "workExample", "dataFeedElement"].forEach(function (cle) {
      if (objet[cle] && typeof objet[cle] === "object") rassembler(objet[cle], produits, ariane, profondeur + 1);
    });
    if (objet.breadcrumb && typeof objet.breadcrumb === "object") rassembler(objet.breadcrumb, produits, ariane, profondeur + 1);
  }

  function lireBalises(html) {
    const balises = {};
    const motif = /<meta\b[^>]*>/gi;
    let m;
    while ((m = motif.exec(html))) {
      const balise = m[0];
      const nom = capturer(balise, /\b(?:property|name|itemprop)\s*=\s*["']([^"']+)["']/i).toLowerCase();
      const contenu = capturer(balise, /\bcontent\s*=\s*"([^"]*)"/i) || capturer(balise, /\bcontent\s*=\s*'([^']*)'/i);
      if (nom && contenu && !(nom in balises)) balises[nom] = decoder(contenu).trim();
    }
    return balises;
  }

  // Le produit écrit dans la page elle-même (microdonnées), quand la boutique ne le déclare pas autrement :
  // Auchan, 23 décembre 2026
  function lireMicrodonnees(html) {
    const debut = html.search(/itemtype\s*=\s*["']https?:\/\/schema\.org\/Product["']/i);
    if (debut === -1) return null;
    const suite = html.slice(debut, debut + 200000);
    const lire = function (nom, attributs) {
      const balise = (suite.match(new RegExp("<[^>]*itemprop\\s*=\\s*[\"']" + nom + "[\"'][^>]*>", "i")) || [""])[0];
      for (const a of attributs) { const v = capturer(balise, new RegExp("\\b" + a + "\\s*=\\s*\"([^\"]+)\"", "i")); if (v) return decoder(v).trim(); }
      return "";
    };
    const nom = lire("name", ["content"]), prix = lire("price", ["content"]);
    if (!nom) return null;
    return { "@type": "Product", name: nom, brand: lire("brand", ["content"]), image: lire("image", ["content", "href", "src"]),
      offers: prix ? { price: prix, priceCurrency: lire("priceCurrency", ["content"]) } : undefined };
  }

  // Le livre écrit dans la page elle-même, son titre et son auteur dans le texte (Mollat, leslibraires.fr,
  // 26 décembre 2026). Plusieurs livres décrits, c'est une liste : on ne choisit pas
  function lireLivre(html) {
    const livres = html.match(/itemtype\s*=\s*["'][^"']*schema\.org\/Book\b[^"']*["']/gi) || [];
    if (livres.length !== 1) return null;
    const suite = html.slice(html.indexOf(livres[0]));
    const lire = function (nom) {
      const m = suite.match(new RegExp("<([a-z0-9]+)\\b[^>]*\\bitemprop\\s*=\\s*[\"']" + nom + "[\"'][^>]*>", "i"));
      if (!m) return "";
      const ecrit = capturer(m[0], /\b(?:content|src|href)\s*=\s*"([^"]+)"/i);
      return ecrit ? decoder(ecrit).trim() : texteDe(suite.slice(m.index + m[0].length).split(new RegExp("</" + m[1] + "\\s*>", "i"))[0]);
    };
    const nom = lire("name"), prix = lire("price");
    if (!nom) return null;
    return { "@type": "Book", name: nom, author: lire("author"), image: lire("image"), offers: prix ? { price: prix, priceCurrency: lire("priceCurrency") } : undefined };
  }

  // Le produit que la boutique décrit pour ses statistiques (« item_id », « item_name », « price »),
  // seulement quand sa référence est dans le lien : aucun risque de lire un voisin. Yves Rocher, 23 décembre 2026
  function lireMesures(html, lien) {
    const adresse = adresseDe(lien);
    if (!adresse) return null;
    const morceaux = morceauxDuChemin(adresse).join("/").split(/[^a-z0-9]+/);
    const texte = html.replace(/&quot;/g, "\"").replace(/\\"/g, "\"");
    const motif = /"item_id":"([A-Za-z0-9]{4,})"([^{}]{0,1500})/g;
    let m;
    while ((m = motif.exec(texte))) {
      if (morceaux.indexOf(m[1].toLowerCase()) === -1) continue;
      const lire = function (cle) { return capturer(m[2], new RegExp("\"" + cle + "\":\"([^\"]+)\"")).replace(/\\u([0-9a-f]{4})/gi, function (t, c) { return String.fromCharCode(parseInt(c, 16)); }); };
      const nom = lire("item_name"), prix = capturer(m[2], /"price":"?([\d.]+)/);
      if (!nom) continue;
      return { "@type": "Product", name: nom, brand: lire("item_brand"), category: [lire("item_category3"), lire("item_category2"), lire("item_category")].filter(Boolean).join(" / "),
        offers: prix ? { price: prix, priceCurrency: capturer(texte.slice(Math.max(0, m.index - 300), m.index), /"currency":"([A-Z]{3})"/) } : undefined };
    }
    return null;
  }

  // Une liste qui se déclare produit : une fourchette de prix large, sans référence ni offre détaillée
  // (Maje « Robes » de 195 à 495 €, Easypara « Sérums » de 2,29 à 225,90 €, 23 décembre 2026)
  function estListe(produit) {
    if (produit.sku || produit.mpn || produit.productID || produit.gtin || produit.gtin13 || produit.hasVariant) return false;
    return liste(produit.offers).some(function (o) {
      return o && !Array.isArray(o.offers) && nombre(o.lowPrice) > 0 && nombre(o.highPrice) >= nombre(o.lowPrice) * 1.5;
    });
  }

  // La page se présente-t-elle comme celle d'un article, par son adresse ?
  function adresseDeProduit(lien) {
    const u = adresseDe(lien);
    return Boolean(u) && /\/(p|dp|prd|pin|products?|produits?|items?|listing|prod-[^/]+)\/[^/]+|\/(prod|pr)-[a-z]*\d+/i.test(u.pathname);
  }

  // Le chemin d'une adresse, pour reconnaître le produit du lien parmi ceux de la page
  function chemin(adresse, base) {
    try { const u = new URL(adresse, base); return (u.hostname.replace(/^www\./, "") + u.pathname).replace(/\/+$/, "").toLowerCase(); } catch (e) { return ""; }
  }

  // La même adresse, paramètres compris, au suivi près
  function memeAdresse(a, b) {
    try { return nettoyerLien(new URL(a, b).href) === nettoyerLien(b); } catch (e) { return false; }
  }

  function choisirProduit(produits, lien) {
    if (!produits.length) return null;
    const cible = chemin(lien);
    const avecAdresse = produits.find(function (p) {
      return [p.url, p["@id"]].concat(liste(p.offers).map(function (o) { return o && o.url; })).some(function (a) {
        return a && typeof a === "string" && chemin(a, lien) === cible;
      });
    });
    return avecAdresse || produits[0];
  }

  // Le prix d'une offre, et l'offre de la variante du lien quand il y en a une (« ?variant=… »)
  function choisirOffre(offres, lien) {
    const toutes = [];
    liste(offres).forEach(function (o) {
      if (!o || typeof o !== "object") return;
      if (Array.isArray(o.offers)) o.offers.forEach(function (x) { toutes.push(x); });
      toutes.push(o);
    });
    let variante = "";
    try { const u = new URL(lien); variante = u.searchParams.get("variant") || u.searchParams.get("v1") || u.searchParams.get("option") || ""; } catch (e) { /* lien sans paramètres */ }
    const avecPrix = toutes.filter(function (o) { return aUnPrix(o.price) || aUnPrix(o.lowPrice) || liste(o.priceSpecification).some(function (s) { return s && aUnPrix(s.price) && !estPrixBarre(s); }); });
    if (variante) {
      const exacte = avecPrix.find(function (o) { return (o.url && String(o.url).indexOf(variante) !== -1) || String(o.sku || "") === variante; });
      if (exacte) return exacte;
    }
    return avecPrix[0] || null;
  }

  // En vente ou épuisé, quand la boutique le dit : l'article n'est épuisé que si toutes ses tailles le sont.
  // Quand le lien désigne une couleur, seules ses offres comptent (Zara, une offre par taille, 23 décembre 2026)
  function lireDisponibilite(offres, lien) {
    const dire = function (o) {
      const etat = String((o && o.availability) || "");
      if (/(InStock|LimitedAvailability|OnlineOnly|PreOrder|BackOrder|PreSale)$/i.test(etat)) return "disponible";
      return /(OutOfStock|SoldOut|Discontinued)$/i.test(etat) ? "epuise" : "";
    };
    let toutes = [], id = "";
    try { const u = new URL(lien); id = u.searchParams.get("variant") || u.searchParams.get("v1") || u.searchParams.get("option") || ""; } catch (e) { /* lien sans paramètres */ }
    liste(offres).forEach(function (o) { if (o) toutes.push.apply(toutes, Array.isArray(o.offers) ? o.offers : [o]); });
    const siennes = id ? toutes.filter(function (o) { return String(o.url || "").indexOf(id) !== -1 || String(o.sku || "") === id; }) : [];
    if (siennes.length) toutes = siennes;
    const etats = toutes.map(dire).filter(Boolean);
    return etats.indexOf("disponible") !== -1 ? "disponible" : etats[0] || "";
  }

  // Le prix barré, c'est le prix d'avant la remise, que la boutique déclare à côté du prix du moment
  // (« StrikethroughPrice » ou « ListPrice » de schema.org ; Printemps, 23 novembre 2026)
  function estPrixBarre(spec) {
    return /(Strikethrough|List)Price$/i.test(String((spec && spec.priceType) || ""));
  }

  // Un prix vide ou nul n'en est pas un : Sarenza laisse vide celui des pointures épuisées (26 décembre 2026)
  function aUnPrix(montant) { return montant !== undefined && montant !== null && nombre(montant) > 0; }

  function lirePrix(offre) {
    if (!offre) return null;
    let montant = aUnPrix(offre.price) ? offre.price : offre.lowPrice;
    let devise = offre.priceCurrency;
    const spec = liste(offre.priceSpecification).find(function (s) { return s && !estPrixBarre(s); });
    if (montant === undefined && spec) { montant = spec.price; devise = devise || spec.priceCurrency; }
    return montant === undefined ? null : { montant: montant, devise: devise || "" };
  }

  function lirePrixBarre(offre) {
    if (!offre) return null;
    const spec = liste(offre.priceSpecification).find(function (s) { return s && estPrixBarre(s) && s.price !== undefined; });
    return spec ? { montant: spec.price, devise: spec.priceCurrency || offre.priceCurrency || "" } : null;
  }

  function nombre(montant) {
    if (typeof montant === "number") return montant;
    let t = String(montant).replace(/[^\d.,]/g, "");
    const virgule = t.lastIndexOf(","), point = t.lastIndexOf(".");
    if (virgule !== -1 && point !== -1) {
      // Les deux signes : le dernier sépare les centimes (« 1,299.00 » et « 1.299,00 »)
      t = virgule > point ? t.replace(/\./g, "").replace(",", ".") : t.replace(/,/g, "");
    } else if (/^[1-9]\d{0,2}([.,]\d{3})+$/.test(t)) {
      t = t.replace(/[.,]/g, "");  // « 1,299 » et « 1.299 » : des milliers, jamais trois décimales
    } else {
      t = t.replace(",", ".");
    }
    return parseFloat(t);
  }

  // Le prix d'une fiche, avec son prix barré s'il est plus haut et la remise qu'il donne
  function poserPrix(fiche, montant, devise, barre) {
    fiche.prix = formaterPrix(montant, devise);
    fiche.montant = fiche.prix ? nombre(montant) : null;
    fiche.devise = fiche.prix ? String(devise || "").toUpperCase() : "";
    if (fiche.prix && barre && nombre(barre) > nombre(montant)) {
      fiche.prixBarre = formaterPrix(barre, devise);
      fiche.remise = "-" + Math.round((1 - nombre(montant) / nombre(barre)) * 100) + " %";
    }
  }

  // « 29.9 EUR » devient « 29,90 € », « 1095 » devient « 1 095 € » ; une autre devise reste écrite telle quelle
  function formaterPrix(montant, devise) {
    const n = Math.round(nombre(montant) * 100) / 100;
    if (!isFinite(n) || n <= 0) return "";
    const entier = Math.floor(n), centimes = Math.round((n - entier) * 100);
    const euros = String(entier).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
    const chiffre = centimes ? euros + "," + String(centimes).padStart(2, "0") : euros;
    const code = String(devise || "EUR").toUpperCase();
    return code === "EUR" ? chiffre + " €" : chiffre + " " + code;
  }

  function lireImage(valeur, base) {
    for (const v of liste(valeur)) {
      const adresse = typeof v === "string" ? v : v && (v.url || v.contentUrl || v["@id"]);
      const propre = absolue(adresse, base);
      if (propre) return propre;
    }
    return "";
  }

  function lireMarque(valeur) {
    for (const v of liste(valeur)) {
      const nom = typeof v === "string" ? v : v && typeof v === "object" ? v.name : "";
      if (nom && String(nom).trim()) return chaine(nom);
    }
    return "";
  }

  // Le titre de la page, sans le nom du site qui le suit ou le précède
  // Les morceaux retirés : le nom du site (« | ZARA France », « ≡ SEPHORA ») et la marque, déjà dans son champ
  function nettoyerTitre(titre, noms) {
    let t = titre.replace(/\s+/g, " ").trim();
    t = t.replace(/^Amazon\.[a-z.]+\s*[-:|]\s*/i, "").replace(/\s*:\s*Amazon\.[a-z.]+\s*:.*$/i, "");
    const aRetirer = noms.filter(Boolean).map(function (n) { return normaliser(n).replace(/ /g, ""); });
    const retirable = function (morceau) {
      const m = normaliser(morceau).replace(/ /g, "");
      return aRetirer.some(function (n) { return m === n || (n.length > 3 && m.indexOf(n) === 0 && m.length - n.length <= 8); });
    };
    let morceaux = t.split(/\s+[|–—≡-]\s+/);
    while (morceaux.length > 1 && retirable(morceaux[morceaux.length - 1])) morceaux.pop();
    while (morceaux.length > 1 && retirable(morceaux[0])) morceaux.shift();
    return morceaux.join(" - ").trim();
  }

  // Le nom sans le site à la fin (« Massages à Paris - Smartbox »)
  function sansSiteALaFin(nom, noms) {
    const m = String(nom).match(/^(.+?)\s+[|\u2013\u2014-]\s+([^|\u2013\u2014]+)$/);
    if (!m) return nom;
    const fin = normaliser(m[2]).replace(/ /g, "");
    return noms.filter(Boolean).some(function (n) { return normaliser(n).replace(/ /g, "") === fin; }) ? m[1].trim() : nom;
  }

  // Un nom écrit deux fois de suite (« Sac cabas Santa Croce Big SANTA CROCE BIG Rouge », Printemps)
  function sansRepetition(nom) {
    return String(nom).replace(/(^|\s)(\S.{5,}?)\s+\2(?=\s|$)/i, "$1$2");
  }

  // La catégorie : on cherche dans chaque texte, du plus sûr au moins sûr (la catégorie déclarée, le fil
  // d'Ariane, le nom, le titre de partage), et le premier qui répond décide
  function trouverCategorie(textes) {
    for (const texte of textes) {
      if (!texte) continue;
      const t = normaliser(texte);
      // Le premier mot trouvé l'emporte, comme dans un nom d'article (« Manteau long ceinturé » est un
      // manteau) ; à la même place, le plus long (« sac à dos » plutôt que « sac »). Exception : un mot
      // de papeterie l'emporte toujours sur « livre » ou « book » (« Book agenda » est un agenda)
      let meilleure = null, place = Infinity, longueur = 0, papeterie = null;
      CATEGORIES.forEach(function (categorie) {
        categorie.mots.forEach(function (mot) {
          const m = normaliser(mot).trim();
          const motif = new RegExp(" " + m.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(s|x|es)? ");
          const trouve = motif.exec(t);
          if (trouve && categorie.cle === "papeterie") papeterie = categorie;
          if (trouve && (trouve.index < place || (trouve.index === place && m.length > longueur))) {
            meilleure = categorie; place = trouve.index; longueur = m.length;
          }
        });
      });
      if (meilleure && meilleure.cle === "livres" && papeterie) return papeterie;
      if (meilleure) return meilleure;
    }
    return null;
  }

  // Le nom avec une seule majuscule, au début : un nom écrit tout en capitales passe en minuscules
  // (« BLOUSON BOMBER EFFET DAIM », Zara) ; un nom en casse mixte garde ses noms propres (choix de Pauline, 19 novembre 2026)
  // Les vendeurs collent leur accroche au titre d'un livre (« Petit ange : de Lucinda Berry, la révélation du
  // thriller… », Amazon, 24 décembre 2026). Un vrai sous-titre reste
  function sansAccroche(nom, auteur) {
    const coupe = nom.match(/^(.{2,}?)\s*:\s+(.+)$/);
    if (!coupe) return nom;
    const suite = normaliser(coupe[2]), signature = normaliser(auteur || "");
    const vante = /\b(revelation|best ?sellers?|millions?|lecteurs|laureate?|phenomene|prix (du|de|des|goncourt|renaudot|femina|medicis|litteraire)|par l auteure?|de l auteure?|le nouveau (roman|thriller|livre))\b/.test(suite);
    return vante || (signature && suite.indexOf(signature) !== -1) ? coupe[1] : nom;
  }

  function nomPropre(nom) {
    nom = String(nom || "");
    if (/[A-ZÀ-Þ]{2}/.test(nom) && !/[a-zß-ÿ]/.test(nom)) nom = nom.toLocaleLowerCase("fr-FR");
    // « iPhone », « eBook » : la minuscule du début fait partie du nom
    if (/^[a-z][A-Z]/.test(nom)) return nom;
    return nom.charAt(0).toLocaleUpperCase("fr-FR") + nom.slice(1);
  }

  // ---------------------------------------------------------------------------------------------
  // La fiche

  // « finale » : l'adresse où la page a vraiment été lue, après les redirections. Un lien raccourci mène à
  // un autre site, dont les règles s'appliquent
  function lireProduit(html, lien, finale) {
    html = String(html || "");
    const lienRecu = lien;
    if (nomDuReseau(finale || lien) || boutiqueRetiree(finale || lien)) return null;
    if (finale && articleDisparu(lien, finale)) return null;
    if (finale && sansPrefixe(hoteDe(finale)) !== sansPrefixe(hoteDe(lien))) lien = finale;
    const base = finale || lien;
    const hote = hoteDe(lien);
    const site = nomDuSite(hote);
    const plateforme = PLATEFORMES.indexOf(site) !== -1;
    const balises = lireBalises(html);

    const produits = [], ariane = [];
    lireDonnees(html).forEach(function (bloc) { rassembler(bloc, produits, ariane, 0); });
    // Une page de liste ne donne pas de fiche, même quand elle se déclare produit
    if (produits.length && produits.every(estListe)) return null;
    if (!produits.length) {
      const trouve = lireLivre(html) || lireMicrodonnees(html) || lireMesures(html, lien);
      if (trouve) produits.push(trouve);
    }
    let produit = choisirProduit(produits, lien);

    // Une fiche générale et ses variantes : la marque est sur l'une, le prix et la photo sur l'autre
    let groupe = null, variantes = [];
    if (produit) {
      if (typesDe(produit).indexOf("ProductGroup") !== -1 || Array.isArray(produit.hasVariant)) {
        groupe = produit;
        variantes = liste(produit.hasVariant).filter(function (v) { return v && typeof v === "object"; });
      } else if (produit.isVariantOf && typeof produit.isVariantOf === "object") {
        groupe = produit.isVariantOf;
      }
      // Des variantes déclarées à part, au même nom (Shopify)
      const nomGroupe = normaliser(chaine(produit.name));
      produits.forEach(function (p) {
        if (p !== produit && normaliser(chaine(p.name)).indexOf(nomGroupe.trim()) === 1) variantes.push(p);
      });
    }
    let variante = null;
    if (variantes.length) {
      let id = "";
      try { id = new URL(lien).searchParams.get("variant") || ""; } catch (e) { /* sans paramètre */ }
      variante = variantes.find(function (v) { return id && JSON.stringify(v).indexOf(id) !== -1; }) 
        // Sans variante dans le lien, celle dont l'adresse est exactement la sienne (Byredo, 26 décembre 2026)
        || variantes.find(function (v) { return [v.url].concat(liste(v.offers).map(function (o) { return o && o.url; })).some(function (a) { return a && memeAdresse(a, lien); }); })
        || variantes[0];
    }
    const sources = [variante, produit, groupe].filter(Boolean);
    const premier = function (lecture) {
      for (const s of sources) { const v = lecture(s); if (v) return v; }
      return "";
    };

    const titreSite = sansMention(balises["og:site_name"]);
    const titrePage = texteDe(capturer(html, /<title[^>]*>([\s\S]*?)<\/title>/i));
    const fiche = { lien: lienRecu, lienCanonique: lienCanonique(html, lien), boutique: nomBoutique(html, lien), nom: "", marque: "", prix: "", montant: null, devise: "", prixBarre: "", remise: "", disponibilite: "", image: "", photos: [], categorie: "", meuble: "", classement: "", complet: false };

    // Le nom : celui du produit, sinon le titre de partage, sinon le titre de la page
    fiche.nom = chaine(produit && produit.name) || chaine(groupe && groupe.name);
    const nomDuTitre = !fiche.nom;

    // La marque : celle du produit ; l'auteur pour un livre ; le nom du site seulement sur le site d'une marque
    fiche.marque = premier(function (s) { return lireMarque(s.brand); }) || chaine(balises["product:brand"]);
    // Les données de produit écrites dans la page elle-même (microdonnées, itemprop) : Sephora (19 novembre)
    if (!fiche.marque) {
      const bloc = html.match(/itemprop=["']brand["'][\s\S]{0,800}?itemprop=["']name["'](?:[^>]*content=["']([^"']+)["']|[^>]*>([^<]+)<)/i);
      if (bloc) fiche.marque = decoder(bloc[1] || bloc[2] || "").trim();
    }
    const estLivre = produits.some(function (p) { return typesDe(p).indexOf("Book") !== -1; });
    const auteur = premier(function (s) { return lireMarque(s.author); });
    fiche.marque = sansMention(fiche.marque);
    // Un nom de site écrit comme une adresse n'est pas une marque (« www.madeindesign.com », 23 décembre 2026)
    if (!fiche.marque && !plateforme && titreSite && !/\.[a-z]{2,}$/i.test(titreSite)) fiche.marque = titreSite;
    if (fiche.marque) {
      const m = normaliser(fiche.marque).replace(/ /g, "");
      if (plateforme && (m === site.replace(/-/g, "") || m === normaliser(titreSite).replace(/ /g, ""))) fiche.marque = "";
    }

    // Le prix
    const offre = choisirOffre([].concat(variante ? liste(variante.offers) : [], produit ? liste(produit.offers) : [], groupe ? liste(groupe.offers) : []), lien);
    const prix = lirePrix(offre);
    if (prix) poserPrix(fiche, prix.montant, prix.devise);
    let offres = [];
    sources.concat(variantes).forEach(function (s) { offres = offres.concat(liste(s.offers)); });
    fiche.disponibilite = lireDisponibilite(offres, lien);
    // Le prix barré, s'il dépasse le prix du moment, et la remise qu'il donne (« -40 % »)
    const barre = lirePrixBarre(offre);
    if (fiche.prix && barre && nombre(barre.montant) > nombre(prix.montant)) {
      fiche.prixBarre = formaterPrix(barre.montant, barre.devise || prix.devise);
      fiche.remise = "-" + Math.round((1 - nombre(prix.montant) / nombre(barre.montant)) * 100) + " %";
    }
    if (!fiche.prix && balises["product:price:amount"]) poserPrix(fiche, balises["product:price:amount"], balises["product:price:currency"] || balises["og:price:currency"]);
    // Le prix hors taxes des mesures, quand la page donne aussi le prix payé (Papier Tigre, 26 décembre 2026)
    const horsTaxes = nombre(balises["product:pretax_price:amount"] || ""), paye = balises["product:price:amount"];
    if (aUnPrix(paye) && nombre(paye) > horsTaxes && Math.abs(horsTaxes - fiche.montant) < 0.01) poserPrix(fiche, paye, balises["product:price:currency"] || fiche.devise);
    if (!fiche.prix && balises["price"]) poserPrix(fiche, balises["price"], balises["pricecurrency"]);

    // Sans données de produit, le nom vient du titre de partage ou de la page, sans le site ni la marque
    if (nomDuTitre) {
      const noms = [titreSite, site, fiche.marque];
      fiche.nom = nettoyerTitre(balises["og:title"] || "", noms) || nettoyerTitre(titrePage, noms);
    } else {
      fiche.nom = sansSiteALaFin(fiche.nom, [titreSite, site, fiche.marque]);
    }
    // Des balises de mise en forme restées dans le nom (Conforama, 26 décembre 2026)
    fiche.nom = sansRepetition(fiche.nom.replace(/<\/?[a-z][^<>]*>/gi, " ").replace(/\s+/g, " ").trim());

    // La photo
    fiche.image = premier(function (s) { return lireImage(s.image, base); }) || absolue(balises["og:image"] || balises["og:image:secure_url"] || balises["twitter:image"], base);

    // Les corrections propres au site
    const regle = REGLES_SITES[hote] || REGLES_SITES[hote.split(".").slice(-2).join(".")];
    // Les photos d'une liste où figure la photo retenue (la variante, ou la fiche générale de la même
    // couleur), pour les règles qui choisissent parmi elles
    const sansParametres = function (u) { return String(u || "").split("?")[0]; };
    let images = [];
    sources.forEach(function (s) {
      const toutes = liste(s.image).map(function (v) {
        return absolue(typeof v === "string" ? v : v && (v.url || v.contentUrl || v["@id"]), base);
      }).filter(Boolean);
      if (toutes.length > images.length && toutes.some(function (u) { return sansParametres(u) === sansParametres(fiche.image); })) images = toutes;
    });
    const contexte = { images: images, photos: null };
    if (regle) regle(html, fiche, contexte, lien);
    if (contexte.galerie) contexte.photos = contexte.galerie;

    // Les photos de la page, pour choisir celle de l'article (23 novembre 2026) : la photo retenue
    // d'abord, puis les autres de sa liste ou de la galerie, sans doublon, huit au plus
    const vues = {};
    fiche.photos = [fiche.image].concat(contexte.photos || images).filter(function (u) {
      const cle = sansParametres(u);
      if (!u || vues[cle]) return false;
      vues[cle] = true;
      return true;
    }).slice(0, 8);

    // La catégorie, puis le meuble
    const filAriane = ariane.map(function (a) {
      return liste(a.itemListElement).map(function (e) { return chaine(e && (e.name || (e.item && e.item.name))); }).reverse().join(" / ");
    }).join(" / ");
    const declaree = premier(function (s) { return chaine(s.category); });
    const categorie = estLivre ? CATEGORIES[1] : trouverCategorie([declaree, filAriane, fiche.nom, balises["og:title"], titrePage]);
    // La description parle souvent d'autre chose que de l'article : elle propose un meuble, sans l'affirmer
    const devinee = categorie ? null : trouverCategorie([balises["description"]]);
    // « classement » dit si la catégorie a été reconnue ou si le coffre est un repli : l'application iPhone
    // peut alors ranger l'envie dans « À ranger » plutôt que d'affirmer un meuble
    const experience = EXPERIENCES.indexOf(site) !== -1;
    if (categorie && !experience) { fiche.categorie = categorie.cle; fiche.meuble = categorie.meuble; fiche.classement = "reconnu"; }
    else if (devinee && !experience) { fiche.categorie = devinee.cle; fiche.meuble = devinee.meuble; fiche.classement = "repli"; }
    else { fiche.categorie = "autre"; fiche.meuble = "coffre"; fiche.classement = experience ? "reconnu" : "repli"; }
    if (fiche.categorie === "livres" && auteur) fiche.marque = auteur;
    if (fiche.categorie === "livres") fiche.nom = sansAccroche(fiche.nom, fiche.marque);

    // Le nom sans la marque au début, puisqu'elle a son champ (« ZAPA Manteau macey Marron » chez
    // Printemps, le nom chez Merci ; 23 novembre 2026)
    if (fiche.marque && fiche.nom) {
      const marque = fiche.marque.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const reste = fiche.nom.replace(new RegExp("^" + marque + "\\s*[-\u2013|:]?\\s+", "i"), "").trim();
      if (reste) fiche.nom = reste;
    }
    fiche.nom = nomPropre(fiche.nom);
    // La boutique d'une marque s'écrit comme la marque (« Yves Rocher », pas « Yves-rocher »)
    if (fiche.marque && normaliser(fiche.marque).replace(/[^a-z0-9]/g, "") === site.replace(/[^a-z0-9]/g, "")) fiche.boutique = fiche.marque;

    fiche.complet = Boolean(fiche.nom && fiche.marque && fiche.prix && fiche.image);
    // Une page sans produit (une liste, un article retiré qui renvoie ailleurs) ne donne pas de fiche
    if (!fiche.nom || (!produit && !fiche.prix && !fiche.image)) return null;
    // Ni produit déclaré ni prix, sur une page qui ne se dit pas produit : une liste dont l'image de
    // partage est le logo du site (Zara, « Vestes pour femme », 19 novembre 2026)
    if (!produit && !fiche.prix && !/product|book/i.test(balises["og:type"] || "") && !adresseDeProduit(finale || lien)) return null;
    // Le montant lu par une règle de site, qui n'écrit que le texte du prix
    if (fiche.prix && fiche.montant === null) {
      fiche.montant = nombre(fiche.prix.replace(/[^\d,]/g, ""));
      fiche.devise = /€$/.test(fiche.prix) ? "EUR" : capturer(fiche.prix, /([A-Z]{3})$/);
    }
    return fiche;
  }

  // ---------------------------------------------------------------------------------------------
  // La page ouverte (le favori, le menu Partager de Safari)

  // Beaucoup de boutiques ne déclarent qu'un prix : celui du moment (Zalando, Courir) ou celui d'avant la
  // remise. À l'écran, les deux y sont, et l'ancien est barré (retour de Pauline, 23 décembre 2026)
  // « recu » : le lien partagé, quand la page s'est ouverte ailleurs (un lien raccourci)
  function lirePage(page, lien, recu) {
    const fiche = lireProduit(page.documentElement.outerHTML, recu || lien, recu ? lien : undefined);
    if (fiche && fiche.montant && !fiche.prixBarre) {
      try {
        const prix = prixAffiches(page);
        ajouterTva(fiche, prix, hoteDe(lien));
        corrigerPrix(fiche, prix);
      } catch (e) { /* le prix déclaré reste */ }
    }
    return fiche;
  }

  // Le montant collé à sa devise : « 39,95 € », « 1 299 EUR », « 29€95 », « € 45 »
  const MONTANT = /(\d{1,3}(?:[\s.]\d{3})+|\d+)(?:[.,](\d{1,2}))?\s*(?:€|EUR\b)(?:\s*(\d{2})(?!\d))?|€\s*(\d+)(?:[.,](\d{1,2}))?/;

  // Le texte d'un élément, sans les blancs du code de la page (Courir en met cent autour d'un prix)
  function texteEcrit(e) {
    return e.textContent.replace(/\s+/g, " ").trim();
  }

  // « 29,95 € » en est un ; « 29 » ou « ,95 € », non
  function prixEntier(e) {
    const texte = texteEcrit(e);
    return MONTANT.test(texte) && !/^[.,]/.test(texte);
  }

  // Les prix visibles de la page, dans l'ordre : leur montant, leur taille, et s'ils sont barrés
  function prixAffiches(page) {
    const vue = page.defaultView, trouves = [];
    const textes = page.createTreeWalker(page.body, 4);
    while (textes.nextNode()) {
      if (!/\d/.test(textes.currentNode.data)) continue;
      let e = textes.currentNode.parentElement;
      if (!e || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|OPTION|TEXTAREA)$/.test(e.tagName)) continue;
      // Un prix écrit en morceaux (« 29 », « ,95 € ») se lit dans l'élément qui les réunit
      for (let i = 0; i < 2 && e.parentElement && !prixEntier(e) && texteEcrit(e.parentElement).length < 40; i++) e = e.parentElement;
      // L'élément qui réunit un prix entier et autre chose (« 29,95 € -20 % ») ferait doublon
      if (Array.prototype.some.call(e.children, prixEntier)) continue;
      const texte = texteEcrit(e);
      if (texte.length > 40 || (texte.match(/€|\bEUR\b/g) || []).length !== 1) continue;
      // Ni le plus bas des trente derniers jours, ni une livraison, un paiement en plusieurs fois, un prix au litre
      if (/jours|plus bas|m[ée]dian|livraison|gratuit|[ée]co|\d\s?(x|fois)\b|mois|dès|€\s*\/|\/\s*(kg|l|ml|m)\b/i.test(texte)) continue;
      if (!e.getClientRects().length || trouves.some(function (p) { return p.element === e; })) continue;
      const m = texte.match(MONTANT);
      if (!m) continue;
      let barre = /^(avant|ancien prix|prix initial|prix d.origine|au lieu de)\b/i.test(texte);
      for (let x = e, i = 0; x && !barre && i < 5 && texteEcrit(x).length < 80; x = x.parentElement, i++) {
        barre = /^(DEL|S|STRIKE)$/.test(x.tagName) || /line-through/.test(vue.getComputedStyle(x).textDecorationLine);
      }
      trouves.push({ element: e, montant: parseFloat((m[1] || m[4]).replace(/[\s.]/g, "") + "." + (m[2] || m[3] || m[5] || "0")), barre: barre, taille: parseFloat(vue.getComputedStyle(e).fontSize) || 0 });
    }
    return trouves;
  }

  // Etsy déclare le prix sans la TVA et affiche le prix payé (26 décembre 2026). Il ne se calcule pas : il doit
  // être écrit sur la page, et le prix déclaré ne pas y être
  function ajouterTva(fiche, prix, hote) {
    if (hote !== "etsy.com" || fiche.devise !== "EUR") return;
    const affiche = function (montant) { return prix.find(function (p) { return !p.barre && Math.abs(p.montant - montant) < 0.011; }); };
    const paye = affiche(fiche.montant * 1.2);
    if (paye && !affiche(fiche.montant)) poserPrix(fiche, paye.montant, "EUR");
  }

  // Le prix barré et le prix du moment sont dans le même bloc, et l'un des deux est le prix déclaré : sans
  // cela rien ne change, pour ne jamais prendre le prix d'un article voisin
  function corrigerPrix(fiche, prix) {
    if (fiche.devise !== "EUR") return;
    const egal = function (p) { return Math.abs(p.montant - fiche.montant) < 0.005; };
    const plusGrand = function (a, b) { return b.taille > a.taille ? b : a; };
    const courants = prix.filter(function (p) { return !p.barre && egal(p); });
    const anciens = prix.filter(function (p) { return p.barre && egal(p); });
    const depart = courants.length ? courants.reduce(plusGrand) : anciens[0];
    if (!depart) return;
    // Un prix va avec celui de l'autre genre le plus proche de lui : le barré d'un voisin a déjà le sien
    const vaAvec = function (p) {
      let b = p.element.parentElement;
      while (b && !prix.some(function (q) { return q.barre !== p.barre && b.contains(q.element); })) b = b.parentElement;
      return Boolean(b) && b.contains(depart.element);
    };
    for (let bloc = depart.element.parentElement, i = 0; bloc && i < 6 && bloc.tagName !== "BODY"; bloc = bloc.parentElement, i++) {
      const dedans = prix.filter(function (p) { return bloc.contains(p.element); });
      const autres = dedans.filter(function (p) { return p.barre !== depart.barre && (depart.barre ? p.montant < depart.montant : p.montant > depart.montant) && vaAvec(p); });
      // Deux prix du même genre : c'est une liste d'articles
      if (dedans.some(function (p) { return p.barre === depart.barre && !egal(p) && (p.barre || p.taille >= depart.taille); }) && !(depart.barre && autres.length)) return;
      if (!autres.length) continue;
      const montants = autres.map(function (p) { return p.montant; });
      if (depart.barre) {
        poserPrix(fiche, autres.reduce(plusGrand).montant, fiche.devise, depart.montant);
      } else if (montants.every(function (m) { return m === montants[0]; })) {
        poserPrix(fiche, fiche.montant, fiche.devise, montants[0]);
      }
      return;
    }
  }

  const api = { VERSION: VERSION, nomPropre: nomPropre, lireProduit: lireProduit, lirePage: lirePage, articleDisparu: articleDisparu, nomDuReseau: nomDuReseau, boutiqueRetiree: boutiqueRetiree, RETIREES: RETIREES, lienCanonique: lienCanonique, nettoyerLien: nettoyerLien, nomBoutique: nomBoutique, nombre: nombre, formaterPrix: formaterPrix, trouverCategorie: trouverCategorie, CATEGORIES: CATEGORIES, PLATEFORMES: PLATEFORMES };
  racine.TinyMoteur = api;
  if (typeof module === "object" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
