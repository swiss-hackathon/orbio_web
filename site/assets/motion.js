/* ORBIO motion layer, modelled on helixearth.com: GSAP + ScrollTrigger + Lenis.
   Content is fully visible without JS; every hidden state is set from JS. */
(function () {
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mobile = window.matchMedia('(max-width: 899px)').matches;
  /* blur is expensive to paint: smaller on desktop, none on phones */
  function blur(px) { return mobile || reduce ? 'blur(0px)' : 'blur(' + Math.round(px / 2) + 'px)'; }

  /* ---------- page transitions: blur out, blur in ---------- */
  function leave(href) {
    if (!window.gsap || reduce) { location.href = href; return; }
    try { sessionStorage.setItem('orbio-t', '1'); } catch (e) {}
    gsap.to('main, .site-foot', { opacity: 0, y: -24, filter: blur(16), duration: 0.45, ease: 'power2.in', onComplete: function () { location.href = href; } });
    gsap.to('.hdr', { opacity: 0.4, duration: 0.45 });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    var href = a.getAttribute('href');
    if (!href || href.charAt(0) === '#' || a.target === '_blank' || a.hasAttribute('download') || /^(mailto:|tel:|https?:)/.test(href)) return;
    if (a.pathname === location.pathname && a.hash) return;
    e.preventDefault(); leave(a.href);
  });
  window.addEventListener('pageshow', function (e) { if (e.persisted && window.gsap) gsap.set('main, .site-foot, .hdr', { clearProps: 'all' }); document.querySelectorAll('.bv3 .bi, .bv3 .bl').forEach(function (el) { el.style.transform = ''; }); });

  if (!window.gsap || !window.ScrollTrigger) { doc.classList.remove('is-entering'); return; }
  var gentle = reduce; /* reduced motion: keep fades, drop smooth-scroll, zooms and parallax */
  gsap.registerPlugin(ScrollTrigger);
  try { sessionStorage.removeItem('orbio-t'); } catch (e) {}
  gsap.fromTo('main', { opacity: 0, filter: gentle ? 'none' : blur(16) }, { opacity: 1, filter: gentle ? 'none' : 'blur(0px)', duration: gentle ? 0.3 : 0.8, ease: 'power2.out', clearProps: 'filter', onStart: function () { doc.classList.remove('is-entering'); } });

  /* ---------- smooth scroll ---------- */
  var lenis = null;
  if (window.Lenis && !gentle) {
    lenis = new Lenis({ lerp: 0.085, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
  }

  /* ---------- right-edge progress thumb ---------- */
  var thumb = document.querySelector('.progress');
  if (thumb) gsap.to(thumb, { '--p': 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: true } });

  /* ---------- floating nav: compact on scroll ---------- */
  var hdr = document.querySelector('.hdr');
  ScrollTrigger.create({ start: 60, end: 'max', onToggle: function (s) { hdr && hdr.classList.toggle('is-scrolled', s.isActive); } });

  /* ---------- gradual blur strip at the bottom of the viewport ---------- */
  var gb = document.querySelector('.gblur');
  if (gb) ScrollTrigger.create({ start: 0, end: 'max', onUpdate: function (s) { gb.classList.toggle('on', s.scroll() > window.innerHeight * 0.6 && s.progress < 0.985); } });

  /* ---------- word splitter ---------- */
  function split(el, unit) {
    if (el.dataset.split) return el.querySelectorAll(unit === 'c' ? '.c' : '.w');
    el.dataset.split = unit;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var f = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { f.appendChild(document.createTextNode(part)); return; }
            var w = document.createElement('span'); w.className = 'w';
            if (unit === 'c') part.split('').forEach(function (ch) { var c = document.createElement('span'); c.className = 'c'; c.textContent = ch; w.appendChild(c); });
            else w.textContent = part;
            f.appendChild(w);
          });
          node.replaceChild(f, n);
        } else if (n.nodeType === 1 && n.tagName !== 'SUP' && !n.classList.contains('w')) walk(n);
      });
    })(el);
    return el.querySelectorAll(unit === 'c' ? '.c' : '.w');
  }

  /* ---------- HERO (home): reel + staged entrance ---------- */
  var reels = [], reelsPaused = false;
  function reel(box, hold) {
    var imgs = gsap.utils.toArray('img', box); if (imgs.length < 2 || gentle) return;
    gsap.set(imgs, { opacity: 0 }); gsap.set(imgs[0], { opacity: 1 });
    var tl = gsap.timeline({ repeat: -1 });
    imgs.forEach(function (im, i) {
      var next = imgs[(i + 1) % imgs.length], at = i * hold;
      tl.fromTo(im, { scale: gentle ? 1 : 1.22, xPercent: gentle ? 0 : (i % 2 ? -3 : 3) }, { scale: 1, xPercent: 0, duration: hold + 1.4, ease: 'none' }, at);
      tl.to(next, { opacity: 1, duration: 1.4, ease: 'power1.inOut' }, at + hold);
      tl.set(im, { opacity: 0 }, at + hold + 1.4);
    });
    var r = { tl: tl, inView: true };
    reels.push(r);
    ScrollTrigger.create({ trigger: box, start: 'top bottom', end: 'bottom top', onToggle: function (s) { r.inView = s.isActive; syncReel(r); } });
  }
  function syncReel(r) { r.inView && !reelsPaused ? r.tl.play() : r.tl.pause(); }
  document.querySelectorAll('[data-reel]').forEach(function (b) { reel(b, parseFloat(b.getAttribute('data-reel')) || 5); });
  var reelToggle = document.querySelector('.reel-toggle');
  if (reelToggle && reels.length) {
    reelToggle.hidden = false;
    reelToggle.addEventListener('click', function () {
      reelsPaused = !reelsPaused;
      reels.forEach(syncReel);
      reelToggle.setAttribute('aria-pressed', String(reelsPaused));
    });
  }

  var hero = document.querySelector('.hx');
  if (hero) {
    var t0 = gsap.timeline({ delay: 0.1 });
    t0.from('.hx-card', { scale: 0.96, opacity: 0, filter: blur(20), duration: 1.2, ease: 'power3.out' })
      .from(split(document.querySelector('.hx-title'), 'c'), { opacity: 0, filter: blur(16), yPercent: 40, duration: 0.9, stagger: 0.06, ease: 'power2.out' }, 0.35)
      .from('.hx-feats li', { opacity: 0, filter: blur(12), x: 30, duration: 0.6, stagger: 0.08, ease: 'power2.out' }, 0.7)
      .from('.hx-copy > *', { opacity: 0, filter: blur(16), y: 40, duration: 0.8, stagger: 0.1, ease: 'power2.out' }, 0.8)
      .from('.hx-thumb', { opacity: 0, filter: blur(16), y: 40, duration: 0.8, ease: 'power2.out' }, 1.0);
    if (!gentle) gsap.to('.hx-card', { scale: 0.9, borderRadius: 32, opacity: 0.55, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
  }

  /* ---------- sub-page hero ---------- */
  document.querySelectorAll('.phero').forEach(function (h) {
    var bg = h.querySelector('.bg');
    gsap.from(h, { scale: 0.97, opacity: 0, filter: blur(18), duration: 1.1, ease: 'power3.out' });
    if (bg && !gentle) gsap.fromTo(bg, { yPercent: -4, scale: 1.14 }, { yPercent: 10, scale: 1.02, ease: 'none', scrollTrigger: { trigger: h, start: 'top top', end: 'bottom top', scrub: true } });
  });

  /* ---------- headings: word blur-rise (SplitText-style) ---------- */
  document.querySelectorAll('main h1:not(.hx-title), main h2, .j-step h3').forEach(function (h) {
    if (h.closest('.j-step')) { split(h, 'w'); return; }
    gsap.from(split(h, 'w'), { opacity: 0, filter: blur(20), y: gentle ? 0 : 60, rotate: gentle ? 0 : 4, duration: 1.1, stagger: 0.07, ease: 'power3.out',
      scrollTrigger: { trigger: h, start: 'top 88%' } });
  });

  /* ---------- the core Helix reveal: opacity 0, blur 16px, offset 60px, power2.out ---------- */
  var sel = '.lead, .card, .gcard, .grid-tight > *, .list li, .refs li, details.faq, .note, .btns, table.t tr, .chips, .tl-step .tx, .tl-step .media-w, .sl-item, .pill, .eyebrow, .kicker, .stat, .media, img.cover, .j-list article, .prose > *';
  var items = gsap.utils.toArray(sel).filter(function (el) { return !el.closest('.hx') && !el.closest('.phero') && !el.closest('.j-stage'); });
  items.forEach(function (el) {
    var dir = el.getAttribute('data-dir') || 'down', off = gentle ? 0 : 90, v = { opacity: 0, scale: gentle ? 1 : 0.96 };
    if (dir === 'left') v.x = -off; else if (dir === 'right') v.x = off; else v.y = off;
    gsap.set(el, v);
  });
  ScrollTrigger.batch(items, {
    start: 'top 86%', once: true,
    onEnter: function (b) { gsap.to(b, { opacity: 1, x: 0, y: 0, scale: 1, duration: 1.2, stagger: 0.14, ease: 'power2.out', clearProps: 'transform' }); }
  });

  /* ---------- scroll-scrubbed character colour fill ---------- */
  document.querySelectorAll('.fill-text').forEach(function (el) {
    var chars = split(el, 'c'), n = chars.length;
    var A = [255, 107, 61], B = [74, 116, 255];
    chars.forEach(function (c, i) { var t = i / Math.max(1, n - 1); c.dataset.col = 'rgb(' + A.map(function (a, k) { return Math.round(a + (B[k] - a) * t); }).join(',') + ')'; });
    var box = el.closest('.fill-sec') || el;
    var tl = gsap.timeline({ scrollTrigger: { trigger: box, start: mobile ? 'top 70%' : 'top top', end: mobile ? 'bottom 60%' : 'bottom bottom', scrub: 0.5 } });
    chars.forEach(function (c, i) { tl.fromTo(c, { color: 'rgba(233,237,245,0.16)' }, { color: c.dataset.col, duration: 1, ease: 'none' }, i * 0.35); });
  });

  /* ---------- vertical timeline: line fills, dot travels ---------- */
  document.querySelectorAll('.tl').forEach(function (tlEl) {
    var fill = tlEl.querySelector('.tl-fill'), dot = tlEl.querySelector('.tl-dot');
    var st = { trigger: tlEl, start: 'top 60%', end: 'bottom 60%', scrub: 0.4 };
    if (fill) gsap.fromTo(fill, { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: st });
    if (dot) gsap.fromTo(dot, { y: 0 }, { y: function () { return tlEl.offsetHeight; }, ease: 'none', immediateRender: false, scrollTrigger: Object.assign({ invalidateOnRefresh: true }, st) });
    tlEl.querySelectorAll('.tl-step').forEach(function (s) {
      ScrollTrigger.create({ trigger: s, start: 'top 62%', end: 'bottom 62%', toggleClass: 'on' });
    });
  });

  /* ---------- sticky media + list that lights up ---------- */
  document.querySelectorAll('.sl').forEach(function (sl) {
    var its = sl.querySelectorAll('.sl-item'), imgs = sl.querySelectorAll('.sl-media img');
    its.forEach(function (it, i) {
      ScrollTrigger.create({ trigger: it, start: 'top 58%', end: 'bottom 58%', onToggle: function (s) {
        if (!s.isActive) return;
        its.forEach(function (o) { o.classList.toggle('on', o === it); });
        imgs.forEach(function (im, k) { gsap.to(im, { opacity: k === i ? 1 : 0, scale: k === i ? 1 : 1.06, duration: 0.8, ease: 'power2.out' }); });
      } });
    });
  });

  /* ---------- pinned journey (desktop) ---------- */
  var J = document.querySelector('.journey');
  if (J) ScrollTrigger.matchMedia({ '(min-width: 900px)': function () {
    var steps = gsap.utils.toArray('.j-step', J), imgs = gsap.utils.toArray('.j-img', J), idx = gsap.utils.toArray('.j-idx li', J);
    var hud = gsap.utils.toArray('[data-hud]', J), pct = J.querySelector('.j-pct'), fill = J.querySelector('.j-fill');
    var n = steps.length, cur = -1;
    J.classList.add('is-pinned');
    function go(i) {
      if (i === cur) return; cur = i;
      steps.forEach(function (s, k) { s.classList.toggle('on', k === i); });
      idx.forEach(function (s, k) { s.classList.toggle('on', k === i); s.classList.toggle('done', k < i); });
      imgs.forEach(function (im, k) { gsap.to(im, { opacity: k === i ? 1 : 0, duration: 0.9, ease: 'power2.out' }); });
      hud.forEach(function (h) { var v = steps[i].getAttribute('data-' + h.getAttribute('data-hud')); if (v) gsap.fromTo(h, { opacity: 0 }, { opacity: 1, duration: 0.5, onStart: function () { h.textContent = v; } }); });
      gsap.fromTo(steps[i].querySelectorAll('.w, p, .num'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.7, stagger: 0.04, ease: 'power2.out' });
    }
    go(0);
    var tl = gsap.timeline({ scrollTrigger: { trigger: J, start: 'top top', end: '+=' + (n * 90) + '%', pin: true, scrub: 0.6,
      onUpdate: function (self) { go(Math.min(n - 1, Math.floor(self.progress * n * 0.999))); if (pct) pct.textContent = String(Math.round(self.progress * 100)).padStart(3, '0'); } } });
    tl.fromTo(fill, { scaleY: 0 }, { scaleY: 1, ease: 'none' }, 0);
    if (!gentle) imgs.forEach(function (im, k) { tl.fromTo(im, { scale: 1.3 }, { scale: 1, ease: 'none', duration: 1 / n }, k / n); });
    return function () { J.classList.remove('is-pinned'); };
  } });

  /* ---------- glow cards follow the pointer ---------- */
  document.querySelectorAll('.gcard, .card').forEach(function (c) {
    var r = null;
    c.addEventListener('pointerenter', function () { r = null; });
    window.addEventListener('scroll', function () { r = null; }, { passive: true });
    c.addEventListener('pointermove', function (e) { if (!r) r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); });
  });

  /* ---------- Helix button: icon slides across, label slides back ---------- */
  document.querySelectorAll('.btn').forEach(function (b) {
    if (b.querySelector('.bi')) return;
    var label = document.createElement('span'); label.className = 'bl';
    while (b.firstChild) label.appendChild(b.firstChild);
    var icon = document.createElement('span'); icon.className = 'bi'; icon.setAttribute('aria-hidden', 'true'); icon.textContent = '→';
    b.appendChild(icon); b.appendChild(label); b.classList.add('bv3');
    function slideIn() { var iconW = icon.offsetWidth; icon.style.transform = 'translateX(' + (b.clientWidth - iconW - 12) + 'px)'; label.style.transform = 'translateX(-' + (iconW + 2) + 'px)'; }
    function slideBack() { if (b.matches(':hover') || b.matches(':focus-visible')) return; icon.style.transform = ''; label.style.transform = ''; }
    b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') slideIn(); });
    b.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') slideBack(); });
    b.addEventListener('focus', function () { if (b.matches(':focus-visible')) slideIn(); });
    b.addEventListener('blur', function () { setTimeout(slideBack); });
  });

  /* ---------- counters ---------- */
  gsap.utils.toArray('[data-count]').forEach(function (el) {
    var to = parseFloat(el.getAttribute('data-count')), o = { v: 0 };
    gsap.to(o, { v: to, duration: 1.6, ease: 'power2.out', scrollTrigger: { trigger: el, start: 'top 90%' }, onUpdate: function () { el.textContent = Math.round(o.v); } });
  });

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
