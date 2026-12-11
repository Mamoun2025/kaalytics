---
name: refonte-design-site
description: Refonte visuelle de kaalytics.com (thème, accueil, visuels d'en-tête) sur une branche, avec contrôle avant chaque lien. À utiliser pour toute demande de design, de maquette ou de changement de thème sur le site.
---

# Refonte du design de kaalytics.com

Méthode rodée le 28/11/2026 (branche `refonte/maquette-accueil`). Rien sur main sans l'accord de Mamoun.

## Étapes

1. **Tour avant** : `lourd python3 -m scripts.design.tour --sortie DIR` (101 pages, 4 largeurs, captures et mesures).
2. **Maquette** : à part dans `docs/design/<nom>/`, chemins ABSOLUS (`/docs/design/<nom>/…`), sinon 404 sur Vercel.
3. **Thème** : `python3 -m scripts.design.theme` (recolore styles et SVG, branche `assets/css/theme/*` sur chaque page ;
   idempotent ; `--verifier` en contrôle). Daedalia exclue (garde son bleu), `hero-film.css` intact.
4. **Visuels d'en-tête** : `studio etalonner --marque kaalytics --sortie DIR <images>` puis
   `python3 -m scripts.design.visuels --sources DIR` (table page → visuel dans `visuels.py`).
5. **Tour après** et comparaison des mesures (erreurs, absents, débordements, bords gauches, couleurs).
6. **Contrôle avant tout lien**, sur l'adresse EN LIGNE : `python3 -m scripts.design.controle <URL> --sortie DIR`
   (404, erreurs, débordement, fluidité processeur x4). Un chemin du dépôt (`index.html`) est servi en local.
7. **Ergonomie** (téléphones 360/390/412, tablette 11 pouces 800x1280 et 1280x800, ordinateur 1440/1920) :
   `lourd python3 -m scripts.design.ergonomie --sortie DIR` ; corrections à la racine dans `assets/css/theme/ergonomie.css`.
8. Commit par lots, fichiers nommés (`git add -A` bloqué), tests verts, page de suivi republiée.

## Règles de performance (leçon de la v1 à 6 images/s)

Aucun filtre (`blur`, `drop-shadow`, `backdrop-filter`), aucun `mix-blend-mode`, aucune section bloquée à l'écran,
pas de défilement adouci. On anime `transform` et `opacity`, une fois, déclenché à l'entrée dans l'écran.

## Pièges connus

- L'ancien hero (`_hero-premium.css`) cache `.hero__title-highlight` (`opacity: 0`) et interdit tout fond en `!important` :
  remplacer son animation le laisse invisible. Le raccourci `background … !important` remet aussi `background-clip`.
- Sélecteurs génériques type `[class*="highlight"]` : ils touchent des blocs entiers (`accordion-item__highlight`, 134 fois).
- Ne pas animer une variable CSS sur la barre ni une position (`left`) à chaque défilement : tout recalculer coûte
  15 points d'images lentes. Ajouter de vrais éléments (`will-change: transform`) et ne changer que `transform`.
- Fonds pleine largeur qui glissent : fondu cuit dans l'image (canal alpha), jamais de `mask-image` sur un élément qui bouge.
- Visuels du Studio déjà générés AVANT d'en créer : `~/VI.Studio/projets/20261121-*`, `20261122-modules`.

## Suivi

Page artefact : https://claude.ai/artifact/MjYJZQnAjsEK3MUb4FQz3v (source `docs/design/page/`).
Aperçu : https://kaalytics-git-refonte-maquette-accueil-mamoun2025s-projects.vercel.app

## Barre de navigation (v3, 09/12/2026)

- Gabarits `components/navbar/navbar(.en).html` ; chargeur `navbar-loader.js` (panneau du téléphone, langue) ;
  défilement `assets/js/theme/navigation.js` (seul maître de l'état : `navbar--capsule`, `navbar--loin`, reflet) ;
  menus déroulants `assets/js/theme/menus-barre.js` (classe `is-ouvert`, aucun survol en CSS).
- Téléphone (sous 460 px) : menu en feuille qui monte du bas (variante C choisie par Mamoun le 09/12, banc d'essai
  `docs/design/menu/`), tuiles et listes qui glissent (`assets/js/theme/menu-feuille.js`), bouton aux quatre briques.
- Styles : `theme/navigation.css` (barre, verre), `navigation-panneau.css` (téléphone), `contact-flottant.css`, `menus.css`.
- Seuils (Mamoun, 09/12 : sections en haut le plus longtemps possible) : 740+ nom, liens, langue ; 600-739 nom et liens ;
  460-599 liens seuls centrés ; sous 460 nom et menu. Mesurés en français (liens 358 px à 0,84 rem, nom 110, langue 52).
  Pas de bouton d'appel dans la barre (Mamoun) : pastille flottante. Menu ouvert : barre au-dessus des cookies.
- La barre ne se cache jamais (le masquage coupait l'effet). Flou toléré sur la capsule et la pastille seulement.
- Vérification : `lourd python3 <script>` avec `scripts.design.serveur_local.demarrer` (adresses sans .html), captures
  barre seule (clip 110 px de haut) à 1920/1440/1100/900/800/768/767/390/360, toucher des menus, menu ouvert avec cookies.

## Piège : versions de cache dans theme.py

`BRANCHEMENT` de `scripts/design/theme.py` peut être en retard sur les pages (09/12 : boutons v10 et ergonomie v8 dans les
pages, v9 et v7 dans le script) : le lancer rétrograde alors des feuilles. Avant : recenser les `?v=` des pages
(`git show HEAD:<page>`), caler le script dessus, puis monter seulement ce qu'on change. Après : `versions_cache.py`.

## Images en HD (Mamoun, 09/12/2026 : « HD partout dans le site, Ultra HD même »)

- Mesure : `lourd python3 scripts/design/nettete.py DIR [pages]` (ordinateur 1920 à 150 %, téléphone densité 3 ;
  facteur > 1 = image agrandie par le navigateur, donc floue). À lancer avant toute mise en ligne d'images.
- Export : `scripts/design/webp_hd.py` (cwebp qualité 94, -sharp_yuv ; à 85 les dégradés sombres font des pavés).
- En-têtes : `python3 -m scripts.design.visuels --sources ~/VI.Studio/projets/20261209-hd-kaalytics/sources/visuels`
  (pleine définition + 1280/1920, srcset, sizes 250vw sur téléphone). Fonds de l'accueil : `python3 -m scripts.design.fonds_hd`.
- Jamais d'export plus petit que la source. Toujours changer `VERSION` (?v=) : /assets est en cache un an.
- Étalonnage du site à reproduire sur un original : régression couleur apprise sur les deux images (écart < 2/255).
- Ultra HD (x2 par IA, film 3840) : commande au Studio, `~/VI.Studio/projets/20261209-hd-kaalytics/COMMANDE-ultra-hd.md`.
- Contrôle en ligne : seulement après avoir vu la nouvelle version servie (attendre un marqueur, ex. le nouveau `?v=`,
  dans la page), dans la même chaîne `&&` que la publication ; sinon on contrôle l'ancienne production (F013, 09/12).

## Miniatures du blog (11/12/2026, 25 min de la livraison à la production)

1. Studio : PNG 16:9 étalonnés, nommés `<slug de l'article>.png`, dans un dossier `livraison/`.
2. `lourd python3 -m scripts.design.blog_index --miniatures <dossier>` : export 2560/1280/640 et reconstruction des
   index FR/EN. Pour un réexport, passer d'abord `VERSION` à la valeur suivante dans `blog_index.py` (cache d'un an).
3. Netteté : ne jamais lire `naturalWidth` d'une image à srcset (corrigée de la densité). Utiliser `nettete.py`, ou
   largeur du fichier `currentSrc` ÷ (largeur affichée × devicePixelRatio).
4. `versions_cache.py`, pytest, branche → préversion (`controle`), puis main → production (`controle` FR et EN).
