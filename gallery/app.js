(function () {
  "use strict";
  var G = window.GALLERY;
  if (!G) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia("(pointer: fine)").matches;
  var img = function (p, kind) { return "img/" + p.id + (kind ? "_" + kind : "") + ".jpg"; };
  var el = function (tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  var pad = function (n) { return (n < 10 ? "0" : "") + n; };
  var ambient = function (src) { var a = el("div", "ambient"); a.dataset.bg = src; return a; };

  document.body.classList.add("pre");

  // ---------- build the sequence of pages ----------
  var deck = document.getElementById("deck");
  var slides = [{ el: deck.querySelector(".slide-hero"), type: "hero" }];
  var photos = [];
  var total = G.count;
  var openingPhoto = null;

  G.chapters.forEach(function (c, ci) {
    c.start = slides.length;
    var s = el("section", "slide slide-chapter");
    s.setAttribute("aria-label", c.title);
    s.appendChild(ambient(img(c.photos[0], "thumb")));
    var t = el("div", "ch-text");
    t.appendChild(el("p", "ch-index", "Chapitre " + (ci + 1) + " sur " + G.chapters.length));
    t.appendChild(el("h2", "ch-title", c.title));
    t.appendChild(el("p", "ch-sub glass", c.sub));
    s.appendChild(t);
    var fan = el("div", "fan"), inner = el("div", "fan-inner");
    var pick = c.photos.slice(0, 5), mid = (pick.length - 1) / 2;
    pick.forEach(function (p, k) {
      var card = el("div", "fan-card");
      var d = k - mid;
      card.style.setProperty("--d", d);
      card.style.setProperty("--a", Math.abs(d));
      card.style.zIndex = 10 - Math.abs(Math.round(d * 2));
      var i = el("img"); i.alt = ""; i.dataset.src = img(p, "thumb");
      card.appendChild(i); inner.appendChild(card);
    });
    fan.appendChild(inner);
    s.appendChild(fan);
    if (fine && !reduce) {
      s.addEventListener("pointermove", function (e) {
        var x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
        inner.style.transform = "rotateY(" + (x * 16) + "deg) rotateX(" + (-y * 10) + "deg)";
      });
    }
    deck.appendChild(s);
    slides.push({ el: s, type: "chapter", chapter: ci });

    c.photos.forEach(function (p) {
      photos.push(p);
      p.no = photos.length;
      if (p.id === G.opening) openingPhoto = p;
      slides.push({ el: photoSlide(p), type: "photo", chapter: ci, photo: p });
    });
  });

  var end = el("section", "slide slide-end");
  end.setAttribute("aria-label", "Ce que nous avons appris");
  end.appendChild(ambient(img(openingPhoto || photos[0], "thumb")));
  var endTitle = el("h2", "end-title", "Ce que nous avons appris");
  var endCard = el("div", "end-card glass");
  endCard.innerHTML =
    '<ul class="end-list">' +
    "<li>Le téléphone vise le gris moyen : corriger l'exposition, c'est choisir ce qui compte.</li>" +
    "<li>Au téléobjectif 5×, la ville se découpe en détails.</li>" +
    "<li>L'heure bleue dure quelques minutes. Il faut déjà être là.</li>" +
    "<li>Retoucher sans tricher : refroidir le gris, garder les lampes chaudes.</li>" +
    "<li>Choisir, c'est jeter : " + total + " photos gardées sur 149.</li>" +
    "</ul>" +
    '<p class="end-credits">Bleguesmi Sakr, Cherif Amani, Moussamih Elias, Benzagouta Mohamed Jaber, Belkassem Melissa. Photography Lxp week, EFREI, décembre 2026.</p>' +
    '<button class="chip end-again" type="button" data-go="0">Revenir au début</button>';
  end.appendChild(endTitle); end.appendChild(endCard);
  deck.appendChild(end);
  slides.push({ el: end, type: "end", chapter: G.chapters.length - 1 });

  function photoSlide(p) {
    var s = el("section", "slide slide-photo");
    s.setAttribute("aria-label", p.title);
    s.appendChild(ambient(img(p, "thumb")));

    var stage = el("div", "ph-stage");
    var frame = el("div", "ph-frame");
    frame.style.setProperty("--ar", (p.w / p.h).toFixed(4));
    var before = el("img", "before"); before.alt = p.title + ", avant retouche"; before.dataset.src = img(p, "before");
    var after = el("img", "after"); after.alt = p.title + (p.place ? ", " + p.place : ""); after.dataset.src = img(p);
    frame.appendChild(before); frame.appendChild(after);
    frame.appendChild(el("span", "cmp-tag b glass", "Avant"));
    frame.appendChild(el("span", "cmp-tag a glass", "Après"));
    frame.appendChild(el("span", "cmp-line"));
    var range = el("input", "cmp-range"); range.type = "range"; range.min = 0; range.max = 100; range.value = 50;
    range.setAttribute("aria-label", "Curseur avant / après");
    frame.appendChild(range);
    stage.appendChild(frame);

    var lab = el("div", "ph-label glass");
    lab.appendChild(el("h2", "ph-title", p.title));
    if (p.place) lab.appendChild(el("p", "ph-place", p.place));
    var tools = el("div", "ph-tools");
    var bCmp = el("button", "chip", "Avant / après"); bCmp.type = "button"; bCmp.setAttribute("aria-pressed", "false");
    var bInf = el("button", "chip", "Réglages"); bInf.type = "button"; bInf.setAttribute("aria-pressed", "false");
    tools.appendChild(bCmp); tools.appendChild(bInf); lab.appendChild(tools);
    var info = el("p", "ph-info"); info.hidden = true;
    [["skill", p.skill], ["", p.exif], ["", p.date]].forEach(function (x) { if (x[1]) info.appendChild(el("span", x[0], x[1])); });
    lab.appendChild(info);

    bCmp.addEventListener("click", function () {
      var on = !frame.classList.contains("comparing");
      frame.classList.toggle("comparing", on);
      bCmp.setAttribute("aria-pressed", String(on));
      range.value = 50; frame.style.setProperty("--pos", "50%");
      if (on) range.focus();
    });
    range.addEventListener("input", function () { frame.style.setProperty("--pos", range.value + "%"); });
    bInf.addEventListener("click", function () {
      info.hidden = !info.hidden;
      bInf.setAttribute("aria-pressed", String(!info.hidden));
    });

    // the print tilts toward the pointer, and the glare follows it
    if (fine && !reduce) {
      s.addEventListener("pointermove", function (e) {
        if (frame.classList.contains("comparing")) { frame.style.setProperty("--tx", "0deg"); frame.style.setProperty("--ty", "0deg"); return; }
        var b = frame.getBoundingClientRect();
        var x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
        frame.style.setProperty("--ty", ((x - .5) * 7).toFixed(2) + "deg");
        frame.style.setProperty("--tx", ((.5 - y) * 6).toFixed(2) + "deg");
        frame.style.setProperty("--gx", (x * 100).toFixed(1) + "%");
        frame.style.setProperty("--gy", (y * 100).toFixed(1) + "%");
      });
      s.addEventListener("pointerleave", function () { frame.style.setProperty("--tx", "0deg"); frame.style.setProperty("--ty", "0deg"); });
    }

    s.appendChild(stage); s.appendChild(lab);
    deck.appendChild(s);
    return s;
  }

  // ---------- top bar + rail ----------
  var nav = document.getElementById("bar-nav");
  var rail = document.getElementById("rail");
  var railBtns = [];
  G.chapters.forEach(function (c) {
    var b = el("button", null, c.title); b.type = "button"; b.dataset.go = c.start;
    nav.appendChild(b);
    var seg = el("div", "rail-seg"); seg.style.setProperty("--n", c.photos.length + 1);
    for (var i = c.start; i <= c.start + c.photos.length; i++) {
      var r = el("button"); r.type = "button"; r.dataset.go = i;
      var sl = slides[i];
      r.setAttribute("aria-label", sl.type === "chapter" ? c.title : sl.photo.title);
      seg.appendChild(r); railBtns[i] = r;
    }
    rail.appendChild(seg);
  });
  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-go]");
    if (t) go(+t.dataset.go);
  });

  // ---------- page turning ----------
  var cur = 0, busy = false;
  function load(i) {
    var s = slides[i]; if (!s) return;
    s.el.querySelectorAll("img[data-src]").forEach(function (im) { im.src = im.dataset.src; im.removeAttribute("data-src"); });
    s.el.querySelectorAll(".ambient[data-bg]").forEach(function (a) { a.style.backgroundImage = "url('" + a.dataset.bg + "')"; a.removeAttribute("data-bg"); });
  }
  function sync() {
    var s = slides[cur];
    document.body.classList.toggle("on-hero", cur === 0);
    document.getElementById("bar-count").textContent = s.type === "photo" ? pad(s.photo.no) + " / " + pad(total) : "";
    Array.prototype.forEach.call(nav.children, function (b, ci) { b.setAttribute("aria-current", String(s.chapter === ci && cur > 0)); });
    railBtns.forEach(function (b, i) { b.setAttribute("aria-current", String(i === cur)); b.classList.toggle("seen", i < cur); });
    for (var k = -1; k <= 2; k++) load(cur + k);
    if (history.replaceState) history.replaceState(null, "", cur ? "#" + cur : location.pathname);
    slides.forEach(function (x, i) { x.el.setAttribute("aria-hidden", String(i !== cur)); x.el.inert = i !== cur; });
  }

  function go(to) {
    to = Math.max(0, Math.min(slides.length - 1, to));
    if (to === cur || busy) return;
    var from = slides[cur].el, into = slides[to].el, dir = to > cur ? 1 : -1;
    from.querySelectorAll(".comparing").forEach(function (f) { f.classList.remove("comparing"); });
    from.querySelectorAll('.chip[aria-pressed="true"]').forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
    from.querySelectorAll(".ph-info").forEach(function (p) { p.hidden = true; });
    cur = to; load(to); sync();
    if (reduce || !into.animate) {
      from.classList.remove("is-current"); into.classList.add("is-current");
      blurOutside(into); return;
    }
    busy = true;
    into.classList.add("is-moving");
    var D = 1050, ease = "cubic-bezier(.72,0,.18,1)";
    var a1 = into.animate([
      { clipPath: dir > 0 ? "inset(100% 0 0 0 round 40px)" : "inset(0 0 100% 0 round 40px)" },
      { clipPath: "inset(0 0 0 0 round 0px)" }
    ], { duration: D, easing: ease });
    var inner = into.querySelector(".ph-stage, .fan, .globe-space, .end-card");
    if (inner) inner.animate([{ transform: "translateY(" + (dir * 14) + "%) scale(1.06)" }, { transform: "none" }], { duration: D, easing: "cubic-bezier(.3,0,.1,1)" });
    var amb = into.querySelector(".ambient");
    if (amb) amb.animate([{ opacity: 0 }, { opacity: .42 }], { duration: D * 1.2, easing: "ease-out" });
    from.animate([
      { transform: "none", opacity: 1, filter: "blur(0px)" },
      { transform: "translateY(" + (-dir * 6) + "%) scale(.92)", opacity: .2, filter: "blur(6px)" }
    ], { duration: D, easing: ease });
    a1.onfinish = function () {
      from.classList.remove("is-current");
      into.classList.remove("is-moving"); into.classList.add("is-current");
      busy = false; blurOutside(into);
    };
  }
  function blurOutside(s) {
    var a = document.activeElement;
    if (a && a !== document.body && !s.contains(a) && !a.closest(".bar, .rail")) a.blur();
  }

  // wheel: one gesture = one page
  var acc = 0, lockUntil = 0, lastWheel = 0;
  window.addEventListener("wheel", function (e) {
    e.preventDefault();
    var now = Date.now();
    if (now - lastWheel > 180) acc = 0;
    lastWheel = now;
    if (now < lockUntil || busy) { lockUntil = Math.max(lockUntil, now + 120); return; }
    acc += Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX;
    if (Math.abs(acc) > 45) { go(cur + (acc > 0 ? 1 : -1)); acc = 0; lockUntil = now + 1100; }
  }, { passive: false });

  document.addEventListener("keydown", function (e) {
    var t = e.target;
    if (t && t.classList && t.classList.contains("cmp-range") && /Arrow/.test(e.key)) return;
    if (["ArrowDown", "ArrowRight", "PageDown"].indexOf(e.key) > -1 || (e.key === " " && t.tagName !== "BUTTON")) { e.preventDefault(); go(cur + 1); }
    else if (["ArrowUp", "ArrowLeft", "PageUp"].indexOf(e.key) > -1) { e.preventDefault(); go(cur - 1); }
    else if (e.key === "Home") go(0);
    else if (e.key === "End") go(slides.length - 1);
  });

  // swipe in either direction (on the opening page, horizontal drags turn the sphere instead)
  var sx = null, sy = null, onGlobe = false;
  deck.addEventListener("touchstart", function (e) {
    if (e.target.closest(".cmp-range")) { sx = null; return; }
    onGlobe = !!e.target.closest(".globe-space");
    sx = e.touches[0].clientX; sy = e.touches[0].clientY;
  }, { passive: true });
  deck.addEventListener("touchmove", function (e) { if (sx != null) e.preventDefault(); }, { passive: false });
  deck.addEventListener("touchend", function (e) {
    if (sx == null) return;
    var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
    sx = null;
    if (onGlobe && Math.abs(dx) >= Math.abs(dy)) return;
    var d = Math.abs(dx) > Math.abs(dy) ? -dx : -dy;
    if (Math.abs(d) > 45) go(cur + (d > 0 ? 1 : -1));
  }, { passive: true });

  // ---------- the sphere ----------
  var hero = slides[0].el;
  var space = document.getElementById("globe-frame");
  var globe = document.getElementById("globe");
  var word = document.getElementById("wordmark");
  var COLS = 16, ROWS = 7, LAT = 19;
  var tiles = [];
  for (var r = 0; r < ROWS; r++) {
    for (var c = 0; c < COLS; c++) {
      var p = photos[(c * 5 + r * 11) % photos.length];
      var t = el("div", "tile");
      t.dataset.slide = slides.findIndex(function (s) { return s.photo === p; });
      var ti = el("img"); ti.alt = ""; ti.draggable = false; ti.src = img(p, "tile"); ti.decoding = "async";
      t.appendChild(ti); globe.appendChild(t);
      tiles.push({ el: t, theta: c * 360 / COLS + (r % 2) * (180 / COLS), phi: (r - (ROWS - 1) / 2) * LAT });
    }
  }

  // ---------- weather: a faint drizzle behind the sphere ----------
  function Drizzle(canvas, n) {
    var ctx = canvas.getContext("2d"), drops = [], W = 0, H = 0;
    function reset(d, top) { d.x = Math.random() * (W + 200) - 100; d.y = top ? -Math.random() * H * .3 : Math.random() * H; d.z = .35 + Math.random() * .65; }
    this.size = function () { W = canvas.width = canvas.clientWidth; H = canvas.height = canvas.clientHeight; };
    this.size();
    for (var i = 0; i < n; i++) { var d = {}; reset(d, false); drops.push(d); }
    this.step = function () {
      ctx.clearRect(0, 0, W, H); ctx.lineCap = "round"; ctx.lineWidth = 1;
      ctx.strokeStyle = "rgba(190,205,220,.11)";
      ctx.beginPath();
      for (var i = 0; i < drops.length; i++) {
        var d = drops[i], v = 5.5 * d.z, len = 18 * d.z;
        d.y += v; d.x += .1 * v;
        if (d.y - len > H) { reset(d, true); continue; }
        ctx.moveTo(d.x, d.y); ctx.lineTo(d.x - .1 * len, d.y - len);
      }
      ctx.stroke();
    };
  }

  var small0 = innerWidth < 832;
  var drizzle = new Drizzle(document.getElementById("rain-back"), small0 ? 90 : 200);
  var R = 300;
  function layout() {
    var w = innerWidth, h = innerHeight, small = w < 832;
    R = small ? Math.min(w * 0.6, h * 0.33) : Math.min(w * 0.33, h * 0.57);
    hero.style.setProperty("--R", R + "px");
    var tw = 2 * Math.PI * R / COLS * 0.8, th = R * (LAT * Math.PI / 180) * 0.84;
    tiles.forEach(function (t) {
      var k = Math.cos(t.phi * Math.PI / 180);
      var W = tw * (0.35 + 0.65 * k), H = th;
      t.el.style.width = W + "px"; t.el.style.height = H + "px";
      t.el.style.marginLeft = (-W / 2) + "px"; t.el.style.marginTop = (-H / 2) + "px";
      t.el.style.transform = "rotateY(" + t.theta + "deg) rotateX(" + (-t.phi) + "deg) translateZ(" + R + "px)";
      t.cphi = k;
    });
  }
  layout();
  window.addEventListener("resize", function () { layout(); drizzle.size(); });

  var ry = 20, vy = 0, base = reduce ? 0 : 0.06, tiltX = 0, tiltY = 0, drag = null;
  hero.addEventListener("pointermove", function (e) {
    tiltX = (e.clientY / innerHeight - .5) * -12;
    tiltY = (e.clientX / innerWidth - .5) * 12;
    if (drag) {
      drag.moved = drag.moved || Math.abs(e.clientX - drag.x) > 5 || Math.abs(e.clientY - drag.y) > 5;
      vy = (e.clientX - drag.lx) * 0.2; ry += vy; drag.lx = e.clientX;
    }
  });
  space.addEventListener("pointerdown", function (e) {
    drag = { x: e.clientX, y: e.clientY, lx: e.clientX, moved: false, tile: e.target.closest(".tile") };
    space.setPointerCapture(e.pointerId); space.classList.add("is-dragging");
  });
  function release() {
    if (!drag) return;
    var d = drag; drag = null; space.classList.remove("is-dragging");
    if (!d.moved && d.tile) go(+d.tile.dataset.slide);
  }
  space.addEventListener("pointerup", release);
  space.addEventListener("pointercancel", release);
  hero.addEventListener("pointerleave", function () { tiltX = tiltY = 0; });

  var rxNow = 0, ryOff = 0, wx = 0, wy = 0;
  (function tick() {
    if (cur === 0 || hero.classList.contains("is-moving")) {
      if (!drag) { vy += (base - vy) * 0.035; ry += vy; }
      rxNow += (-6 + tiltX - rxNow) * 0.05;
      ryOff += (tiltY - ryOff) * 0.05;
      var ay = ry + ryOff;
      globe.style.transform = "translateZ(" + (-R) + "px) rotateX(" + rxNow + "deg) rotateY(" + ay + "deg)";
      // light falls off toward the rim; the far side shows through the glass, faint
      for (var i = 0; i < tiles.length; i++) {
        var t = tiles[i];
        var f = t.cphi * Math.cos((t.theta + ay) * Math.PI / 180);
        var o = f > 0 ? 0.28 + 0.72 * Math.pow(f, 0.7) : 0.07 + 0.05 * (1 + f);
        if (Math.abs(o - (t.o || 0)) > 0.01) { t.el.style.opacity = o.toFixed(3); t.o = o; }
      }
      wx += (tiltY * -1.2 - wx) * 0.05; wy += (tiltX * 1.2 - wy) * 0.05;
      word.style.transform = "translate(" + wx.toFixed(2) + "px," + wy.toFixed(2) + "px)";
      if (!reduce) drizzle.step();
    }
    requestAnimationFrame(tick);
  })();

  // ---------- start ----------
  var start = parseInt((location.hash || "").slice(1), 10);
  if (start > 0 && start < slides.length) {
    slides[0].el.classList.remove("is-current");
    slides[start].el.classList.add("is-current");
    cur = start;
  }
  sync();
  requestAnimationFrame(function () { requestAnimationFrame(function () { document.body.classList.remove("pre"); }); });
})();
