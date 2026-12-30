(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement, kopf = $('.kopf');
  gsap.registerPlugin(ScrollTrigger); ScrollTrigger.config({ ignoreMobileResize: true });

  /* Menü */
  const burger = $('.burger');
  const menue = auf => { root.classList.toggle('offen', auf); burger.setAttribute('aria-expanded', auf); document.body.style.overflow = auf ? 'hidden' : ''; };
  burger.addEventListener('click', () => menue(!root.classList.contains('offen')));
  addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('offen')) { menue(false); burger.focus(); } });
  matchMedia('(min-width:941px)').addEventListener('change', () => menue(false));

  /* Kopfzeile: Farbe nach Abschnitt, verschwindet beim Runterscrollen */
  let alt = 0; const daumen = $('.daumen'), tauch = $('.tauchgang');
  function kopfzeile() {
    const y = scrollY, vh = innerHeight; let ton = 'hell';
    for (const s of $$('main [data-ton]')) { const r = s.getBoundingClientRect(); if (r.top <= 46 && r.bottom > 46) ton = s.dataset.ton; }
    if (tauch) { const r = tauch.getBoundingClientRect(); if (r.top <= 0 && r.bottom > 46 && -r.top > vh * .62) ton = 'dunkel'; }
    if ($('.abend') && $('.abend').getBoundingClientRect().top <= 46) ton = 'dunkel'; if ($('.fuss').getBoundingClientRect().top <= 46) ton = 'dunkel';
    kopf.dataset.ton = ton; const taucht = tauch && tauch.getBoundingClientRect().bottom > 120;
    if (!kopf.contains(document.activeElement) || !document.activeElement.matches(':focus-visible')) kopf.classList.toggle('weg', y > alt + 2 && y > 140 && !root.classList.contains('offen')); if (y < alt - 2) kopf.classList.remove('weg');
    kopf.classList.toggle('grund', y > 140 && !taucht); daumen.classList.toggle('da', (tauch || y > vh * .7) && ($('#anfrage') ? $('#anfrage').getBoundingClientRect().top > vh * .8 : true)); alt = y;
  }
  addEventListener('scroll', kopfzeile, { passive: true }); addEventListener('resize', kopfzeile); kopfzeile();

  /* Anfrage: baut nur die Nachricht, speichert nichts */
  const f = $('#anfrage');
  if (f) f.addEventListener('submit', e => {
    e.preventDefault(); const d = new FormData(f), m = $('.meldung', f), fehlt = ['name', 'telefon'].filter(n => !String(d.get(n)).trim());
    ['name', 'telefon'].forEach(n => { f.elements[n].classList.toggle('fehlt', fehlt.includes(n)); f.elements[n].setAttribute('aria-invalid', fehlt.includes(n)); });
    if (fehlt.length) { m.textContent = fehlt.length === 2 ? 'Bitte tragen Sie Namen und Telefonnummer ein.' : fehlt[0] === 'name' ? 'Bitte tragen Sie Ihren Namen ein.' : 'Bitte tragen Sie Ihre Telefonnummer ein, damit wir zurückrufen können.'; m.hidden = false; f.elements[fehlt[0]].focus(); return; }
    m.hidden = true; const z = ['Guten Tag,', '', `es geht um: ${d.get('thema')} (${d.get('ort')})`, `Name: ${d.get('name')}`, `Telefon: ${d.get('telefon')}`]; if (d.get('plz')) z.push(`Ort: ${d.get('plz')}`); if (d.get('text')) z.push('', d.get('text'));
    const t = encodeURIComponent(z.join('\n')); if (e.submitter && e.submitter.dataset.weg === 'mail') location.href = `mailto:info@aixclima.de?subject=${encodeURIComponent('Anfrage: ' + d.get('thema'))}&body=${t}`; else open(`https://wa.me/491739225342?text=${t}`, '_blank', 'noopener');
  });

  /* ---------- Eisberg ---------- */
  const cv = $('#eis'); let eis = null; const grad = $('#grad');
  if (cv && window.AixEis) {
    const p = '/assets/img/', still = ruhig || /[?&]still/.test(location.search);
    try { eis = AixEis.start(cv, { above: p + 'eis-oben.webp', under: p + 'eis-unten.webp', mask: p + 'eis-maske.webp', digits: p + 'ziffern.webp', frost: p + 'frost.webp', stoff: p + 'eis-stoff.webp', still, immer: /[?&]gl/.test(location.search), dpr: innerWidth < 760 ? 1.75 : 1.6 }); } catch (e) { eis = null; }
    window.__eis = eis; if (!eis) { cv.remove(); $('.regler').remove(); $('.standbild source').srcset = '/assets/img/hero-21-mobil.webp'; $('.standbild img').src = '/assets/img/hero-21.webp';
      const lauf = document.createElement('div'), tief = document.createElement('div'); lauf.className = 'ersatz'; tief.className = 'ersatz-tief'; const st = $('.standbild'); st.replaceWith(lauf); lauf.append(st, tief);
      gsap.to(lauf, { y: () => lauf.offsetHeight - tief.offsetTop - tief.offsetHeight, ease: 'none', scrollTrigger: { invalidateOnRefresh: true, trigger: '.tauchgang', start: 'top top', end: 'bottom bottom', scrub: true } }); }
    if (eis) {
      const wert = { t: still ? 21 : 34 }; let lauf = null; eis.temp = wert.t;
      const zeig = () => { const n = Math.round(wert.t); eis.temp = wert.t; grad.value = n; grad.setAttribute('aria-valuetext', n + ' Grad'); $('.regler output').textContent = n + ' °C'; if (still) eis.draw(); };
      const auf = (z, dauer) => { if (lauf) lauf.kill(); lauf = gsap.to(wert, { t: z, duration: still ? 0 : dauer, ease: 'power2.out', onUpdate: zeig, onComplete: zeig }); };
      grad.addEventListener('input', () => { const z = +grad.value; if (lauf) lauf.kill(); lauf = gsap.to(wert, { t: z, duration: still ? 0 : .55, ease: 'power2.out', onUpdate: () => { eis.temp = wert.t; if (still) eis.draw(); } }); grad.setAttribute('aria-valuetext', z + ' Grad'); $('.regler output').textContent = z + ' °C'; });
      let ziel = 21; $$('.regler button').forEach(b => b.addEventListener('click', () => { ziel = Math.max(16, Math.min(35, +grad.value + +b.dataset.schritt)); auf(ziel, .5); grad.value = ziel; }));
      /* Auftakt: Hitze liegt über dem Eis, dann springt die Anlage an */
      eis.ready.then(() => { cv.classList.add('da'); if (still) { zeig(); return; } zeig(); if (scrollY < innerHeight * .5) lauf = gsap.to(wert, { t: 21, duration: 3.6, delay: .75, ease: 'power2.inOut', onUpdate: zeig, onComplete: zeig }); else { wert.t = 21; zeig(); } }).catch(() => cv.remove());
      const weg = $('.tauchgang');
      ScrollTrigger.create({ trigger: weg, start: 'top top', end: 'bottom bottom', onUpdate: s => { eis.scroll = s.progress; if (still) eis.draw(); }, onRefresh: s => { eis.scroll = s.progress; } });
      ScrollTrigger.create({ trigger: weg, start: 'top bottom', end: 'bottom top', onToggle: s => { eis.on = s.isActive; } });
      if (!still && matchMedia('(pointer:fine)').matches) addEventListener('pointermove', e => { eis.mx = e.clientX / innerWidth * 2 - 1; eis.my = e.clientY / innerHeight * 2 - 1; }, { passive: true });
    }
  }

  /* ---------- Pegel-Linien: Ausschlag folgt der Lautstärke ---------- */
  const linien = $$('.pegel li').map(li => ({ p: $('path', li), db: +li.style.getPropertyValue('--p') })); const st = { a: ruhig ? 1 : 0, t: 0 };
  function pegel() { for (const l of linien) { const amp = 28 * Math.pow((l.db - 12) / 28, 1.25) * st.a; let d = ''; for (let x = 0; x <= 600; x += 4) { const h = Math.sin(x / 600 * Math.PI); const y = 30 + amp * h * (Math.sin(x * .11 + st.t * 2.1) * .55 + Math.sin(x * .19 - st.t * 3.1 + l.db) * .3 + Math.sin(x * .43 + st.t * 4.3) * .15); d += (x ? 'L' : 'M') + x + ' ' + y.toFixed(1); } l.p.setAttribute('d', d); } }
  if (linien.length) { pegel(); if (!ruhig) { let an = false; gsap.ticker.add((t) => { if (an) { st.t = t; pegel(); } }); ScrollTrigger.create({ trigger: '.pegel', start: 'top 92%', end: 'bottom top', onToggle: s => { an = s.isActive; if (an) gsap.to(st, { a: 1, duration: 1.4, ease: 'power2.out', overwrite: true }); } }); } }

  if (ruhig) return;

  /* ---------- Luftstrom aus dem Gerät ---------- */
  const luft = $('#luft');
  if (luft) {
    const c = luft.getContext('2d'), geraet = $('.still-geraet img'); let W, H, d, gx, gy, gw, an = false; const T = []; const k = { v: 0 };
    const mass = () => { const r = luft.getBoundingClientRect(), g = geraet.getBoundingClientRect(); d = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; luft.width = W * d; luft.height = H * d; gx = g.left - r.left + g.width * .10; gw = g.width * .72; gy = g.top - r.top + g.height * .93; };
    const neu = o => { o.u = Math.random(); o.x = gx + o.u * gw; o.y = gy; o.l = 0; o.m = 90 + Math.random() * 110; o.s = 2.2 + Math.random() * 2.6; o.w = Math.random() < .12 ? 2.4 : 1.1; o.h = []; return o; };
    mass(); addEventListener('resize', mass); for (let i = 0; i < (innerWidth < 760 ? 60 : 130); i++) { const o = neu({}); o.l = -Math.random() * 150; T.push(o); }
    gsap.ticker.add(t => { if (!an) return; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); c.lineCap = 'round';
      for (const o of T) { if (++o.l < 0) continue; const f = o.l / o.m; if (f >= 1 || o.y > H + 20) { neu(o); continue; }
        const quer = (o.u - .5) * (1.2 + f * 5.2); o.x += (quer + Math.sin(o.y * .011 + t * .9 + o.u * 7) * .9) * k.v; o.y += o.s * (1.25 - f * .55) * k.v; o.h.push(o.x, o.y); if (o.h.length > 44) o.h.splice(0, 2);
        c.beginPath(); c.moveTo(o.h[0], o.h[1]); for (let i = 2; i < o.h.length; i += 2) c.lineTo(o.h[i], o.h[i + 1]); c.strokeStyle = `rgba(74,150,184,${(Math.sin(f * Math.PI) * .46 * k.v).toFixed(3)})`; c.lineWidth = o.w; c.stroke(); } });
    ScrollTrigger.create({ trigger: '.still-geraet', start: 'top 70%', end: 'bottom -20%', onToggle: s => { an = s.isActive; if (an) { mass(); gsap.to(k, { v: 1, duration: 2, ease: 'power1.in', overwrite: true }); } } });
    gsap.from(geraet, { y: -40, ease: 'none', scrollTrigger: { trigger: '.still', start: 'top bottom', end: 'top 10%', scrub: true } });
  }

  const mm = gsap.matchMedia();
  mm.add('(min-width:761px)', () => {
    /* Schollen treiben auseinander */
    if ($('.see .schollen')) {
      const s = { trigger: '.schollen', start: 'top bottom', end: 'bottom top', scrub: 1.1 };
      [['.s1', -26, 46, -2.2], ['.s2', 44, -70, 2.6], ['.s3', -46, 34, 1.8], ['.s4', 34, -40, -1.8]].forEach(([q, x, y, r]) => gsap.fromTo(q, { x: -x * .7, y: -y, rotation: -r }, { x, y, rotation: r, ease: 'none', scrollTrigger: s }));
      $$('.treib').forEach((n, i) => gsap.fromTo(n, { y: 40 + i % 5 * 24, x: i % 2 ? 40 : -40 }, { y: -50 - i % 5 * 34, x: i % 2 ? -50 : 60, rotation: i % 2 ? 26 : -30, ease: 'none', scrollTrigger: s }));
    }
  });
  mm.add('(max-width:760px)', () => { $$('.schollen .scholle').forEach((n, i) => gsap.fromTo(n, { x: i % 2 ? 22 : -22, rotation: i % 2 ? 1.6 : -1.6 }, { x: i % 2 ? -14 : 14, rotation: i % 2 ? -1.2 : 1.2, ease: 'none', scrollTrigger: { trigger: n, start: 'top bottom', end: 'bottom top', scrub: 1 } })); });
  $$('.abend-bild img').forEach(n => gsap.fromTo(n, { scale: 1.12, yPercent: -3 }, { scale: 1, yPercent: 0, ease: 'none', scrollTrigger: { trigger: n.closest('section'), start: 'top bottom', end: 'top top', scrub: true } }));
  if ($('.preise-bild')) gsap.fromTo('.preise-bild', { yPercent: -4 }, { yPercent: 4, ease: 'none', scrollTrigger: { trigger: '.preise', start: 'top bottom', end: 'bottom top', scrub: true } });
  $$('.titel-bild img').forEach(n => gsap.to(n, { yPercent: 8, ease: 'none', scrollTrigger: { trigger: '.titel', start: 'top top', end: 'bottom top', scrub: true } }));
  if ($('.leute-bild') && innerWidth > 940) gsap.fromTo('.leute-bild img', { x: 90 }, { x: 0, ease: 'power2.out', scrollTrigger: { trigger: '.leute-bild', start: 'top bottom', end: 'center center', scrub: .8 } });
  if ($('.karte')) { const kt = gsap.timeline({ scrollTrigger: { trigger: '.karte', start: 'top 68%' } }); kt.from($$('.karte>path').reverse(), { scale: .82, opacity: 0, transformOrigin: '38% 58%', duration: 1.1, ease: 'power3.out', stagger: { each: .11, ease: 'power1.in' } }).from('.karte .ort', { opacity: 0, duration: .5, stagger: .04 }, '-=.75'); }

  /* Überschrift im Auftakt */
  if ($('.oben h1') && window.SplitText) { gsap.registerPlugin(SplitText); document.fonts.ready.then(() => { SplitText.create('.oben .gross', { aria: 'none', type: 'lines', mask: 'lines', autoSplit: true, onSplit: s => gsap.from(s.lines, { yPercent: 108, duration: 1.15, ease: 'power4.out', stagger: .13 }) }); }); }

  /* Bilderstrecke: ziehen mit der Maus */
  const sr = $('.strecke'); if (sr && matchMedia('(pointer:fine)').matches) { let x0 = 0, s0 = 0, v = 0, l = 0, ziehen = false; sr.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; ziehen = true; x0 = l = e.clientX; s0 = sr.scrollLeft; v = 0; gsap.killTweensOf(sr); sr.setPointerCapture(e.pointerId); }); sr.addEventListener('pointermove', e => { if (!ziehen) return; sr.scrollLeft = s0 - (e.clientX - x0); v = v * .6 + (e.clientX - l) * .4; l = e.clientX; }); const los = () => { if (!ziehen) return; ziehen = false; gsap.to(sr, { scrollLeft: sr.scrollLeft - v * 22, duration: 1.1, ease: 'power3.out' }); }; sr.addEventListener('pointerup', los); sr.addEventListener('pointercancel', los); sr.addEventListener('dragstart', e => e.preventDefault()); }

  addEventListener('load', () => ScrollTrigger.refresh());
})();
