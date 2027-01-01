(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement, kopf = $('.kopf');
  gsap.registerPlugin(ScrollTrigger); ScrollTrigger.config({ ignoreMobileResize: true });

  /* Logo beim Laden: kurz stehen lassen, dann weich nach oben öffnen. Beim Klick auf eine Seite kommt es wieder. */
  const lader = $('.lader'), t0 = performance.now(); let offen; const sichtbarAb = new Promise(r => { offen = r; });
  if (lader) {
    const auf = () => { lader.classList.add('auf'); root.classList.remove('wechsel'); offen(); };
    if (ruhig) { lader.style.display = 'none'; offen(); }
    else {
      const bild1 = performance.getEntriesByName('first-contentful-paint')[0], mind = Math.max(0, (bild1 ? bild1.startTime : t0) + (root.classList.contains('wechsel') || (performance.getEntriesByType('navigation')[0] || {}).type === 'back_forward' ? 480 : 1000) - t0), h = $('main img[fetchpriority=high], .heiss img');
      Promise.race([Promise.all([new Promise(r => setTimeout(r, mind)), h && h.decode ? h.decode().catch(() => {}) : 0]), new Promise(r => setTimeout(r, 2600))]).then(auf);
      addEventListener('click', e => {
        const a = e.target.closest && e.target.closest('a[href]'); if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target || a.hasAttribute('download') || a.origin !== location.origin || !/\/$/.test(a.pathname)) return;
        if (a.pathname === location.pathname && (a.hash || a.href === location.href)) { if (!a.hash) { e.preventDefault(); menue(false); scrollTo({ top: 0, behavior: 'smooth' }); } return; }
        e.preventDefault(); lader.classList.remove('auf'); lader.classList.add('unten'); void lader.offsetWidth; lader.classList.remove('unten'); lader.classList.add('zu');
        try { sessionStorage.wechsel = 1; } catch (x) { /* ohne Speicher startet das Logo einfach neu */ } setTimeout(() => { location.href = a.href; }, 470);
      });
      addEventListener('pageshow', e => { if (e.persisted) { try { sessionStorage.removeItem('wechsel'); } catch (x) { /* nichts zu tun */ } menue(false); lader.classList.remove('zu', 'unten'); lader.classList.add('auf'); } });
    }
  } else offen();

  /* Menü */
  const burger = $('.burger');
  const menue = auf => { if (!burger) return; root.classList.toggle('offen', auf); burger.setAttribute('aria-expanded', auf); document.body.style.overflow = auf ? 'hidden' : ''; };
  if (burger) burger.addEventListener('click', () => menue(!root.classList.contains('offen')));
  addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('offen')) { menue(false); burger.focus(); } });
  matchMedia('(min-width:941px)').addEventListener('change', () => menue(false));

  /* Kopfzeile: Farbe nach Abschnitt, verschwindet beim Runterscrollen */
  let alt = 0; const daumen = $('.daumen'), auftakt = $('.zimmer'), leiste = $('.leiste');
  function kopfzeile() {
    const y = scrollY, vh = innerHeight; let ton = 'hell'; kopf.style.setProperty('--kt', Math.max(0, (leiste ? leiste.offsetHeight : 0) - Math.max(0, y)) + 'px');
    for (const s of $$('main [data-ton]')) { const r = s.getBoundingClientRect(); if (r.top <= 46 && r.bottom > 46) ton = s.dataset.ton; }
    if ($('.abend') && $('.abend').getBoundingClientRect().top <= -vh * .2) ton = 'dunkel'; if ($('.fuss').getBoundingClientRect().top <= 46) ton = 'dunkel';
    kopf.dataset.ton = ton;
    if (!kopf.contains(document.activeElement) || !document.activeElement.matches(':focus-visible')) kopf.classList.toggle('weg', y > alt + 2 && y > 140 && !root.classList.contains('offen')); if (y < alt - 2) kopf.classList.remove('weg');
    kopf.classList.toggle('grund', y > 140); if (daumen) daumen.classList.toggle('da', (auftakt || y > vh * .7) && ($('#anfrage') ? $('#anfrage').getBoundingClientRect().top > vh * .8 : true)); alt = y;
  }
  addEventListener('scroll', kopfzeile, { passive: true }); addEventListener('resize', kopfzeile); kopfzeile();

  /* Anfrage: baut nur die Nachricht, speichert nichts */
  const f = $('form#anfrage');
  if (f) f.addEventListener('submit', e => {
    e.preventDefault(); const d = new FormData(f), m = $('.meldung', f), fehlt = ['name', 'telefon'].filter(n => !String(d.get(n)).trim());
    ['name', 'telefon'].forEach(n => { f.elements[n].classList.toggle('fehlt', fehlt.includes(n)); f.elements[n].setAttribute('aria-invalid', fehlt.includes(n)); });
    if (fehlt.length) { m.textContent = fehlt.length === 2 ? 'Bitte tragen Sie Namen und Telefonnummer ein.' : fehlt[0] === 'name' ? 'Bitte tragen Sie Ihren Namen ein.' : 'Bitte tragen Sie Ihre Telefonnummer ein, damit wir zurückrufen können.'; m.hidden = false; f.elements[fehlt[0]].focus(); return; }
    m.hidden = true; const z = ['Guten Tag,', '', `es geht um: ${d.get('thema')} (${d.get('ort')})`, `Name: ${d.get('name')}`, `Telefon: ${d.get('telefon')}`]; if (d.get('plz')) z.push(`Ort: ${d.get('plz')}`); if (d.get('text')) z.push('', d.get('text'));
    const t = encodeURIComponent(z.join('\n')); if (e.submitter && e.submitter.dataset.weg === 'mail') location.href = `mailto:info@aixclima.de?subject=${encodeURIComponent('Anfrage: ' + d.get('thema'))}&body=${t}`; else open(`https://wa.me/491739225342?text=${t}`, '_blank', 'noopener');
  });

  /* ---------- Kostenlose Beratung: eine Frage nach der anderen. Baut nur die Nachricht, speichert nichts ---------- */
  const quiz = $('.quiz');
  if (quiz) {
    const q = new URLSearchParams(location.search), alle = $$('.frage', quiz), k = $('.quiz-kopf', quiz), stand = $('p', k), grad = $('output', k), zurueck = $('.zurueck', quiz), weiter = $('.weiter', quiz), melde = $('.meldung', quiz), danke = $('.danke');
    const wert = n => { const e = quiz.elements[n]; return e ? String(e.value || '').trim() : ''; }, geraet = (q.get('geraet') || '').slice(0, 80); let i = 0, zeiger = false, t = 34, takt = null;
    const NEU = 'Eine neue Klimaanlage', art = () => { const w = $('[name=wo]:checked', quiz); return w ? w.dataset.art : q.get('fuer') === 'gewerbe' ? 'gewerbe' : 'privat'; };
    const passt = f => (f.dataset.wenn || '').split(' ').filter(Boolean).every(w => w === 'neu' ? !wert('anliegen') || wert('anliegen') === NEU : w === art()), liste = () => alle.filter(passt);
    const antwort = n => n === 'ort' ? wert('ort_frei') || wert('ort') : wert(n), ende = () => liste()[i].dataset.frage === 'daten', dabei = n => passt($(`[data-frage=${n}]`, quiz));
    const fehler = (text, feld) => { melde.textContent = text; melde.hidden = !text; if (feld) feld.focus(); };
    const schaetzung = () => {
      const a = wert('anliegen'), eins = 'Ein Raum kostet mit Einbau meist 2.500 bis 4.000 €.', mehr = 'Mehrere Räume kosten mit Einbau meist 4.000 bis 8.000 €.', rest = ' Das sind Schätzpreise aus unserer Erfahrung. Den genauen Preis bekommen Sie nach dem Termin bei Ihnen.';
      if (a === 'Wartung') return 'Die kleine Wartung kostet 120 bis 180 €, die große mit Prüfung 200 bis 300 €. Das sind Schätzpreise aus unserer Erfahrung.';
      if (a !== NEU) return '';
      if (art() === 'gewerbe') return wert('flaeche') === 'Bis 50 m²' ? eins + rest : 'Größere Flächen planen wir einzeln. Den Preis bekommen Sie nach dem Termin bei Ihnen.';
      return (wert('raeume') === 'Ein Raum' ? eins : wert('raeume') === 'Weiß ich noch nicht' ? eins + ' ' + mehr : mehr) + rest;
    };
    const uebersicht = () => [['Wo', wert('wo')], ['Anliegen', wert('anliegen')], ['Gerät', geraet], ['Räume', dabei('raeume') && wert('raeume')], ['Fläche', dabei('flaeche') && wert('flaeche')], ['Zur Miete', dabei('miete') && wert('miete')], ['Zeitpunkt', wert('wann')], ['Ort', antwort('ort')]].filter(x => x[1]);
    const zeig = (n, fokus) => {
      const l = liste(); i = Math.max(0, Math.min(n, l.length - 1)); alle.forEach(f => f.classList.toggle('da', f === l[i])); fehler('');
      const e = ende(), anteil = i / (l.length - 1), ziel = 34 - 12 * anteil, o = { t };
      quiz.classList.toggle('ende', e); stand.textContent = e ? 'Letzter Schritt' : `Frage ${i + 1} von ${l.length - 1}`; zurueck.hidden = !i; weiter.hidden = e || !antwort(l[i].dataset.frage); k.style.setProperty('--weit', 8 + anteil * 92 + '%');
      const schreib = () => { t = o.t; grad.textContent = Math.round(t) + ' °C'; }; if (takt) takt.kill();
      if (ruhig) { o.t = ziel; schreib(); } else takt = gsap.to(o, { t: ziel, duration: .6, ease: 'power2.out', onUpdate: schreib });
      const a = $('.auswahl', quiz); a.hidden = !e;
      if (e) {
        $('dl', a).replaceChildren(...uebersicht().map(([x, y]) => { const d = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = x; dd.textContent = y; d.append(dt, dd); return d; }));
        $('.schaetzung', a).textContent = schaetzung();
      }
      if (!fokus) return;
      $('legend', l[i]).focus({ preventScroll: true }); const r = quiz.getBoundingClientRect();
      if (r.top < 0 || r.top > innerHeight * .6) scrollTo({ top: scrollY + r.top - 76, behavior: ruhig ? 'auto' : 'smooth' });
      if (!ruhig) gsap.fromTo(l[i], { opacity: 0, x: 18 * fokus }, { opacity: 1, x: 0, duration: .34, ease: 'power3.out', clearProps: 'all', overwrite: true });
    };
    const vor = () => { const n = liste()[i].dataset.frage; if (!antwort(n)) { fehler(n === 'ort' ? 'Bitte wählen Sie einen Ort oder tragen Sie Ihre PLZ ein.' : 'Bitte wählen Sie eine Antwort.'); return; } history.pushState({ quiz: i + 1 }, ''); zeig(i + 1, 1); };
    /* Vorauswahl aus der Adresse: Gewerbe, Ort oder Gerät */
    if (q.get('fuer') === 'gewerbe') { const g = $('.kacheln', quiz); $$('label', g).filter(l => $('[data-art=privat]', l)).forEach(l => g.append(l)); }
    if (geraet) $('[name=anliegen]', quiz).checked = true;
    const ort = (q.get('ort') || '').slice(0, 60); if (ort) { const o = $$('[name=ort]', quiz).find(x => x.value === ort); if (o) o.checked = true; else quiz.elements.ort_frei.value = ort; }
    quiz.classList.add('an'); k.hidden = false; history.replaceState({ quiz: 0 }, ''); zeig(0);
    /* Mit Maus oder Finger geht es nach der Antwort gleich weiter, mit der Tastatur erst über den Knopf */
    quiz.addEventListener('pointerdown', () => { zeiger = true; }); quiz.addEventListener('keydown', () => { zeiger = false; });
    quiz.addEventListener('click', e => {
      const x = e.target; if (x.type !== 'radio' || x.name === 'anruf') return; if (x.name === 'ort') quiz.elements.ort_frei.value = ''; weiter.hidden = false; fehler('');
      if (zeiger) { zeiger = false; const n = i; setTimeout(() => { if (n === i) vor(); }, ruhig ? 0 : 230); }
    });
    quiz.elements.ort_frei.addEventListener('input', () => { if (wert('ort_frei')) $$('[name=ort]', quiz).forEach(x => { x.checked = false; }); weiter.hidden = !antwort('ort'); });
    weiter.addEventListener('click', vor); zurueck.addEventListener('click', () => history.back());
    addEventListener('popstate', e => { if (e.state && e.state.quiz !== undefined && !quiz.hidden) { const n = e.state.quiz; zeig(n, n < i ? -1 : 1); } });
    quiz.addEventListener('submit', e => {
      e.preventDefault(); if (!ende()) { vor(); return; }
      const F = quiz.elements, mail = wert('email'), falsch = ['name', 'telefon'].filter(n => !wert(n));
      if (!falsch.includes('telefon') && wert('telefon').replace(/\D/g, '').length < 5) falsch.push('telefon'); if (mail && !F.email.validity.valid) falsch.push('email');
      ['name', 'telefon', 'email'].forEach(n => { F[n].classList.toggle('fehlt', falsch.includes(n)); F[n].setAttribute('aria-invalid', falsch.includes(n)); });
      if (falsch.length) { const TEXT = { name: falsch[1] === 'telefon' ? 'Bitte tragen Sie Namen und Telefonnummer ein.' : 'Bitte tragen Sie Ihren Namen ein.', telefon: 'Bitte tragen Sie Ihre Telefonnummer ein, damit wir zurückrufen können.', email: 'Die E-Mail-Adresse scheint nicht zu stimmen.' }; fehler(TEXT[falsch[0]], F[falsch[0]]); return; }
      const z = ['Guten Tag,', '', 'ich möchte eine kostenlose Beratung.', '', ...uebersicht().map(([a, b]) => `${a}: ${b}`), '', `Name: ${wert('name')}`, `Telefon: ${wert('telefon')}`];
      if (mail) z.push(`E-Mail: ${mail}`); if (wert('anruf') !== 'Egal') z.push(`Anruf am besten: ${wert('anruf')}`); if (wert('text')) z.push('', wert('text'));
      const txt = encodeURIComponent(z.join('\n')), perMail = Boolean(e.submitter && e.submitter.dataset.weg === 'mail'), url = perMail ? `mailto:info@aixclima.de?subject=${encodeURIComponent('Kostenlose Beratung: ' + wert('anliegen'))}&body=${txt}` : `https://wa.me/491739225342?text=${txt}`;
      if (perMail) location.href = url; else open(url, '_blank', 'noopener');
      $('b', danke).textContent = perMail ? 'Ihrem E-Mail-Programm' : 'WhatsApp'; const a = $('.knopf.rot', danke); a.href = url; if (perMail) a.removeAttribute('target');
      quiz.hidden = true; danke.hidden = false; $('h3', danke).focus({ preventScroll: true }); danke.scrollIntoView({ block: 'center', behavior: ruhig ? 'auto' : 'smooth' });
    });
  }

  /* ---------- Zimmer: draußen flimmert die Hitze, drinnen wird es kühl ---------- */
  if (auftakt) {
    const still = ruhig || /[?&]still/.test(location.search), kuehl = $('.kuehl'), knopf = $('.schalter button'), zahl = $('.schalter output'), hoch = matchMedia('(max-aspect-ratio:1/1)'), weit = matchMedia('(min-aspect-ratio:15/8)');
    const z = { r: 150, t: 22, wind: 0 }; let an = true, sichtbar = true, lauf = null;
    /* Figur im Sessel. Haltung als eine Zahl: 0 bis 3 Stirn wischen, 3 bis 17 zurücklehnen, 17 bis 18 durchatmen */
    const FIG = { n: 19, sp: 5, aus: 3, an: 17 }, fig = { p: FIG.an, alt: -1, da: false }; let figLauf = null; const flaechen = ['heiss', 'kuehl'].map(k => ({ k, c: $('.' + k + ' .mensch'), b: null })).filter(f => f.c);
    const figLaden = () => Promise.all(flaechen.map(f => { const b = new Image(); b.fetchPriority = 'low'; b.src = `/assets/img/mensch-${f.k}${hoch.matches ? '-hoch' : ''}.webp`; return b.decode().then(() => { f.b = b; f.w = b.width / FIG.sp; f.h = b.height / Math.ceil(FIG.n / FIG.sp); f.c.width = f.w; f.c.height = f.h; }); })).then(() => { fig.da = true; fig.alt = -1; figZeig(); flaechen.forEach(f => f.c.classList.add('da')); });
    const figZeig = () => { if (!fig.da || Math.abs(fig.p - fig.alt) < .004) return; fig.alt = fig.p; const i = Math.min(FIG.n - 1, Math.floor(fig.p)), q = fig.p - i;
      for (const f of flaechen) { const x = f.c.getContext('2d'), mal = (j, a) => { x.globalAlpha = a; x.drawImage(f.b, (j % FIG.sp) * f.w, Math.floor(j / FIG.sp) * f.h, f.w, f.h, 0, 0, f.w, f.h); }; x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, f.w, f.h); x.globalCompositeOperation = 'lighter'; mal(i, 1 - q); if (q > .001 && i + 1 < FIG.n) mal(i + 1, q); } };
    const figRuhe = () => { if (!flaechen.length) return; if (figLauf) figLauf.kill(); if (still) { fig.p = an ? FIG.an : FIG.aus; figZeig(); return; }
      figLauf = an ? gsap.timeline({ repeat: -1, yoyo: true, onUpdate: figZeig }).to(fig, { p: FIG.an + 1, duration: 2.6, ease: 'sine.inOut' })
        : gsap.timeline({ repeat: -1, repeatDelay: .5, onUpdate: figZeig }).to(fig, { p: 0, duration: .62, ease: 'power2.inOut' }).to(fig, { p: FIG.aus, duration: .75, ease: 'power1.inOut' }, '+=.14').to(fig, { p: .4, duration: .5, ease: 'power2.inOut' }).to(fig, { p: FIG.aus, duration: .9, ease: 'power2.inOut' }); };
    const figWechsel = dauer => { if (!flaechen.length) return; if (figLauf) figLauf.kill(); if (still) { figRuhe(); return; } figLauf = gsap.timeline({ onUpdate: figZeig, onComplete: figRuhe }); if (an && fig.p < FIG.aus) figLauf.to(fig, { p: FIG.aus, duration: dauer * .3, ease: 'power2.inOut' }, 0);
      figLauf.to(fig, { p: an ? FIG.an : FIG.aus, duration: an ? 1.9 : 1.2, ease: 'power2.inOut' }, an ? dauer * .32 : dauer * .12); };
    const figFertig = (navigator.connection && navigator.connection.saveData ? Promise.reject() : figLaden()).catch(() => {}); hoch.addEventListener('change', () => { figLaden().catch(() => {}); });
    const zeig = () => { kuehl.classList.toggle('ganz', z.r >= 149.5); kuehl.style.visibility = z.r <= .5 ? 'hidden' : ''; kuehl.style.setProperty('--r', z.r + '%'); if (!flaechen.length) auftakt.style.setProperty('--r', z.r + '%'); zahl.textContent = Math.round(z.t) + ' °C'; };
    const schalte = (neu, dauer) => { an = neu; knopf.setAttribute('aria-checked', an); if (lauf) lauf.kill(); figWechsel(dauer); if (still) { Object.assign(z, { r: an ? 150 : 0, t: an ? 22 : 34 }); zeig(); return; }
      lauf = gsap.timeline({ onUpdate: zeig, onComplete: zeig }).to(z, { r: an ? 150 : 0, duration: dauer, ease: an ? 'power1.inOut' : 'power2.inOut' }, 0).to(z, { t: an ? 22 : 34, duration: dauer * .9, ease: 'power1.out' }, 0).to(z, { wind: an ? 1 : 0, duration: an ? .9 : .5, ease: 'power1.out' }, 0); };
    knopf.addEventListener('click', () => schalte(!an, an ? 1.9 : 2.3)); requestAnimationFrame(() => auftakt.classList.add('bereit'));
    /* Beim Laden ist es heiß, dann springt die Anlage an */
    if (!still) { if (scrollY < innerHeight * .4) { Object.assign(z, { r: 0, t: 34 }); knopf.setAttribute('aria-checked', false); zeig(); an = false; fig.p = FIG.aus; figRuhe(); const los = () => gsap.delayedCall(1.7, () => { if (!lauf) schalte(true, 3); }); const h = $('.heiss img'); Promise.all([sichtbarAb, h.decode ? h.decode().catch(() => {}) : 0, Promise.race([figFertig, new Promise(r => setTimeout(r, 2500))])]).then(los); } else { z.wind = 1; figRuhe(); } } else figRuhe();
    ScrollTrigger.create({ trigger: auftakt, start: 'top bottom', end: 'bottom top', onToggle: s => { sichtbar = s.isActive; if (figLauf) figLauf.paused(!sichtbar); } });

    /* Hitzeflimmern im Fenster, nur mit echter Grafikkarte */
    const flimmern = () => {
      const c = $('#hitze'), bild = $('.aussen img'), zwang = /[?&]gl/.test(location.search), g = c.getContext('webgl', { alpha: false, antialias: false, failIfMajorPerformanceCaveat: !zwang }); if (!g) return;
      const info = g.getExtension('WEBGL_debug_renderer_info'); if (!zwang && info && /swiftshader|llvmpipe|software/i.test(g.getParameter(info.UNMASKED_RENDERER_WEBGL))) return;
      const sh = (a, q) => { const x = g.createShader(a); g.shaderSource(x, q); g.compileShader(x); return x; }, p = g.createProgram();
      g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}'));
      g.attachShader(p, sh(g.FRAGMENT_SHADER, `precision mediump float;varying vec2 v;uniform sampler2D b;uniform float t;
        float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*4375.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
        void main(){float s=smoothstep(.12,.5,v.y)*(1.-.85*smoothstep(.52,.80,v.y));vec2 q=vec2(v.x*9.,v.y*26.+t*2.1);vec2 d=vec2(n(q)-.5+(n(q*2.1+7.)-.5)*.5,(n(q+31.)-.5)*.5);vec3 c=texture2D(b,clamp(v+d*.0095*s,.002,.998)).rgb;c*=1.025+.025*sin(t*.7);gl_FragColor=vec4(c,1.);}`));
      g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) return; g.useProgram(p);
      g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(p, 0, 'a'); g.vertexAttribPointer(g.getAttribLocation(p, 'a'), 2, g.FLOAT, false, 0, 0);
      const laden = () => { g.bindTexture(g.TEXTURE_2D, g.createTexture()); [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]].forEach(q => g.texParameteri(g.TEXTURE_2D, q[0], q[1])); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, bild); };
      const mass = () => { const r = c.getBoundingClientRect(), d = Math.min(1.5, devicePixelRatio || 1); c.width = Math.round(r.width * d); c.height = Math.round(r.height * d); g.viewport(0, 0, c.width, c.height); };
      mass(); laden(); addEventListener('resize', mass); hoch.addEventListener('change', () => { bild.addEventListener('load', laden, { once: true }); }); c.addEventListener('webglcontextlost', () => c.classList.remove('da'));
      const T = g.getUniformLocation(p, 't'); gsap.ticker.add(t => { if (!sichtbar) return; g.uniform1f(T, t % 600); g.drawArrays(g.TRIANGLES, 0, 3); }); c.classList.add('da');
    };
    if (!still) { const b = $('.aussen img'); const los = () => { try { flimmern(); } catch (e) { $('#hitze').remove(); } }; if (b.complete && b.naturalWidth) los(); else b.addEventListener('load', los, { once: true }); }

    /* Kühle Luft strömt aus dem Gerät */
    if (!still) {
      const c = $('#brise'), x = c.getContext('2d'); let W, H, d, q; const T = [];
      const mass = () => { const r = c.getBoundingClientRect(); d = Math.min(1.5, devicePixelRatio || 1); W = r.width; H = r.height; c.width = W * d; c.height = H * d; q = hoch.matches ? { x: .07, w: .27, y: .604, k: 1.5, m: W / 1150 } : weit.matches ? { x: .4543, w: .048, y: .300, k: 1, m: H / 900 } : { x: .197, w: .108, y: .300, k: 1, m: H / 900 }; };
      const neu = o => { o.u = Math.random(); o.x = (q.x + o.u * q.w) * W; o.y = q.y * H; o.l = 0; o.m = 110 + Math.random() * 130; o.s = (1.3 + Math.random() * 1.5) * H / 900; o.b = Math.random() < .2 ? 2.4 : 1.2; o.h = []; return o; };
      mass(); addEventListener('resize', mass); for (let i = 0; i < 46; i++) { const o = neu({}); o.l = -Math.random() * 200; T.push(o); }
      let leer = true; gsap.ticker.add(t => { if (!sichtbar || (z.wind < .01 && leer)) return; x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, W, H); leer = z.wind < .01; if (leer) return; x.lineCap = 'round';
        for (const o of T) { if (++o.l < 0) continue; const f = o.l / o.m; if (f >= 1) { neu(o); continue; } o.x += ((o.u - .5) * (.5 + f * 2.6) + f * 1.5 * q.k + Math.sin(o.y * .012 + t * .8 + o.u * 6) * .5) * q.m; o.y += o.s * (1.3 - f * .7); o.h.push(o.x, o.y); if (o.h.length > 56) o.h.splice(0, 2);
          x.beginPath(); x.moveTo(o.h[0], o.h[1]); for (let i = 2; i < o.h.length; i += 2) x.lineTo(o.h[i], o.h[i + 1]); x.strokeStyle = `rgba(255,255,255,${(Math.sin(f * Math.PI) * .62 * z.wind).toFixed(3)})`; x.lineWidth = o.b; x.stroke(); } });
    }
    /* Blick aus dem Fenster verschiebt sich leicht mit der Maus */
    if (!still && matchMedia('(pointer:fine)').matches) { const ax = gsap.quickTo('.aussen', 'x', { duration: 1.1, ease: 'power3.out' }), ay = gsap.quickTo('.aussen', 'y', { duration: 1.1, ease: 'power3.out' }); addEventListener('pointermove', e => { if (sichtbar) { ax((.5 - e.clientX / innerWidth) * 22); ay((.5 - e.clientY / innerHeight) * 14); } }, { passive: true }); }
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

  /* Inverter: beide Kurven zeichnen sich, erst die unruhige, dann die ruhige */
  if ($('.inverter')) gsap.timeline({ scrollTrigger: { trigger: '.inverter', start: 'top 72%' } }).fromTo('.inverter .alt', { '--zug': 1 }, { '--zug': 0, duration: 2.2, ease: 'power1.inOut' }).fromTo('.inverter .neu', { '--zug': 1 }, { '--zug': 0, duration: 2.2, ease: 'power1.inOut' }, .5);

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
  /* Ablauf: die Linie kühlt mit jedem Schritt weiter ab */
  if ($('.ablauf')) { gsap.registerPlugin(ScrollTrigger); const ab = $('.ablauf'); gsap.fromTo(ab, { '--lauf': '100%' }, { '--lauf': '0%', ease: 'none', scrollTrigger: { trigger: ab, start: 'top 88%', end: 'top 45%', scrub: .6 } }); }
  $$('.titel-bild img').forEach(n => gsap.to(n, { yPercent: 8, ease: 'none', scrollTrigger: { trigger: '.titel', start: 'top top', end: 'bottom top', scrub: true } }));
  if ($('.leute-bild') && innerWidth > 940) gsap.fromTo('.leute-bild img', { x: 90 }, { x: 0, ease: 'power2.out', scrollTrigger: { trigger: '.leute-bild', start: 'top bottom', end: 'center center', scrub: .8 } });
  if ($('.karte')) { const kt = gsap.timeline({ scrollTrigger: { trigger: '.karte', start: 'top 68%' } }); kt.from($$('.karte>path:not(.weg)').reverse(), { scale: .82, opacity: 0, transformOrigin: '38% 58%', duration: 1.1, ease: 'power3.out', stagger: { each: .11, ease: 'power1.in' } }).from('.karte .ort', { opacity: 0, duration: .5, stagger: .04 }, '-=.75'); if ($('.karte .weg')) kt.fromTo('.karte .weg', { '--rest': 1 }, { '--rest': 0, duration: 1.3, ease: 'power2.inOut' }, '-=.35'); }

  /* Überschrift im Auftakt */
  if ($('.zimmer h1') && window.SplitText) { gsap.registerPlugin(SplitText); Promise.all([document.fonts.ready, sichtbarAb]).then(() => { SplitText.create('.zimmer .gross', { aria: 'none', type: 'lines', mask: 'lines', linesClass: 'zeile', autoSplit: true, onSplit: s => gsap.from(s.lines, { yPercent: 108, duration: 1.15, ease: 'power4.out', stagger: .13 }) }); }); }

  /* Das Gerät geht beim Hereinscrollen auf */
  if ($('.teile')) mm.add('(min-width:941px)', () => { const li = $$('.teile li'), im = li.map(n => $('img', n)), schritt = () => li[1].offsetLeft - li[0].offsetLeft, hub = () => im[0].offsetTop - im[1].offsetTop;
    const tl = gsap.timeline({ scrollTrigger: { trigger: '.teile', start: 'top 78%', end: 'top 30%', scrub: .7, invalidateOnRefresh: true } }); im.forEach((n, i) => tl.fromTo(n, { x: () => (2 - i) * schritt() * .985, y: () => (i - 2) * hub() * .985 }, { x: 0, y: 0, ease: 'power2.out', duration: 1 }, 0)); tl.fromTo('.teile', { '--linie': 0 }, { '--linie': 1, duration: .3 }, .7); tl.from($$('.teile h3, .teile p'), { opacity: 0, duration: .35, stagger: .03 }, .55); });

  /* Bilderstrecke: ziehen mit der Maus */
  const sr = $('.strecke'); if (sr && matchMedia('(pointer:fine)').matches) { let x0 = 0, s0 = 0, v = 0, l = 0, ziehen = false; sr.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; ziehen = true; x0 = l = e.clientX; s0 = sr.scrollLeft; v = 0; gsap.killTweensOf(sr); sr.setPointerCapture(e.pointerId); }); sr.addEventListener('pointermove', e => { if (!ziehen) return; sr.scrollLeft = s0 - (e.clientX - x0); v = v * .6 + (e.clientX - l) * .4; l = e.clientX; }); const los = () => { if (!ziehen) return; ziehen = false; gsap.to(sr, { scrollLeft: sr.scrollLeft - v * 22, duration: 1.1, ease: 'power3.out' }); }; sr.addEventListener('pointerup', los); sr.addEventListener('pointercancel', los); sr.addEventListener('dragstart', e => e.preventDefault()); }

  addEventListener('load', () => ScrollTrigger.refresh());
})();
