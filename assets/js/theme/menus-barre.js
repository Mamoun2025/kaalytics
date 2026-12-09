// Menus déroulants de la barre (Modules, Industries, Ressources) : un seul comportement pour la souris, le doigt et le clavier.
// Demande de Mamoun du 09/12/2026 : sur tablette, toucher « Modules » ajoutait #modules à l'adresse et faisait sauter la page.
// - souris : ouverture au survol, fermeture à la sortie (petit délai pour le trajet vers le panneau) ;
// - doigt et clavier : le bouton ouvre et referme ; Échap, un toucher ailleurs ou le focus qui sort referment.
// L'état est porté par la classe is-ouvert et aria-expanded ; le CSS n'ouvre plus rien au survol.
(function () {
    'use strict';

    var DELAI_SORTIE = 140;
    var ouvert = null;
    var minuterie = null;

    function bouton(menu) { return menu.querySelector('.navbar__link--dropdown'); }

    function fermer(menu, rendreLeFocus) {
        if (!menu) return;
        menu.classList.remove('is-ouvert');
        var b = bouton(menu);
        if (b) b.setAttribute('aria-expanded', 'false');
        if (ouvert === menu) ouvert = null;
        if (rendreLeFocus && b) b.focus();
    }

    function ouvrir(menu) {
        clearTimeout(minuterie);
        if (ouvert && ouvert !== menu) fermer(ouvert);
        menu.classList.add('is-ouvert');
        var b = bouton(menu);
        if (b) b.setAttribute('aria-expanded', 'true');
        ouvert = menu;
    }

    function brancher(menu) {
        var b = bouton(menu);
        if (!b || menu.dataset.branche) return;
        menu.dataset.branche = '1';
        var dernierPointeur = '';

        menu.addEventListener('pointerenter', function (e) {
            if (e.pointerType === 'mouse') ouvrir(menu);
        });
        menu.addEventListener('pointerleave', function (e) {
            if (e.pointerType !== 'mouse') return;
            clearTimeout(minuterie);
            minuterie = setTimeout(function () { fermer(menu); }, DELAI_SORTIE);
        });
        b.addEventListener('pointerdown', function (e) { dernierPointeur = e.pointerType; });
        b.addEventListener('click', function (e) {
            e.preventDefault();
            // À la souris, le survol a déjà ouvert : un clic ne doit pas refermer sous le curseur.
            if (dernierPointeur === 'mouse' && menu.classList.contains('is-ouvert')) return;
            dernierPointeur = '';
            if (menu.classList.contains('is-ouvert')) fermer(menu); else ouvrir(menu);
        });
        menu.addEventListener('focusout', function (e) {
            if (!menu.contains(e.relatedTarget)) fermer(menu);
        });
    }

    function preparer() {
        document.querySelectorAll('.navbar .navbar__dropdown').forEach(brancher);
    }

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && ouvert) fermer(ouvert, true);
    });
    document.addEventListener('click', function (e) {
        if (ouvert && !ouvert.contains(e.target)) fermer(ouvert);
    });
    // La barre est injectée par navbar-loader.js, qui annonce son arrivée.
    window.addEventListener('navbarLoaded', preparer);
    preparer();
})();
