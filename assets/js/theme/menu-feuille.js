// Menu du téléphone en feuille qui monte du bas (variante C choisie par Mamoun le 09/12/2026).
// L'ouverture, la fermeture, Échap et le piège du focus restent dans navbar-loader.js ; ce fichier gère seulement le
// passage d'une tuile (Modules, Industries, Ressources) à sa liste, qui glisse à la place, et le retour.
// Les vues masquées portent inert : ni le doigt ni le clavier ne les atteignent.
(function () {
    'use strict';

    function vues(feuille) {
        return {
            accueil: feuille.querySelector('.feuille__vue--accueil'),
            details: feuille.querySelectorAll('.feuille__vue--detail'),
        };
    }

    function montrer(feuille, cle, focaliser) {
        var v = vues(feuille);
        var tuile = cle ? null : feuille.querySelector('.feuille__tuile[aria-expanded="true"]');
        feuille.dataset.vue = cle || '';
        v.accueil.inert = Boolean(cle);
        v.details.forEach(function (d) { d.inert = d.id !== 'feuille-' + cle; });
        feuille.querySelectorAll('.feuille__tuile[data-feuille]').forEach(function (t) {
            t.setAttribute('aria-expanded', String(t.dataset.feuille === cle));
        });
        if (focaliser === false) return;
        if (cle) {
            var retour = feuille.querySelector('#feuille-' + cle + ' .feuille__retour');
            if (retour) retour.focus({ preventScroll: true });
        } else if (tuile) {
            tuile.focus({ preventScroll: true });
        }
    }

    function brancher() {
        var feuille = document.querySelector('.navbar__mobile-menu .feuille');
        if (!feuille || feuille.dataset.branche) return;
        feuille.dataset.branche = '1';
        feuille.addEventListener('click', function (e) {
            var tuile = e.target.closest('.feuille__tuile[data-feuille]');
            if (tuile) { montrer(feuille, tuile.dataset.feuille); return; }
            if (e.target.closest('.feuille__retour')) montrer(feuille, '');
        });
        // Chaque ouverture repart des tuiles.
        var bouton = document.querySelector('.navbar__mobile-toggle');
        if (bouton) bouton.addEventListener('click', function () {
            if (feuille.dataset.vue) montrer(feuille, '', false);
        });
    }

    window.addEventListener('navbarLoaded', brancher);
    brancher();
})();
