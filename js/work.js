/* Work pages: commit ledger, per-project sparklines, tap-through phone, e1RM.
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
            'aria-label': L.total + ' commits across every project, by week. The largest share is one app, ARISE.'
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
            var half = Math.min(tip.offsetWidth, r.width) / 2;
            x = Math.max(half, Math.min(x, r.width - half));
            var top = (base - totals[i] * unit) / H * r.height;
            tip.style.left = x + 'px';
            tip.style.top = Math.max(top, 8) + 'px';
            tip.classList.add('is-on');
        }
        function onPoint(e) {
            var g = e.target.closest('.wk');
            if (g) { show(+g.getAttribute('data-i')); }
        }
        svg.addEventListener('pointermove', onPoint);
        svg.addEventListener('pointerdown', onPoint);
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

    /* ---- The phone: real captures, real navigation, real scrolling ----
       Each screen is one full-length capture inside a scroll area. The top
       chrome and the tab bar stay put above it, as they do in the app.
       Tap targets are measured on the captures (scripts/build_proto.py).
       Tabs cross-fade, drilling in pushes from the right, going back pops. */
    function wireProto() {
        var P = window.ARISE_PROTO;
        var hosts = document.querySelectorAll('[data-proto]');
        if (!P || !hosts.length) { return; }

        function place(node, r) {
            node.style.left = r.x + '%'; node.style.top = r.y + '%';
            node.style.width = r.w + '%'; node.style.height = r.h + '%';
        }

        function hotspot(h) {
            var b = document.createElement('button');
            b.type = 'button';
            b.className = 'proto-hot';
            b.setAttribute('data-to', h.to);
            b.setAttribute('aria-label', h.l);
            place(b, h);
            return b;
        }

        function capture(key, title) {
            var img = document.createElement('img');
            img.src = P.base + key + '.webp';
            img.alt = title;
            img.decoding = 'async';
            img.draggable = false;
            return img;
        }

        hosts.forEach(function (host) {
            var screen = host.querySelector('[data-proto-screen]');
            var label = host.querySelector('[data-proto-label]');
            var stack = [];
            var layers = {};
            var current = null;
            var busy = false;
            var nudged = false;

            function build(key) {
                var def = P.screens[key];
                var wrap = document.createElement('div');
                wrap.className = 'proto-layer';
                wrap.setAttribute('data-key', key);

                var scroll = document.createElement('div');
                scroll.className = 'proto-scroll';
                var page = document.createElement('div');
                page.className = 'proto-page';
                page.style.aspectRatio = '1 / ' + def.r;
                page.appendChild(capture(key, 'ARISE app, ' + def.t + ' screen'));
                scroll.appendChild(page);
                wrap.appendChild(scroll);

                /* fixed chrome: the top of the same capture, held in place */
                var fixed = document.createElement('div');
                fixed.className = 'proto-fixed';
                if (def.top > 0) {
                    var top = document.createElement('div');
                    top.className = 'proto-top';
                    top.style.height = def.top + '%';
                    top.appendChild(capture(key, ''));
                    fixed.appendChild(top);
                }
                if (def.tab) {
                    var bar = document.createElement('img');
                    bar.className = 'proto-tabbar';
                    bar.src = P.base + 'tabbar-' + def.tab + '.webp';
                    bar.alt = '';
                    bar.draggable = false;
                    place(bar, P.bar);
                    fixed.appendChild(bar);
                    P.items.forEach(function (it) { if (it.to !== key) { fixed.appendChild(hotspot(it)); } });
                }
                def.hot.forEach(function (h) { (h.f ? fixed : page).appendChild(hotspot(h)); });
                wrap.appendChild(fixed);

                screen.appendChild(wrap);
                return { wrap: wrap, scroll: scroll };
            }

            function layer(key) {
                return layers[key] || (layers[key] = build(key));
            }

            function preload(key) {
                var def = P.screens[key];
                def.hot.concat(def.tab ? P.items : []).forEach(function (h) {
                    if (!layers[h.to]) { var i = new Image(); i.src = P.base + h.to + '.webp'; }
                });
            }

            /* the first scrollable screen moves a little by itself, once */
            function nudge(l) {
                if (nudged || l.scroll.scrollHeight <= l.scroll.clientHeight + 4) { return; }
                if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }
                nudged = true;
                window.setTimeout(function () {
                    if (l.scroll.scrollTop === 0) { l.scroll.scrollTo({ top: 46, behavior: 'smooth' }); }
                    window.setTimeout(function () {
                        if (l.scroll.scrollTop <= 60) { l.scroll.scrollTo({ top: 0, behavior: 'smooth' }); }
                    }, 650);
                }, 900);
            }

            function go(key, initial) {
                if (!P.screens[key] || key === current || busy) { return; }
                var isRoot = P.roots.indexOf(key) !== -1;
                var backIdx = stack.lastIndexOf(key);
                var isBack = backIdx !== -1 && backIdx < stack.length - 1;
                var mode = initial ? 'none' : isBack ? 'pop' : isRoot ? 'fade' : 'push';
                if (isBack) { stack = stack.slice(0, backIdx + 1); }
                else if (isRoot) { stack = [key]; }
                else { stack.push(key); }
                var hadFocus = screen.contains(document.activeElement);

                var next = layer(key);
                var prev = current && layers[current];
                if (!isBack) { next.scroll.scrollTop = 0; }
                next.wrap.className = 'proto-layer is-in is-' + mode;
                if (prev) { prev.wrap.className = 'proto-layer is-out is-' + mode; }
                current = key;
                if (label) { label.textContent = P.screens[key].t; }
                host.classList.toggle('is-deep', key !== P.start);
                busy = !initial;
                window.setTimeout(function () {
                    if (prev) { prev.wrap.className = 'proto-layer'; }
                    next.wrap.className = 'proto-layer is-on';
                    busy = false;
                    if (hadFocus) { screen.focus({ preventScroll: true }); }
                    preload(key);
                    if (!initial || host.hasAttribute('data-proto-nudge')) { nudge(next); }
                }, initial ? 0 : 380);
            }

            host.addEventListener('click', function (e) {
                var hot = e.target.closest('.proto-hot');
                if (hot) {
                    host.classList.add('is-touched');
                    go(hot.getAttribute('data-to'));
                    return;
                }
                if (e.target.closest('[data-proto-reset]')) { go(P.start); return; }
                if (e.target.closest('[data-proto-screen]')) {
                    /* a miss: show where the taps are, like any prototype */
                    host.classList.remove('is-flash');
                    void host.offsetWidth;
                    host.classList.add('is-flash');
                }
            });
            screen.addEventListener('scroll', function () { host.classList.add('is-touched'); }, { capture: true, passive: true });

            screen.setAttribute('tabindex', '-1');
            go(host.getAttribute('data-proto') || P.start, true);
            var fallback = screen.querySelector('.proto-fallback');
            if (fallback) { fallback.remove(); }

            /* nudge the first screen when the phone scrolls into view */
            if ('IntersectionObserver' in window) {
                var io = new IntersectionObserver(function (entries) {
                    if (entries[0].isIntersecting) { nudge(layers[current]); io.disconnect(); }
                }, { threshold: 0.7 });
                io.observe(screen);
            }
        });
    }

    /* ---- Heart rate, attributed to sets ----
       An illustration of what the backend does with watch samples: every
       sample that falls inside a set's time window belongs to that set.
       The curve is synthetic; the averages and peaks are computed from it. */
    function drawPulse() {
        var host = document.querySelector('[data-pulse]');
        if (!host) { return; }
        var narrow = host.clientWidth < 560;
        var W = narrow ? 520 : 1040, H = 300, top = 34, bottom = 236, minutes = narrow ? 21 : 34;
        var lo = 80, hi = 180;
        var sets = [[3, 4.2], [7.4, 8.7], [12, 13.4], [17.2, 18.5], [22.6, 24], [28, 29.5]];
        if (narrow) { sets = sets.slice(0, 4); }
        var peaks = [142, 151, 158, 163, 167, 171];
        var pts = [], hr = 92, step = 0.1;
        for (var m = 0; m <= minutes; m += step) {
            var target = 96 + m * 0.35;
            sets.forEach(function (s, i) {
                if (m >= s[0] && m <= s[1] + 0.5) { target = peaks[i]; }
            });
            hr += (target - hr) * (target > hr ? 0.2 : 0.045);
            pts.push([m, hr + Math.sin(m * 9.1) * 1.4 + Math.sin(m * 3.3) * 1.1]);
        }
        function x(m) { return m / minutes * W; }
        function y(v) { return bottom - (v - lo) / (hi - lo) * (bottom - top); }

        var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, 'class': 'pulse-svg', role: 'img',
            'aria-label': 'Illustration: a heart rate line across a training session, with shaded windows marking sets. Each window shows the average and peak heart rate credited to that set.' });
        [100, 120, 140, 160].forEach(function (v) {
            svg.appendChild(el('line', { x1: 0, x2: W, y1: y(v), y2: y(v), 'class': 'pulse-grid' }));
            var t = el('text', { x: W, y: y(v) - 5, 'text-anchor': 'end', 'class': 'pulse-axis' });
            t.textContent = v;
            svg.appendChild(t);
        });
        sets.forEach(function (s, i) {
            var inside = pts.filter(function (p) { return p[0] >= s[0] && p[0] <= s[1]; }).map(function (p) { return p[1]; });
            var avg = Math.round(inside.reduce(function (a, b) { return a + b; }, 0) / inside.length);
            var peak = Math.round(Math.max.apply(null, inside));
            var g = el('g', { 'class': 'pulse-set', style: 'animation-delay:' + (0.5 + s[0] / minutes * 2.4).toFixed(2) + 's' });
            g.appendChild(el('rect', { x: x(s[0]), y: top - 6, width: x(s[1]) - x(s[0]), height: bottom - top + 6 }));
            var a = el('text', { x: x((s[0] + s[1]) / 2), y: bottom + 24, 'text-anchor': 'middle', 'class': 'pulse-label' });
            a.textContent = 'Set ' + (i + 1);
            var b = el('text', { x: x((s[0] + s[1]) / 2), y: bottom + 44, 'text-anchor': 'middle', 'class': 'pulse-num' });
            b.textContent = avg + ' / ' + peak;
            g.appendChild(a); g.appendChild(b);
            svg.appendChild(g);
        });
        var d = pts.map(function (p, i) { return (i ? 'L' : 'M') + x(p[0]).toFixed(1) + ' ' + y(p[1]).toFixed(1); }).join('');
        svg.appendChild(el('path', { d: d, 'class': 'pulse-line', pathLength: 1 }));
        host.appendChild(svg);

        if (!('IntersectionObserver' in window)) { host.classList.add('is-live'); return; }
        var io = new IntersectionObserver(function (entries) {
            if (entries[0].isIntersecting) { host.classList.add('is-live'); io.disconnect(); }
        }, { threshold: 0.45 });
        io.observe(host);
    }

    /* ---- A live web app inside a phone frame, scaled to fit ---- */
    function wireLiveFrames() {
        document.querySelectorAll('[data-live-frame]').forEach(function (box) {
            var frame = box.querySelector('iframe');
            function fit() {
                var s = box.clientWidth / 390;
                frame.style.transform = 'scale(' + s + ')';
                frame.style.height = (box.clientHeight / s) + 'px';
            }
            fit();
            if ('ResizeObserver' in window) { new ResizeObserver(fit).observe(box); }
            else { window.addEventListener('resize', fit); }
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

    /* ---- Rest timer vignette: counts up in real time, like the one in the app ---- */
    function wireRest() {
        var el = document.querySelector('[data-rest]');
        if (!el) { return; }
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }
        var s = 0;
        function show() { el.textContent = Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
        show();
        setInterval(function () { s = s >= 90 ? 0 : s + 1; show(); }, 1000);
    }

    document.addEventListener('DOMContentLoaded', function () {
        fillFigures();
        drawLedger();
        drawSparks();
        wireProto();
        wireCalc();
        wireRest();
        drawPulse();
        wireLiveFrames();
    });
})();
