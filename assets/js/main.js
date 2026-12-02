/* BogusConsulting – Interaktionen & GSAP-Animationen */
(() => {
  const d = document;
  const html = d.documentElement;
  const BASE = d.currentScript ? d.currentScript.src : location.href;
  const $ = (s, c = d) => c.querySelector(s);
  const $$ = (s, c = d) => [...c.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const hasGsap = typeof window.gsap !== 'undefined' && typeof window.ScrollTrigger !== 'undefined';
  const anim = hasGsap && !reduce;
  if (!anim) html.classList.add('no-anim');

  let smoother = null;
  const refresh = () => { if (hasGsap) ScrollTrigger.refresh(); };

  /* ---------- Scrollen zu Ankern ---------- */
  function scrollToTarget(target) {
    if (!target) return;
    if (smoother) smoother.scrollTo(target, true, 'top 96px');
    else target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    const focusEl = target.matches('section') ? (target.querySelector('h1, h2') || target) : target;
    if (!focusEl.hasAttribute('tabindex')) focusEl.setAttribute('tabindex', '-1');
    focusEl.focus({ preventScroll: true });
  }
  d.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const id = a.getAttribute('href');
    if (id.length < 2) return;
    const target = d.getElementById(id.slice(1));
    if (!target) return;
    e.preventDefault();
    if (menuOpen) setMenu(false, true);
    scrollToTarget(target);
    history.replaceState(null, '', id === '#top' ? location.pathname : id);
  });

  /* ---------- Mobiles Menü ---------- */
  const toggle = $('.nav__toggle');
  const menu = $('#menu');
  let menuOpen = false;
  function setMenu(open, instant) {
    menuOpen = open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen');
    if (smoother) smoother.paused(open);
    updateFloat();
    const r = toggle.getBoundingClientRect();
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const R = Math.hypot(Math.max(cx, innerWidth - cx), Math.max(cy, innerHeight - cy));
    if (open) {
      menu.hidden = false;
      html.style.overflow = 'hidden';
      if (anim) {
        gsap.fromTo(menu, { clipPath: `circle(0px at ${cx}px ${cy}px)` }, { clipPath: `circle(${R}px at ${cx}px ${cy}px)`, duration: 0.7, ease: 'expo.inOut' });
        gsap.fromTo('.menu__links a, .menu__foot > *', { y: 30, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.7, ease: 'expo.out', stagger: 0.05, delay: 0.25 });
      }
      $('.menu__links a').focus({ preventScroll: true });
    } else {
      html.style.overflow = '';
      const done = () => { menu.hidden = true; };
      if (anim && !instant) gsap.to(menu, { clipPath: `circle(0px at ${cx}px ${cy}px)`, duration: 0.5, ease: 'expo.inOut', onComplete: done });
      else done();
      if (!instant) toggle.focus({ preventScroll: true });
    }
  }
  toggle.addEventListener('click', () => setMenu(!menuOpen));
  d.addEventListener('keydown', (e) => { if (e.key === 'Escape' && menuOpen) setMenu(false); });

  /* ---------- Schwebender CTA ---------- */
  const floatCta = $('[data-float-cta]');
  let pastHero = false, atCta = false;
  function updateFloat() { if (floatCta) floatCta.classList.toggle('is-visible', pastHero && !atCta && !menuOpen); }

  /* ---------- FAQ ---------- */
  $$('.qa button').forEach((btn) => {
    btn.addEventListener('click', () => {
      const panel = d.getElementById(btn.getAttribute('aria-controls'));
      const open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      if (!open) {
        panel.hidden = false;
        if (anim) gsap.fromTo(panel, { height: 0, opacity: 0 }, { height: 'auto', opacity: 1, duration: 0.5, ease: 'expo.out', onComplete: refresh });
        else refresh();
      } else if (anim) {
        gsap.to(panel, { height: 0, opacity: 0, duration: 0.3, ease: 'power2.inOut', onComplete: () => { panel.hidden = true; gsap.set(panel, { clearProps: 'height,opacity' }); refresh(); } });
      } else { panel.hidden = true; refresh(); }
    });
  });

  /* ---------- Anfrage-Funnel ---------- */
  const funnel = $('[data-funnel]');
  if (funnel) {
    const panes = $$('.funnel__pane', funnel);
    const done = $('.funnel__done', funnel);
    const next = $('[data-funnel-next]', funnel);
    const back = $('[data-funnel-back]', funnel);
    const count = $('[data-funnel-count]', funnel);
    const bar = $('[data-funnel-progress]', funnel);
    const err = $('[data-funnel-error]', funnel);
    let step = 0;
    const label = (t) => { next.lastChild.textContent = t; };
    function show(i, dir = 1) {
      const from = panes[step], to = panes[i];
      if (from !== to) {
        from.classList.remove('is-active'); from.hidden = true;
        to.hidden = false; to.classList.add('is-active');
        if (anim) gsap.fromTo(to, { x: 24 * dir, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: 0.5, ease: 'expo.out' });
        const first = $('input', to);
        if (first && i > 0) first.focus({ preventScroll: true });
      }
      step = i;
      count.textContent = `Schritt ${i + 1} von ${panes.length}`;
      bar.style.transform = `scaleX(${(i + 1) / panes.length})`;
      back.hidden = i === 0;
      label(i === panes.length - 1 ? 'Anfrage senden' : 'Weiter');
      err.textContent = '';
      refresh();
    }
    function validate() {
      const pane = panes[step];
      $$('[aria-invalid]', pane).forEach((el) => el.removeAttribute('aria-invalid'));
      if (step === 0 && !$('input[name="ziel"]:checked', pane)) { err.textContent = 'Bitte wählen Sie eine Option aus.'; return false; }
      if (step === 2) {
        const missing = $$('input[required]', pane).filter((el) => (el.type === 'checkbox' ? !el.checked : !el.value.trim()));
        if (missing.length) {
          missing.forEach((el) => el.setAttribute('aria-invalid', 'true'));
          err.textContent = missing.some((el) => el.type !== 'checkbox')
            ? 'Bitte geben Sie Ihren Namen und eine Telefonnummer oder E-Mail-Adresse an.'
            : 'Bitte stimmen Sie der Verarbeitung Ihrer Angaben zu.';
          missing[0].focus();
          return false;
        }
      }
      return true;
    }
    function submit() {
      const f = new FormData(funnel);
      const v = (k) => (f.get(k) || '').toString().trim() || '–';
      const body = [
        'Hallo,', '', 'ich interessiere mich für ein kostenloses Erstgespräch.', '',
        `Ziel: ${v('ziel')}`, `Branche: ${v('branche')}`, `Ort: ${v('ort')}`, `Name: ${v('name')}`, `Kontakt: ${v('kontakt')}`,
        '', 'Viele Grüße', v('name'),
      ].join('\n');
      const subject = `Anfrage Erstgespräch – ${v('name')}`;
      location.href = `mailto:issabogus5@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      panes[step].hidden = true;
      done.hidden = false;
      $('.funnel__nav', funnel).hidden = true;
      count.textContent = 'Fertig';
      bar.style.transform = 'scaleX(1)';
      if (anim) gsap.fromTo(done, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: 'expo.out' });
      done.focus();
      refresh();
    }
    next.addEventListener('click', () => {
      if (!validate()) return;
      if (step < panes.length - 1) show(step + 1, 1); else submit();
    });
    back.addEventListener('click', () => { if (step > 0) show(step - 1, -1); });
    funnel.addEventListener('submit', (e) => { e.preventDefault(); next.click(); });
    // Eine Auswahl in Schritt 1 springt automatisch weiter
    $$('input[name="ziel"]', funnel).forEach((r) => r.addEventListener('change', () => { setTimeout(() => { if (step === 0) next.click(); }, 260); }));
    $$('input', funnel).forEach((el) => el.addEventListener('input', () => el.removeAttribute('aria-invalid')));
    show(0);
  }

  /* ---------- System-Story: Bildschirme wechseln ---------- */
  const sysSteps = $$('[data-steps] li');
  const screens = $$('.screen');
  let sysCurrent = 0;
  function playScreen(n) {
    if (!anim) return;
    const s = screens[n];
    if (n === 0) gsap.fromTo($$('.radar__dot, .chips span', s), { scale: 0.6, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, stagger: 0.06, duration: 0.5, ease: 'back.out(2)', delay: 0.2 });
    if (n === 1) {
      gsap.fromTo($$('.feed-post, .post', s), { y: 60 }, { y: -30, duration: 1.6, ease: 'expo.out' });
      gsap.fromTo($('.post__shine', s), { xPercent: -60 }, { xPercent: 60, duration: 1.2, ease: 'power2.inOut', delay: 0.6 });
    }
    if (n === 2) gsap.fromTo(s.children, { y: 18, autoAlpha: 0 }, { y: 0, autoAlpha: 1, stagger: 0.06, duration: 0.6, ease: 'expo.out', delay: 0.1 });
    if (n === 3) {
      gsap.timeline({ delay: 0.2 })
        .fromTo($('.mform__progress span', s), { scaleX: 0.5, transformOrigin: 'left' }, { scaleX: 1, duration: 0.6, ease: 'expo.out' })
        .fromTo($('.is-picked', s), { scale: 0.96 }, { scale: 1, duration: 0.4, ease: 'back.out(3)' }, 0.3)
        .fromTo($('.mform__done', s), { y: 20, autoAlpha: 0, scale: 0.96 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.7, ease: 'expo.out' }, 0.9);
    }
    if (n === 4) gsap.fromTo($$('.dash__bars i', s), { scaleY: 0 }, { scaleY: 1, stagger: 0.06, duration: 0.8, ease: 'expo.out', delay: 0.15 });
  }
  function setStep(n) {
    if (n === sysCurrent || n < 0) return;
    const dir = n > sysCurrent ? 1 : -1;
    sysSteps.forEach((li, i) => li.classList.toggle('is-active', i === n));
    const prev = screens[sysCurrent], nextS = screens[n];
    if (anim) {
      gsap.to(prev, { autoAlpha: 0, yPercent: -6 * dir, scale: 0.97, duration: 0.45, ease: 'power3.inOut', onComplete: () => prev.classList.remove('is-active') });
      nextS.classList.add('is-active');
      gsap.fromTo(nextS, { autoAlpha: 0, yPercent: 6 * dir, scale: 0.97 }, { autoAlpha: 1, yPercent: 0, scale: 1, duration: 0.6, ease: 'power3.out', delay: 0.08 });
    } else {
      screens.forEach((s, i) => s.classList.toggle('is-active', i === n));
    }
    sysCurrent = n;
    const prog = $('[data-system-progress]');
    if (prog) prog.style.transform = `scaleX(${(n + 1) / sysSteps.length})`;
    playScreen(n);
  }

  /* ---------- Ohne Animation endet das Skript hier ---------- */
  if (!anim) {
    const pre = $('.preloader'); if (pre) pre.remove();
    sysSteps.forEach((li) => li.classList.add('is-active'));
    const ping = $('[data-ping]'); if (ping) ping.style.opacity = '1';
    pastHero = true; updateFloat();
    return;
  }

  /* ======================================================================
     GSAP
     ====================================================================== */
  gsap.registerPlugin(ScrollTrigger, SplitText);
  if (window.ScrollSmoother) gsap.registerPlugin(ScrollSmoother);
  gsap.config({ nullTargetWarn: false });

  if (fine && window.ScrollSmoother && innerWidth > 1100) {
    smoother = ScrollSmoother.create({ wrapper: '#smooth-wrapper', content: '#smooth-content', smooth: 1.1, effects: true });
  }

  /* ---------- Hero: Intro ---------- */
  const failsafe = setTimeout(() => html.classList.add('no-anim'), 4500);
  let introDone = false;
  const heroIntro = gsap.timeline({ paused: true, onStart: () => clearTimeout(failsafe) });
  heroIntro
    .fromTo('.hero__line-in', { yPercent: 105, y: 0 }, { yPercent: 0, y: 0, duration: 1.2, ease: 'expo.out', stagger: 0.1 })
    .fromTo('[data-hero-in]', { y: 24, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.08 }, 0.35)
    .fromTo('.hero__stage', { autoAlpha: 0, scale: 0.94 }, { autoAlpha: 1, scale: 1, duration: 1.4, ease: 'expo.out' }, 0.1)
    .add(() => { introDone = true; start3DIntro(); startRotator(); }, 0.4);

  const pre = $('.preloader');
  const seen = html.classList.contains('intro-seen');
  if (pre && !seen) {
    const pl = gsap.timeline({ onComplete: () => pre.remove() });
    pl.fromTo('.pl-bar--1', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.7, ease: 'expo.out' }, 0.1)
      .fromTo('.pl-bar--2', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.7, ease: 'expo.out' }, 0.22)
      .fromTo('.pl-dot', { scale: 0.4, autoAlpha: 0, transformOrigin: '50% 50%' }, { scale: 1, autoAlpha: 1, duration: 0.6, ease: 'back.out(3)' }, 0.55)
      .to('.preloader__mark', { scale: 0.9, autoAlpha: 0, duration: 0.4, ease: 'power2.in' }, 1.15)
      .to(pre, { yPercent: -100, duration: 0.9, ease: 'expo.inOut' }, 1.3)
      .add(() => heroIntro.play(), 1.55);
  } else {
    if (pre) pre.remove();
    gsap.delayedCall(0.05, () => heroIntro.play());
  }

  /* ---------- Hero: Wort-Rotation + Benachrichtigung ---------- */
  const rot = $('[data-rotator]');
  const words = $$('.rotator__word', rot);
  const wordsBox = $('.rotator__words', rot);
  const ping = $('[data-ping]');
  const pings = [
    ['Neue Anfrage', 'Über Ihre Landingpage', 'bell'],
    ['Rückruf gewünscht', 'Kfz-Gutachten nach Unfall', 'phone'],
    ['Neue Bewerbung', 'Kfz-Mechatroniker (m/w/d)', 'user-round'],
    ['Termin gebucht', 'Erstberatung, Donnerstag 10:30', 'calendar-check'],
  ];
  let wi = 0, heroVisible = true;
  let pulseDot = () => {};
  gsap.set(words.slice(1), { yPercent: 110 });
  rot.classList.add('is-ready');
  const fitWord = () => gsap.set(wordsBox, { width: words[wi].offsetWidth });
  fitWord();
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(fitWord);
  window.addEventListener('resize', fitWord);
  function setPing(i, animate) {
    const [t, s, icon] = pings[i];
    const swap = () => {
      $('.ping__title', ping).textContent = t;
      $('.ping__text', ping).textContent = s;
      $('.ping__icon use', ping).setAttribute('href', `#i-${icon}`);
    };
    if (!animate) { swap(); return; }
    gsap.timeline()
      .to(ping, { y: -8, autoAlpha: 0, scale: 0.97, duration: 0.25, ease: 'power2.in', onComplete: swap })
      .fromTo(ping, { y: 12, autoAlpha: 0, scale: 0.96 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.6, ease: 'expo.out' })
      .add(() => pulseDot(), 0.25);
  }
  function rotate() {
    if (!heroVisible || d.hidden) { gsap.delayedCall(1, rotate); return; }
    const cur = words[wi];
    wi = (wi + 1) % words.length;
    const nxt = words[wi];
    gsap.timeline()
      .to(cur, { yPercent: -110, duration: 0.6, ease: 'expo.inOut' })
      .fromTo(nxt, { yPercent: 110 }, { yPercent: 0, duration: 0.6, ease: 'expo.inOut' }, 0)
      .to(wordsBox, { width: nxt.offsetWidth, duration: 0.6, ease: 'expo.inOut' }, 0);
    setPing(wi, true);
    gsap.delayedCall(2.8, rotate);
  }
  function startRotator() {
    setPing(0, false);
    gsap.fromTo(ping, { y: 14, autoAlpha: 0, scale: 0.96 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.8, ease: 'expo.out', delay: 0.9, onStart: () => pulseDot() });
    gsap.delayedCall(3.2, rotate);
  }

  /* ---------- Hero: 3D-Bildmarke ---------- */
  let hero3d = null;
  const stage = $('.hero__stage');
  const glOk = (() => { try { const c = d.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
  function start3DIntro() {
    if (!hero3d || hero3d.introPlayed || !introDone) return;
    hero3d.introPlayed = true;
    const st = hero3d.state, rest = hero3d.dotRest;
    gsap.fromTo(st, { ry: -1.7, rx: 0.35, y: -24, scale: 0.82 }, { ry: -0.42, rx: -0.1, y: 0, scale: 1, duration: 2, ease: 'expo.out' });
    gsap.fromTo(st, { dotX: rest.x + 40, dotY: rest.y + 90, dotScale: 0.35 }, { dotX: rest.x, dotY: rest.y, dotScale: 1, duration: 1.6, delay: 0.55, ease: 'elastic.out(1, 0.55)' });
  }
  if (glOk && stage) {
    import(new URL('hero3d.js', BASE).href).then(({ createHero }) => {
      hero3d = createHero($('.hero__canvas', stage), { maxDpr: fine ? 1.75 : 1.5 });
      if (!introDone) { hero3d.state.ry = -1.7; hero3d.state.scale = 0.82; }
      stage.classList.add('is-3d');
      if (heroVisible && !d.hidden) hero3d.start();
      pulseDot = () => gsap.fromTo(hero3d.state, { dotScale: 1.35 }, { dotScale: 1, duration: 1, ease: 'elastic.out(1, 0.4)' });
      start3DIntro();
      if (fine) {
        window.addEventListener('pointermove', (e) => {
          hero3d.state.pointerX = (e.clientX / innerWidth - 0.5) * 2;
          hero3d.state.pointerY = (e.clientY / innerHeight - 0.5) * 2;
        }, { passive: true });
      }
      gsap.to(hero3d.state, { scrollRy: 0.9, scrollRx: 0.3, scrollY: 36, scrollScale: 0.86, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    }).catch(() => { /* Standbild bleibt sichtbar */ });
  }
  ScrollTrigger.create({
    trigger: '.hero', start: 'top bottom', end: 'bottom top',
    onToggle: (self) => {
      heroVisible = self.isActive;
      if (hero3d) { if (self.isActive && !d.hidden) hero3d.start(); else hero3d.stop(); }
    },
  });
  d.addEventListener('visibilitychange', () => { if (hero3d) { if (d.hidden || !heroVisible) hero3d.stop(); else hero3d.start(); } });

  /* ---------- Navigation ein-/ausblenden, schwebender CTA ---------- */
  const nav = $('[data-nav]');
  ScrollTrigger.create({
    start: 0, end: 'max',
    onUpdate: (self) => nav.classList.toggle('is-hidden', self.direction === 1 && self.scroll() > 240 && !menuOpen),
  });
  ScrollTrigger.create({ trigger: '.hero', start: 'bottom 60%', onEnter: () => { pastHero = true; updateFloat(); }, onLeaveBack: () => { pastHero = false; updateFloat(); } });
  ScrollTrigger.create({ trigger: '#kontakt', start: 'top 85%', endTrigger: '.footer', end: 'bottom bottom', onToggle: (s) => { atCta = s.isActive; updateFloat(); } });

  /* ---------- Region-Laufband ---------- */
  const marquee = gsap.to('.region__track', { xPercent: -100, duration: 38, ease: 'none', repeat: -1 });
  ScrollTrigger.create({
    trigger: '.region', start: 'top bottom', end: 'bottom top',
    onToggle: (s) => (s.isActive ? marquee.play() : marquee.pause()),
    onUpdate: (s) => {
      const v = Math.min(5, 1 + Math.abs(s.getVelocity()) / 500);
      gsap.to(marquee, { timeScale: v, duration: 0.2, overwrite: true, onComplete: () => gsap.to(marquee, { timeScale: 1, duration: 1.2, ease: 'power2.out' }) });
    },
  });

  /* ---------- Überschriften: Zeilen-Reveal ---------- */
  $$('[data-split]').forEach((el) => {
    SplitText.create(el, {
      type: 'lines', mask: 'lines', autoSplit: true,
      onSplit: (self) => gsap.from(self.lines, {
        yPercent: 105, duration: 1.1, ease: 'expo.out', stagger: 0.09,
        scrollTrigger: { trigger: el, start: 'top 88%', once: true },
      }),
    });
  });

  /* ---------- Problem-Karten ---------- */
  gsap.set('.pain', { y: 40, autoAlpha: 0 });
  ScrollTrigger.batch('.pain', {
    start: 'top 90%', once: true,
    onEnter: (els) => gsap.to(els, { y: 0, autoAlpha: 1, duration: 0.9, ease: 'expo.out', stagger: 0.08 }),
  });

  /* ---------- Statement: Wörter lesen sich ein, Balken schiebt sich hinter "System" ---------- */
  const statement = $('[data-statement]');
  if (statement) {
    const hl = $('.hl', statement);
    const split = SplitText.create(statement, { type: 'words', ignore: '.hl' });
    const words2 = split.words;
    const hlAfter = words2.findIndex((w) => w.compareDocumentPosition(hl) & Node.DOCUMENT_POSITION_PRECEDING);
    const at = (hlAfter < 0 ? words2.length : hlAfter) * 0.1;
    gsap.set(words2, { opacity: 0.14 });
    gsap.set('.hl__bar', { scaleX: 0 });
    gsap.set('.hl__text', { color: '#000', opacity: 0.14 });
    gsap.timeline({ scrollTrigger: { trigger: statement, start: 'top 82%', end: 'bottom 50%', scrub: 0.6 } })
      .to(words2, { opacity: 1, stagger: 0.1, duration: 0.3, ease: 'none' }, 0)
      .to('.hl__text', { opacity: 1, duration: 0.2, ease: 'none' }, at)
      .to('.hl__bar', { scaleX: 1, duration: 0.45, ease: 'power2.inOut' }, at + 0.1)
      .to('.hl__text', { color: '#fff', duration: 0.2, ease: 'none' }, at + 0.3);
  }

  /* ---------- Bento: animierte Mockups (laufen nur, solange sichtbar) ---------- */
  function whenVisible(el, tl) {
    ScrollTrigger.create({ trigger: el, start: 'top 85%', end: 'bottom 10%', onToggle: (s) => (s.isActive ? tl.play() : tl.pause()) });
  }

  // Lead-Benachrichtigungen
  const notifBox = $('[data-notifs]');
  if (notifBox) {
    const data = [
      ['Neue Anfrage', 'Keramikversiegelung, Mönchengladbach', 'bell'],
      ['Rückruf gewünscht', 'Kfz-Gutachten nach Unfall', 'phone'],
      ['Termin gebucht', 'Erstberatung, Donnerstag 10:30', 'calendar-check'],
      ['Neue Anfrage', 'Laserbehandlung, Neuss', 'bell'],
      ['Formular ausgefüllt', 'Angebot für eine Küchenplanung', 'receipt'],
    ];
    const times = ['jetzt', 'vor 2 Min.', 'vor 9 Min.'];
    const SLOT = 84;
    const make = (row) => {
      const el = d.createElement('div');
      el.className = 'notif';
      el.innerHTML = `<span class="notif__icon"><svg><use href="#i-${row[2]}"/></svg></span><span class="notif__body"><span class="notif__title"></span><span class="notif__text"></span></span><span class="notif__time"></span>`;
      $('.notif__title', el).textContent = row[0];
      $('.notif__text', el).textContent = row[1];
      return el;
    };
    const live = [];
    for (let i = 0; i < 3; i++) {
      const el = make(data[2 - i]);
      notifBox.appendChild(el);
      gsap.set(el, { y: i * SLOT, opacity: 1 - i * 0.22 });
      $('.notif__time', el).textContent = times[i];
      live.push(el);
    }
    let di = 3;
    const step = () => {
      const el = make(data[di % data.length]); di++;
      notifBox.prepend(el);
      $('.notif__time', el).textContent = times[0];
      gsap.fromTo(el, { y: -SLOT * 0.6, opacity: 0, scale: 0.96 }, { y: 0, opacity: 1, scale: 1, duration: 0.8, ease: 'expo.out' });
      live.unshift(el);
      live.forEach((n, i) => {
        if (i === 0) return;
        if (i < 3) { gsap.to(n, { y: i * SLOT, opacity: 1 - i * 0.22, duration: 0.8, ease: 'expo.out' }); $('.notif__time', n).textContent = times[i]; }
        else gsap.to(n, { y: i * SLOT, opacity: 0, duration: 0.5, ease: 'power2.out', onComplete: () => n.remove() });
      });
      if (live.length > 3) live.length = 3;
    };
    const tl = gsap.timeline({ paused: true, repeat: -1 }).add(step).to({}, { duration: 2.4 });
    whenVisible(notifBox, tl);
  }

  // Bewerbungs-Funnel
  const apply = $('.mock-apply');
  if (apply) {
    const qs = $$('.apply__q', apply);
    const prog = $('[data-apply-progress]', apply);
    const picks = $$('[data-pick]', apply);
    const showQ = (i) => () => qs.forEach((q, k) => q.classList.toggle('is-active', k === i));
    const tl = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 0.6 });
    tl.set(qs, { autoAlpha: 0, x: 0, scale: 1 })
      .set(qs[0], { autoAlpha: 1 })
      .add(showQ(0))
      .add(() => picks.forEach((p) => p.classList.remove('is-picked')))
      .set(prog, { scaleX: 0.33 })
      .add(() => picks[0].classList.add('is-picked'), 0.9)
      .fromTo(picks[0], { scale: 0.97 }, { scale: 1, duration: 0.3, ease: 'back.out(3)' }, 0.9)
      .to(qs[0], { x: -24, autoAlpha: 0, duration: 0.4, ease: 'power2.in' }, 1.5)
      .add(showQ(1), 1.9)
      .fromTo(qs[1], { x: 24, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: 0.6, ease: 'expo.out' }, 1.9)
      .to(prog, { scaleX: 0.66, duration: 0.6, ease: 'expo.out' }, 1.9)
      .add(() => picks[1].classList.add('is-picked'), 2.9)
      .fromTo(picks[1], { scale: 0.97 }, { scale: 1, duration: 0.3, ease: 'back.out(3)' }, 2.9)
      .to(qs[1], { x: -24, autoAlpha: 0, duration: 0.4, ease: 'power2.in' }, 3.5)
      .add(showQ(2), 3.9)
      .fromTo(qs[2], { scale: 0.92, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: 0.7, ease: 'back.out(2)' }, 3.9)
      .to(prog, { scaleX: 1, duration: 0.6, ease: 'expo.out' }, 3.9)
      .to({}, { duration: 1.6 });
    whenVisible(apply, tl);
  }

  // Social-Post
  const post = $('.mock-post');
  if (post) {
    const heart = $('[data-heart]', post);
    const cta = $('.post__cta', post);
    const tl = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 1.2 });
    tl.fromTo($('.post__shine', post), { xPercent: -60 }, { xPercent: 60, duration: 1.3, ease: 'power2.inOut' })
      .add(() => heart.classList.add('is-liked'), 1.2)
      .fromTo(heart, { scale: 1 }, { scale: 1.3, duration: 0.18, ease: 'power2.out', yoyo: true, repeat: 1, transformOrigin: '50% 50%' }, 1.2)
      .to(cta, { backgroundColor: '#000', color: '#fff', duration: 0.35, ease: 'power2.out' }, 1.8)
      .to(cta, { backgroundColor: '#f4f4f4', color: '#000', duration: 0.5, ease: 'power2.out' }, 3.2)
      .add(() => heart.classList.remove('is-liked'), 3.6);
    whenVisible(post, tl);
  }

  // Google-Suche: Tippen + Ergebnis
  const search = $('.mock-search');
  if (search) {
    const txt = $('.search__text', search);
    const full = txt.dataset.type;
    const serp = $('[data-serp]', search);
    const state = { n: 0 };
    const tl = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 0.8 });
    tl.set(state, { n: 0 }).set(serp, { y: 14, autoAlpha: 0 })
      .add(() => { txt.textContent = ''; })
      .to(state, { n: full.length, duration: 1.6, ease: 'none', onUpdate: () => { txt.textContent = full.slice(0, Math.round(state.n)); } }, 0.3)
      .to(serp, { y: 0, autoAlpha: 1, duration: 0.7, ease: 'expo.out' }, 2.1)
      .to({}, { duration: 2.4 });
    whenVisible(search, tl);
  }

  // Social-Kacheln
  const social = $('.mock-social');
  if (social) {
    gsap.fromTo($$('.tile', social), { scale: 0.85, autoAlpha: 0 }, {
      scale: 1, autoAlpha: 1, duration: 0.7, ease: 'back.out(1.8)', stagger: 0.08,
      scrollTrigger: { trigger: social, start: 'top 85%', once: true },
    });
  }

  // Browser: Klick auf den Button, Formular füllt sich
  const browser = $('.mock-browser .browser');
  if (browser) {
    const cursor = $('[data-cursor]', browser);
    const btn = $('[data-lp-btn]', browser);
    const form = $('[data-lp-form]', browser);
    const fills = $$('[data-fill]', browser);
    const thanks = $('.lp-form__thanks', browser);
    const submitBtn = $('.lp-form__submit', browser);
    const pos = (el) => {
      if (!el || !el.offsetParent) return { x: browser.offsetWidth * 0.5, y: browser.offsetHeight * 0.6 };
      const b = browser.getBoundingClientRect(), r = el.getBoundingClientRect();
      return { x: r.left - b.left + r.width * 0.55, y: r.top - b.top + r.height * 0.55 };
    };
    const tl = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 0.6 });
    tl.set(cursor, { autoAlpha: 0, left: 0, top: 0, x: () => browser.offsetWidth * 0.2, y: () => browser.offsetHeight * 0.95 })
      .set(fills, { scaleX: 0 }).set(thanks, { autoAlpha: 0 })
      .to(cursor, { autoAlpha: 1, duration: 0.3 })
      .to(cursor, { x: () => pos(btn).x, y: () => pos(btn).y, duration: 0.9, ease: 'power3.inOut' })
      .to(btn, { scale: 0.94, duration: 0.1, yoyo: true, repeat: 1 })
      .to(cursor, { scale: 0.85, duration: 0.1, yoyo: true, repeat: 1 }, '<')
      .to(form, { boxShadow: '0 0 0 3px rgba(0,0,0,0.85)', duration: 0.3, yoyo: true, repeat: 1 })
      .to(fills, { scaleX: 1, duration: 0.5, ease: 'power2.out', stagger: 0.25 }, '-=0.2')
      .to(cursor, { x: () => pos(submitBtn).x, y: () => pos(submitBtn).y, duration: 0.8, ease: 'power3.inOut' }, '-=0.3')
      .to(submitBtn, { scale: 0.94, duration: 0.1, yoyo: true, repeat: 1 })
      .to(thanks, { autoAlpha: 1, duration: 0.4, ease: 'power2.out' })
      .to(cursor, { autoAlpha: 0, duration: 0.3 }, '<')
      .to({}, { duration: 1.6 });
    whenVisible(browser, tl);
  }

  // Report-Balken
  const report = $('.mock-report');
  if (report) {
    const tl = gsap.timeline({ scrollTrigger: { trigger: report, start: 'top 85%', once: true } });
    tl.fromTo($$('.report__chart span', report), { scaleY: 0 }, { scaleY: 1, duration: 1, ease: 'expo.out', stagger: 0.07 })
      .fromTo($('.report__chart .is-hot i', report), { scale: 0.4, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: 0.6, ease: 'back.out(3)' }, 0.8);
  }

  // Karten-Eingang
  gsap.set('.bento .card', { y: 50, autoAlpha: 0 });
  ScrollTrigger.batch('.bento .card', {
    start: 'top 92%', once: true,
    onEnter: (els) => gsap.to(els, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.1 }),
  });

  /* ---------- System-Story ---------- */
  const sysMM = gsap.matchMedia();
  sysMM.add('(min-width: 1101px)', () => {
    const n = sysSteps.length;
    const len = () => '+=' + Math.round(innerHeight * (n - 0.4));
    const st = ScrollTrigger.create({
      trigger: '[data-system]', start: 'top top', end: len,
      pin: true, anticipatePin: 1,
      onUpdate: (self) => setStep(Math.min(n - 1, Math.floor(self.progress * n * 0.999))),
    });
    const tilt = gsap.fromTo('.phone', { rotate: -2, y: 24 }, { rotate: 2, y: -24, ease: 'none', scrollTrigger: { trigger: '[data-system]', start: 'top top', end: len, scrub: true } });
    return () => { st.kill(); if (tilt.scrollTrigger) tilt.scrollTrigger.kill(); };
  });
  sysMM.add('(max-width: 1100px)', () => {
    // Mobil: Schritte als Wischkarten, das Handy zeigt den sichtbaren Schritt
    const list = $('[data-steps]');
    sysSteps.forEach((li) => li.classList.add('is-active'));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting && en.intersectionRatio >= 0.6) {
          setStep(sysSteps.indexOf(en.target));
          sysSteps.forEach((li) => li.classList.add('is-active'));
        }
      });
    }, { root: list, threshold: [0.6] });
    sysSteps.forEach((li) => io.observe(li));
    return () => io.disconnect();
  });
  ScrollTrigger.create({ trigger: '.system', start: 'top 60%', once: true, onEnter: () => playScreen(0) });

  /* ---------- Vergleich ---------- */
  const cmp = { trigger: '.compare__grid', start: 'top 80%', once: true };
  gsap.from('.vs--them li', { autoAlpha: 0, y: 16, stagger: 0.06, duration: 0.7, ease: 'expo.out', scrollTrigger: cmp });
  gsap.from('.vs--us li', { autoAlpha: 0, x: 24, stagger: 0.09, duration: 0.8, ease: 'expo.out', delay: 0.25, scrollTrigger: { ...cmp } });
  gsap.from('.vs--us li svg', { scale: 0.4, stagger: 0.09, duration: 0.6, ease: 'back.out(3)', delay: 0.4, scrollTrigger: { ...cmp } });

  /* ---------- Ablauf-Linie ---------- */
  const tsteps = $$('.tstep');
  gsap.to('[data-timeline-fill]', {
    scaleX: 1, ease: 'none',
    scrollTrigger: {
      trigger: '[data-timeline]', start: 'top 75%', end: 'bottom 55%', scrub: 0.5,
      onUpdate: (self) => tsteps.forEach((t, i) => t.classList.toggle('is-reached', self.progress >= i / (tsteps.length - 1) - 0.01)),
    },
  });
  gsap.from('.tstep', { y: 30, autoAlpha: 0, stagger: 0.1, duration: 0.9, ease: 'expo.out', scrollTrigger: { trigger: '[data-timeline]', start: 'top 85%', once: true } });

  /* ---------- Über uns ---------- */
  gsap.fromTo('.about__visual img', { rotate: -10, scale: 0.9 }, { rotate: 6, scale: 1, ease: 'none', scrollTrigger: { trigger: '.about__card', start: 'top bottom', end: 'bottom top', scrub: true } });
  gsap.from('.facts li', { y: 20, autoAlpha: 0, stagger: 0.08, duration: 0.8, ease: 'expo.out', scrollTrigger: { trigger: '.facts', start: 'top 90%', once: true } });

  /* ---------- FAQ & Kontakt ---------- */
  gsap.from('.qa', { y: 24, autoAlpha: 0, stagger: 0.06, duration: 0.8, ease: 'expo.out', scrollTrigger: { trigger: '[data-faq]', start: 'top 85%', once: true } });
  gsap.from('.funnel', { y: 60, autoAlpha: 0, rotate: 1.5, duration: 1.2, ease: 'expo.out', scrollTrigger: { trigger: '.cta', start: 'top 70%', once: true } });
  gsap.from('.checks li', { x: -16, autoAlpha: 0, stagger: 0.08, duration: 0.7, ease: 'expo.out', scrollTrigger: { trigger: '.checks', start: 'top 90%', once: true } });

  /* ---------- Footer: großes Logo ---------- */
  gsap.fromTo('.footer__giant svg', { yPercent: 45, autoAlpha: 0.2 }, { yPercent: 0, autoAlpha: 1, ease: 'none', scrollTrigger: { trigger: '.footer', start: 'top 85%', end: 'bottom bottom', scrub: true } });

  /* ---------- Feinschliff ---------- */
  window.addEventListener('load', refresh);
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(refresh);
  if (location.hash.length > 1) {
    const t = d.getElementById(location.hash.slice(1));
    if (t) window.addEventListener('load', () => setTimeout(() => scrollToTarget(t), 60));
  }
})();
