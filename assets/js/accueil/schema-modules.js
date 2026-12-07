// Accueil · Architecture : liaisons courbes du schéma des modules (systèmes → plateforme → équipes).
// Tracées en SVG d'après la position réelle des cartes, retracées au redimensionnement.
(function () {
    'use strict';
    var NS = 'http://www.w3.org/2000/svg';

    function chemin(svg, d, classe) {
        var p = document.createElementNS(NS, 'path');
        p.setAttribute('d', d);
        p.setAttribute('class', classe);
        svg.appendChild(p);
    }

    function horizontale(x1, y1, x2, y2) {
        var mx = (x1 + x2) / 2;
        return 'M' + x1 + ',' + y1 + ' C' + mx + ',' + y1 + ' ' + mx + ',' + y2 + ' ' + x2 + ',' + y2;
    }

    function verticale(x1, y1, x2, y2) {
        var my = (y1 + y2) / 2;
        return 'M' + x1 + ',' + y1 + ' C' + x1 + ',' + my + ' ' + x2 + ',' + my + ' ' + x2 + ',' + y2;
    }

    function dessiner(schema) {
        var svg = schema.querySelector('.schema__liens');
        var centreEl = schema.querySelector('.schema__centre');
        if (!svg || !centreEl) return;
        while (svg.firstChild) svg.removeChild(svg.firstChild);
        var base = schema.getBoundingClientRect();
        function boite(el) {
            var b = el.getBoundingClientRect();
            return { l: b.left - base.left, r: b.right - base.left, t: b.top - base.top, b: b.bottom - base.top, cy: b.top - base.top + b.height / 2 };
        }
        var centre = boite(centreEl);
        var sources = Array.prototype.map.call(schema.querySelectorAll('.schema__col--sources .schema__carte'), boite);
        var equipes = Array.prototype.map.call(schema.querySelectorAll('.schema__col--equipes .schema__carte'), boite);
        if (!sources.length || !equipes.length) return;

        if (getComputedStyle(schema).gridTemplateColumns.split(' ').length === 1) {
            var bas = Math.max.apply(null, sources.map(function (s) { return s.b; }));
            var haut = Math.min.apply(null, equipes.map(function (e) { return e.t; }));
            [0.3, 0.5, 0.7].forEach(function (f) {
                var x = centre.l + (centre.r - centre.l) * f;
                var d = verticale(x, bas + 6, x, centre.t - 4);
                chemin(svg, d, 'entree');
                chemin(svg, d, 'flot');
                chemin(svg, verticale(x, centre.b + 4, x, haut - 6), 'sortie');
            });
            return;
        }
        var pas = (centre.b - centre.t) / (sources.length + 1);
        sources.forEach(function (s, i) {
            var d = horizontale(s.r + 4, s.cy, centre.l - 2, centre.t + pas * (i + 1));
            chemin(svg, d, 'entree');
            chemin(svg, d, 'flot');
        });
        var pasE = (centre.b - centre.t) / (equipes.length + 1);
        equipes.forEach(function (e, i) {
            chemin(svg, horizontale(centre.r + 2, centre.t + pasE * (i + 1), e.l - 4, e.cy), 'sortie');
        });
    }

    function tout() {
        Array.prototype.forEach.call(document.querySelectorAll('.accueil .schema'), dessiner);
    }

    var attente;
    window.addEventListener('resize', function () {
        cancelAnimationFrame(attente);
        attente = requestAnimationFrame(tout);
    });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(tout);
    window.addEventListener('load', tout);
    tout();
})();
