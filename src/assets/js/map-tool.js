// Map tool: pins (x/y % of the plot) on our own base, search, category filters, drag/wheel/pinch zoom, a details card,
// #place-<id> links and optional found state in localStorage ("wp-map-<id>").
// Loaded only on pages with [data-map-tool]. The list is the accessible version of every pin.
(function () {
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return ESC[c]; }); };
  var norm = function (s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, " "); };
  $$("[data-map-tool]").forEach(function (root) {
    var D = JSON.parse(root.querySelector("[data-mt-data]").textContent), K = "wp-map-" + D.id, found = {};
    var track = !root.hasAttribute("data-mt-nofound");
    if (track) { try { found = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) {} }
    var cat = {}; D.categories.forEach(function (c) { cat[c.id] = c; });
    var byId = {};
    D.pins.forEach(function (p) { byId[p.id] = p; p._q = norm([p.title, p.aliases, p.county, p.grid, (cat[p.category] || {}).name].join(" ")); });
    var vp = root.querySelector("[data-mt-vp]"), plot = root.querySelector("[data-mt-plot]"), count = root.querySelector("[data-mt-count]");
    var hideFound = root.querySelector("[data-mt-hidefound]"), q = root.querySelector("[data-mt-q]"), card = root.querySelector("[data-mt-card]");
    var dots = {}, sel = null, zoom = 1, ZMAX = 5;

    D.pins.forEach(function (p) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "mt__pin mt__pin--" + p.category; b.title = p.title; b.tabIndex = -1;
      b.style.left = p.x + "%"; b.style.top = p.y + "%"; b.style.setProperty("--c", (cat[p.category] || {}).color || "#fff");
      b.setAttribute("data-label", p.title);
      b.addEventListener("click", function () { select(p.id, false); });
      plot.appendChild(b); dots[p.id] = b;
    });

    // Pan and zoom: the plot is sized to fit the viewport, then moved with --tx/--ty and scaled with --z.
    var AR = root.classList.contains("mt--leonida") ? 9 / 13 : 16 / 10, w0 = 0, h0 = 0, tx = 0, ty = 0, animT = 0;
    function vw() { return vp.clientWidth; }
    function vh() { return vp.clientHeight; }
    function clamp() {
      var W = w0 * zoom, H = h0 * zoom;
      tx = W <= vw() ? (vw() - W) / 2 : Math.min(0, Math.max(vw() - W, tx));
      ty = H <= vh() ? (vh() - H) / 2 : Math.min(0, Math.max(vh() - H, ty));
    }
    function apply(anim) {
      clamp();
      if (anim) { vp.classList.add("is-anim"); clearTimeout(animT); animT = setTimeout(function () { vp.classList.remove("is-anim"); }, 360); }
      else { vp.classList.remove("is-anim"); }
      plot.style.setProperty("--z", zoom); plot.style.setProperty("--tx", tx + "px"); plot.style.setProperty("--ty", ty + "px");
      root.classList.toggle("is-zoomed", zoom > 1.05);
      root.classList.toggle("is-z2", zoom >= 2.3);
      root.classList.toggle("is-z3", zoom >= 3.5);
    }
    function centerAt(fx, fy, z, anim) {
      zoom = Math.max(1, Math.min(ZMAX, z));
      tx = vw() / 2 - fx * w0 * zoom; ty = vh() / 2 - fy * h0 * zoom; apply(anim);
    }
    function fit() {
      var fx = w0 ? (vw() / 2 - tx) / (w0 * zoom) : .5, fy = h0 ? (vh() / 2 - ty) / (h0 * zoom) : .5;
      w0 = Math.min(vw(), vh() * AR); h0 = w0 / AR;
      plot.style.width = w0 + "px"; plot.style.height = h0 + "px";
      centerAt(fx, fy, zoom, false);
    }
    function zoomAt(z, sx, sy, anim) {
      z = Math.max(1, Math.min(ZMAX, z));
      var lx = (sx - tx) / zoom, ly = (sy - ty) / zoom;
      zoom = z; tx = sx - z * lx; ty = sy - z * ly; apply(anim);
    }
    function setZoom(z, keep) {
      if (keep) centerAt(keep.x / 100, keep.y / 100, z, true); else zoomAt(z, vw() / 2, vh() / 2, true);
    }
    fit();
    if (window.ResizeObserver) new ResizeObserver(fit).observe(vp); else window.addEventListener("resize", fit);

    // Drag with one pointer, pinch with two, wheel or double-click to zoom. A drag never counts as a tap on a pin.
    var pts = {}, moved = false, last = null, suppress = false;
    function pair() { var k = Object.keys(pts); return k.length === 2 ? [pts[k[0]], pts[k[1]]] : null; }
    function rel(e) { var r = vp.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    vp.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      var p = rel(e); pts[e.pointerId] = p; moved = false;
      var two = pair();
      last = two ? { d: Math.hypot(two[0].x - two[1].x, two[0].y - two[1].y), x: (two[0].x + two[1].x) / 2, y: (two[0].y + two[1].y) / 2 }
        : { x: p.x, y: p.y, sx: p.x, sy: p.y };
    });
    vp.addEventListener("pointermove", function (e) {
      if (!pts[e.pointerId] || !last) return;
      pts[e.pointerId] = rel(e);
      var two = pair();
      if (two) {
        var d = Math.hypot(two[0].x - two[1].x, two[0].y - two[1].y), mx = (two[0].x + two[1].x) / 2, my = (two[0].y + two[1].y) / 2;
        if (!last.d) last = { d: d, x: mx, y: my };
        tx += mx - last.x; ty += my - last.y; zoomAt(zoom * d / last.d, mx, my, false);
        last = { d: d, x: mx, y: my }; moved = true;
      } else {
        var p = pts[e.pointerId];
        if (!moved && Math.hypot(p.x - last.sx, p.y - last.sy) < 5) return;
        if (!moved) { moved = true; vp.classList.add("is-drag"); try { vp.setPointerCapture(e.pointerId); } catch (err) {} }
        tx += p.x - last.x; ty += p.y - last.y; last.x = p.x; last.y = p.y; apply(false);
      }
    });
    function up(e) {
      if (!pts[e.pointerId]) return;
      var left = {};
      Object.keys(pts).forEach(function (k) { if (+k !== e.pointerId) left[k] = pts[k]; });
      pts = left;
      if (moved) suppress = true;
      vp.classList.remove("is-drag");
      var k = Object.keys(pts);
      last = k.length === 1 ? { x: pts[k[0]].x, y: pts[k[0]].y, sx: -1e9, sy: -1e9 } : null;
      if (!k.length) setTimeout(function () { suppress = false; }, 0);
    }
    vp.addEventListener("pointerup", up); vp.addEventListener("pointercancel", up);
    vp.addEventListener("click", function (e) { if (suppress) { e.stopPropagation(); e.preventDefault(); suppress = false; } }, true);
    vp.addEventListener("wheel", function (e) {
      e.preventDefault();
      var r = rel(e), dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
      zoomAt(zoom * Math.exp(-dy * 0.0016), r.x, r.y, false);
    }, { passive: false });
    vp.addEventListener("dblclick", function (e) { var r = rel(e); zoomAt(zoom * 1.8, r.x, r.y, true); });

    $$("[data-mt-zoom]", root).forEach(function (b) {
      b.addEventListener("click", function () {
        var d = +b.getAttribute("data-mt-zoom");
        if (d === 0) centerAt(.5, .5, 1, true); else setZoom(d > 0 ? zoom * 1.6 : zoom / 1.6, null);
      });
    });

    function cardHtml(p) {
      var c = cat[p.category] || {};
      var h = '<p class="mt__card-kind"><i style="--c:' + esc(c.color || "#fff") + '"></i>' + esc(c.name || "") + "</p>";
      h += '<h3 class="mt__card-h">' + esc(p.title) + "</h3>";
      if (p.status && p.status !== "confirmed") h += '<p><span class="badge badge--' + esc(p.status) + '">' + esc(p.status.charAt(0).toUpperCase() + p.status.slice(1)) + "</span></p>";
      h += "<p>" + esc(p.note) + "</p><dl>";
      if (p.county) h += "<div><dt>County</dt><dd>" + esc(p.county) + "</dd></div>";
      if (p.grid) h += "<div><dt>Square on Rockstar's map</dt><dd>" + esc(p.grid) + "</dd></div>";
      h += "</dl>";
      if (p.guide) h += '<p><a href="' + esc(p.guide) + '">More on this area</a></p>';
      if (D.source) h += '<p class="mt__card-src">Source: <a href="' + esc(D.source.url) + '" rel="noopener">' + esc(D.source.name) + "</a></p>";
      return h + '<button type="button" class="mt__card-x" data-mt-close>Close</button>';
    }
    function clearSel() {
      if (sel && dots[sel]) dots[sel].classList.remove("is-sel");
      $$("li.is-sel", root).forEach(function (li) { li.classList.remove("is-sel"); });
      sel = null;
    }
    function select(id, fromList) {
      var p = byId[id]; if (!p) return;
      clearSel(); sel = id; dots[id].classList.add("is-sel");
      var li = root.querySelector('[data-mt-pin="' + id + '"]'); if (li) li.classList.add("is-sel");
      var box = root.querySelector('[data-mt-cat="' + p.category + '"]');
      if (box && !box.checked) { box.checked = true; render(); }
      if (card) {
        card.innerHTML = cardHtml(p); card.hidden = false;
        card.querySelector("[data-mt-close]").addEventListener("click", function () { card.hidden = true; clearSel(); });
      }
      if (history.replaceState) history.replaceState(null, "", "#place-" + id);
      setZoom(Math.max(zoom, 2.4), p);
      var map = root.querySelector(".mt__map");
      if (fromList && map && map.getBoundingClientRect().top < 0) map.scrollIntoView({ block: "start", behavior: "smooth" });
      else if (!fromList && card && window.matchMedia("(max-width: 959px)").matches) card.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }

    function save() { try { localStorage.setItem(K, JSON.stringify(found)); } catch (e) {} }
    function render() {
      var on = {}; $$("[data-mt-cat]", root).forEach(function (c) { on[c.getAttribute("data-mt-cat")] = c.checked; });
      var terms = q ? norm(q.value).split(" ").filter(Boolean) : [];
      var hide = !!(hideFound && hideFound.checked), shown = 0, nFound = 0, first = null;
      $$("[data-mt-pin]", root).forEach(function (li) {
        var id = li.getAttribute("data-mt-pin"), p = byId[id], f = !!found[id];
        var match = terms.every(function (t) { return p._q.indexOf(t) !== -1; });
        var vis = on[p.category] && !(hide && f) && match;
        li.hidden = !vis;
        dots[id].hidden = !on[p.category] || (hide && f);
        dots[id].classList.toggle("is-dim", terms.length > 0 && !match);
        dots[id].classList.toggle("is-hit", terms.length > 0 && match);
        dots[id].classList.toggle("is-found", f);
        var cb = li.querySelector("[data-mt-found]"); if (cb) cb.checked = f;
        if (vis) { shown++; if (!first) first = id; }
        if (f) nFound++;
      });
      count.textContent = terms.length && !shown ? "No places match. Try another name, or check the filters."
        : shown + (shown === 1 ? " place" : " places") + " shown" + (track ? " · " + nFound + " of " + D.pins.length + " found. Saved on this device." : " of " + D.pins.length + ".");
      return first;
    }
    $$("[data-mt-found]", root).forEach(function (cb) {
      cb.disabled = false;
      cb.addEventListener("change", function () { var id = cb.closest("[data-mt-pin]").getAttribute("data-mt-pin"); if (cb.checked) found[id] = 1; else delete found[id]; save(); render(); });
    });
    $$("[data-mt-go]", root).forEach(function (a) {
      a.addEventListener("click", function (e) { e.preventDefault(); select(a.closest("[data-mt-pin]").getAttribute("data-mt-pin"), true); });
    });
    $$("[data-mt-cat], [data-mt-hidefound]", root).forEach(function (c) { c.addEventListener("change", render); });
    if (q) {
      q.addEventListener("input", render);
      q.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); var id = render(); if (id) select(id, false); } });
    }
    render();
    function fromHash() { var m = /^#place-([a-z0-9-]+)$/.exec(location.hash); if (m && byId[m[1]] && m[1] !== sel) select(m[1], true); }
    var m0 = /^#place-([a-z0-9-]+)$/.exec(location.hash);
    if (m0 && byId[m0[1]]) requestAnimationFrame(function () { select(m0[1], false); });
    window.addEventListener("hashchange", fromHash);
  });
})();
