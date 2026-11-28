/* Work pages: commit ledger, per-project sparklines, phone tabs, e1RM.
   Data comes from js/ledger-data.js (scripts/build_ledger.py). */
(function () {
    'use strict';

    var NS = 'http://www.w3.org/2000/svg';
    var L = window.LEDGER;
    var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

    function el(name, attrs) {
        var node = document.createElementNS(NS, name);
        for (var k in attrs) { node.setAttribute(k, attrs[k]); }
        return node;
    }

    function fmtWeek(iso) {
        var p = iso.split('-');
        return MONTHS[+p[1] - 1] + ' ' + (+p[2]);
    }

    /* ---- Figures pulled from the ledger, so the copy can't drift ---- */
    function fillFigures() {
        if (!L) { return; }
        var byKey = {};
        L.projects.forEach(function (p) { byKey[p.key] = p; });
        document.querySelectorAll('[data-ledger]').forEach(function (node) {
            var path = node.getAttribute('data-ledger').split('.');
            var v = path.length === 1 ? L[path[0]] : (byKey[path[0]] || {})[path[1]];
            if (path[0] === 'projects') { v = L.projects.length; }
            if (v !== undefined) { node.textContent = Number(v).toLocaleString('en-US'); }
        });
    }

    /* ---- The year band ---- */
    function drawLedger() {
        var host = document.querySelector('[data-ledger-chart]');
        if (!host || !L) { return; }
        var n = L.weeks.length;
        var W = 1040, H = 190, base = 160, step = W / n, bw = Math.max(4, step - 5);
        var totals = L.weeks.map(function (_, i) {
            return L.projects.reduce(function (s, p) { return s + p.weeks[i]; }, 0);
        });
        var max = Math.max.apply(null, totals);
        var unit = (base - 8) / max;

        var svg = el('svg', {
            viewBox: '0 0 ' + W + ' ' + H, 'class': 'ledger-svg', role: 'img',
            'aria-label': L.total + ' commits across ' + L.projects.length +
                ' projects, by week. The largest share is one app, ARISE.'
        });
        svg.appendChild(el('line', { x1: 0, x2: W, y1: base + 0.5, y2: base + 0.5, 'class': 'base' }));

        var lastMonth = -1;
        L.weeks.forEach(function (iso, i) {
            var x = i * step + (step - bw) / 2;
            var g = el('g', { 'class': 'wk', 'data-i': i });
            var y = base;
            L.projects.forEach(function (p) {
                var c = p.weeks[i];
                if (!c) { return; }
                var h = Math.max(2, c * unit);
                y -= h;
                g.appendChild(el('rect', {
                    x: x.toFixed(1), y: y.toFixed(1), width: bw.toFixed(1),
                    height: (h - 1).toFixed(1), 'data-key': p.key
                }));
                y -= 0;
            });
            g.appendChild(el('rect', { x: (i * step).toFixed(1), y: 0, width: step.toFixed(1), height: base, 'class': 'hit' }));
            svg.appendChild(g);

            var m = +iso.split('-')[1] - 1;
            if (m !== lastMonth && +iso.split('-')[2] <= 7) {
                var t = el('text', { x: x.toFixed(1), y: base + 20 });
                t.textContent = MONTHS[m];
                svg.appendChild(t);
            }
            lastMonth = m;
        });
        host.appendChild(svg);

        var tip = document.createElement('div');
        tip.className = 'ledger-tip';
        host.appendChild(tip);

        function show(i) {
            var rows = L.projects.filter(function (p) { return p.weeks[i]; })
                .map(function (p) { return p.name + ' ' + p.weeks[i]; });
            tip.innerHTML = '<b>Week of ' + fmtWeek(L.weeks[i]) + '</b>' +
                (rows.length ? rows.join(' &middot; ') : 'Quiet week');
            var r = host.getBoundingClientRect();
            var x = (i + 0.5) * step / W * r.width;
            var half = tip.offsetWidth / 2;
            x = Math.min(Math.max(x, half), r.width - half);
            var top = (base - totals[i] * unit) / H * r.height;
            tip.style.left = x + 'px';
            tip.style.top = Math.max(top, 8) + 'px';
            tip.classList.add('is-on');
        }
        svg.addEventListener('pointermove', function (e) {
            var g = e.target.closest('.wk');
            if (g) { show(+g.getAttribute('data-i')); }
        });
        svg.addEventListener('pointerleave', function () { tip.classList.remove('is-on'); });

        /* Hovering a project row lights its weeks in the band */
        document.addEventListener('pointerover', function (e) {
            var row = e.target.closest('[data-project]');
            var key = row && row.getAttribute('data-project');
            svg.classList.toggle('is-focus', !!key);
            svg.querySelectorAll('rect[data-key]').forEach(function (r) {
                r.classList.toggle('is-on', r.getAttribute('data-key') === key);
            });
        });
    }

    /* ---- One sparkline per project row ---- */
    function drawSparks() {
        if (!L) { return; }
        var byKey = {};
        L.projects.forEach(function (p) { byKey[p.key] = p; });
        document.querySelectorAll('[data-spark]').forEach(function (host) {
            var p = byKey[host.getAttribute('data-spark')];
            if (!p) { return; }
            var n = p.weeks.length, W = 200, H = 34, step = W / n;
            var max = Math.max.apply(null, p.weeks);
            var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, 'class': 'spark', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
            p.weeks.forEach(function (c, i) {
                var h = c ? Math.max(2, c / max * (H - 2)) : 1;
                svg.appendChild(el('rect', {
                    x: (i * step).toFixed(2), y: (H - h).toFixed(2),
                    width: Math.max(1.5, step - 1.5).toFixed(2), height: h.toFixed(2),
                    opacity: c ? 1 : 0.35
                }));
            });
            host.insertBefore(svg, host.firstChild);
        });
    }

    /* ---- Phone tabs ---- */
    function wireDevice() {
        document.addEventListener('click', function (e) {
            var tab = e.target.closest('[data-screen]');
            if (!tab) { return; }
            var device = tab.closest('[data-device]');
            var name = tab.getAttribute('data-screen');
            device.querySelectorAll('[data-screen]').forEach(function (t) {
                t.setAttribute('aria-selected', String(t === tab));
            });
            device.querySelectorAll('[data-screen-img]').forEach(function (img) {
                img.classList.toggle('is-on', img.getAttribute('data-screen-img') === name);
            });
            var note = device.querySelector('[data-screen-note]');
            if (note) { note.textContent = tab.getAttribute('data-note') || ''; }
        });
    }

    /* ---- e1RM, the same formula the backend runs on every set ---- */
    function wireCalc() {
        var calc = document.querySelector('[data-calc]');
        if (!calc) { return; }
        var w = calc.querySelector('[data-calc-weight]');
        var r = calc.querySelector('[data-calc-reps]');
        var out = calc.querySelector('[data-calc-out]');
        var line = calc.querySelector('[data-calc-line]');
        function run() {
            var weight = parseFloat(w.value), reps = parseInt(r.value, 10);
            if (!(weight > 0) || !(reps > 0)) { out.textContent = '—'; line.textContent = 'Enter a weight and a rep count.'; return; }
            var e1rm = reps === 1 ? weight : weight * (1 + reps / 30);
            out.textContent = e1rm.toFixed(1);
            line.textContent = weight + ' × ' + reps + ' is worth an estimated one-rep max of ' +
                e1rm.toFixed(1) + '. Beat your best on that number and the app calls it a PR.';
        }
        calc.addEventListener('input', run);
        run();
    }

    document.addEventListener('DOMContentLoaded', function () {
        fillFigures();
        drawLedger();
        drawSparks();
        wireDevice();
        wireCalc();
    });
})();
