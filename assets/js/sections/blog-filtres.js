// Index du blog : les boutons de rubrique filtrent les cartes (ils ne faisaient rien avant le 10/12/2026).
(function () {
    'use strict';
    var grille = document.querySelector('.blog__grid');
    var boutons = document.querySelectorAll('.filter-btn[data-filtre]');
    if (!grille || !boutons.length) return;
    var vide = document.createElement('p');
    vide.className = 'blog__vide';
    vide.hidden = true;
    vide.textContent = document.documentElement.lang === 'en' ? 'No article in this category yet.' : 'Aucun article dans cette rubrique pour l’instant.';
    grille.appendChild(vide);

    function filtrer(rubrique) {
        var visibles = 0;
        grille.querySelectorAll('.blog-card').forEach(function (carte) {
            var garde = !rubrique || carte.dataset.category === rubrique;
            carte.hidden = !garde;
            if (garde) visibles++;
        });
        vide.hidden = visibles > 0;
        boutons.forEach(function (b) {
            var actif = b.dataset.filtre === rubrique;
            b.classList.toggle('filter-btn--active', actif);
            b.setAttribute('aria-pressed', String(actif));
        });
    }
    boutons.forEach(function (b) {
        b.setAttribute('type', 'button');
        b.addEventListener('click', function () { filtrer(b.dataset.filtre); });
    });
    filtrer('');
})();
