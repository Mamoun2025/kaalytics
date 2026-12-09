// Thème Kaalytics 2026 : état de la barre au défilement (v3, 09/12/2026), seul maître de cet état.
// - navbar--capsule dès qu'on quitte le haut : la capsule de verre se forme, un éclat la traverse une fois ;
// - navbar--loin après le premier écran : le contact flottant apparaît ;
// - à la souris, un reflet suit le curseur le long de l'arête de la capsule (transform seulement, une fois par image).
// La barre ne se cache plus : l'ancien masquage au défilement coupait l'effet avant sa fin (Mamoun, 09/12).
(function () {
    'use strict';

    var SEUIL_CAPSULE = 24;
    var souris = window.matchMedia('(hover: hover) and (pointer: fine)');
    var nav = null;
    var verre = null;
    var reflet = null;
    var etat = { capsule: null, loin: null };
    var defilementEnAttente = false;
    var refletEnAttente = false;
    var curseurX = 0;

    function creer(classe, parent) {
        var el = document.createElement('span');
        el.className = classe;
        el.setAttribute('aria-hidden', 'true');
        parent.appendChild(el);
        return el;
    }

    function preparer() {
        nav = document.querySelector('.navbar');
        var conteneur = nav && nav.querySelector('.navbar__container');
        if (!conteneur || conteneur.querySelector('.navbar__verre')) return;
        verre = creer('navbar__verre', conteneur);
        creer('navbar__eclat', verre);
        reflet = creer('navbar__reflet', verre);
        nav.addEventListener('pointermove', suivreCurseur, { passive: true });
        nav.addEventListener('pointerleave', function () { nav.classList.remove('navbar--reflet'); });
    }

    function basculer(cle, classe, valeur) {
        if (etat[cle] === valeur) return;
        etat[cle] = valeur;
        nav.classList.toggle(classe, valeur);
    }

    function peindre() {
        defilementEnAttente = false;
        if (!verre) preparer();
        if (!nav) return;
        var y = window.scrollY;
        basculer('capsule', 'navbar--capsule', y > SEUIL_CAPSULE);
        basculer('loin', 'navbar--loin', y > window.innerHeight * 0.85);
        if (!etat.capsule) nav.classList.remove('navbar--reflet');
    }

    function demander() {
        if (defilementEnAttente) return;
        defilementEnAttente = true;
        requestAnimationFrame(peindre);
    }

    function suivreCurseur(e) {
        if (!souris.matches || !etat.capsule || e.pointerType !== 'mouse' || !reflet) return;
        curseurX = e.clientX;
        if (refletEnAttente) return;
        refletEnAttente = true;
        requestAnimationFrame(function () {
            refletEnAttente = false;
            var boite = verre.getBoundingClientRect();
            var x = curseurX - boite.left - reflet.offsetWidth / 2;
            reflet.style.transform = 'translate3d(' + x.toFixed(1) + 'px,0,0)';
            nav.classList.add('navbar--reflet');
        });
    }

    window.addEventListener('scroll', demander, { passive: true });
    window.addEventListener('resize', demander, { passive: true });
    window.addEventListener('navbarLoaded', demander);
    document.addEventListener('DOMContentLoaded', demander);
    demander();
})();
