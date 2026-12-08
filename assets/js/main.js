/* BogusConsulting – Interaktionen & GSAP-Animationen */
(() => {
  const d = document;
  const html = d.documentElement;
  const $ = (s, c = d) => c.querySelector(s);
  const $$ = (s, c = d) => [...c.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const hasGsap = typeof window.gsap !== 'undefined' && typeof window.ScrollTrigger !== 'undefined';
  const anim = hasGsap && !reduce;
  if (!anim) html.classList.add('no-anim');

  let smoother = null;
  const refresh = () => { if (hasGsap) ScrollTrigger.refresh(); };

  /* ---------- Anker ---------- */
  function scrollToTarget(target) {
    if (!target) return;
    if (smoother) smoother.scrollTo(target, true, 'top 110px');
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
    if (open) {
      menu.hidden = false;
      html.style.overflow = 'hidden';
      if (anim) {
        gsap.fromTo(menu, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, ease: 'power2.out' });
        gsap.fromTo('.menu__links a, .menu__foot > *', { y: 24, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: 'expo.out', stagger: 0.05, delay: 0.1 });
      }
      $('.menu__links a').focus({ preventScroll: true });
    } else {
      html.style.overflow = '';
      const done = () => { menu.hidden = true; };
      if (anim && !instant) gsap.to(menu, { autoAlpha: 0, duration: 0.25, ease: 'power2.in', onComplete: done });
      else done();
      if (!instant) toggle.focus({ preventScroll: true });
    }
  }
  toggle.addEventListener('click', () => setMenu(!menuOpen));
  d.addEventListener('keydown', (e) => { if (e.key === 'Escape' && menuOpen) setMenu(false); });

  /* ---------- FAQ ---------- */
  $$('.qa button').forEach((btn) => {
    btn.addEventListener('click', () => {
      const panel = d.getElementById(btn.getAttribute('aria-controls'));
      const open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      if (!open) {
        panel.hidden = false;
        if (anim) gsap.fromTo(panel, { height: 0, opacity: 0 }, { height: 'auto', opacity: 1, duration: 0.45, ease: 'expo.out', onComplete: refresh });
        else refresh();
      } else if (anim) {
        gsap.to(panel, { height: 0, opacity: 0, duration: 0.28, ease: 'power2.inOut', onComplete: () => { panel.hidden = true; gsap.set(panel, { clearProps: 'height,opacity' }); refresh(); } });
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
      next.textContent = i === panes.length - 1 ? 'Anfrage senden' : 'Weiter';
      err.textContent = '';
      refresh();
    }
    function validate() {
      const pane = panes[step];
      $$('[aria-invalid]', pane).forEach((el) => el.removeAttribute('aria-invalid'));
      if (step === 0 && !$('input[name="stellen"]:checked', pane)) { err.textContent = 'Bitte wählen Sie eine Option aus.'; return false; }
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
        'Hallo,', '', 'ich interessiere mich für ein kostenloses Erstgespräch zum Thema Social Recruiting.', '',
        `Offene Stellen: ${v('stellen')}`, `Position: ${v('position')}`, `Ort des Betriebs: ${v('ort')}`,
        `Name: ${v('name')}`, `Kontakt: ${v('kontakt')}`, '', 'Viele Grüße', v('name'),
      ].join('\n');
      location.href = `mailto:issabogus5@gmail.com?subject=${encodeURIComponent(`Anfrage Erstgespräch – ${v('name')}`)}&body=${encodeURIComponent(body)}`;
      panes[step].hidden = true;
      done.hidden = false;
      $('.funnel__nav', funnel).hidden = true;
      count.textContent = 'Fertig';
      bar.style.transform = 'scaleX(1)';
      if (anim) gsap.fromTo(done, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: 'expo.out' });
      done.focus();
      refresh();
    }
    next.addEventListener('click', () => { if (!validate()) return; if (step < panes.length - 1) show(step + 1, 1); else submit(); });
    back.addEventListener('click', () => { if (step > 0) show(step - 1, -1); });
    funnel.addEventListener('submit', (e) => { e.preventDefault(); next.click(); });
    $$('input[name="stellen"]', funnel).forEach((r) => r.addEventListener('change', () => { setTimeout(() => { if (step === 0) next.click(); }, 260); }));
    $$('input', funnel).forEach((el) => el.addEventListener('input', () => el.removeAttribute('aria-invalid')));
    show(0);
  }

  /* ---------- Leistungs-Tabs (funktionieren auch ohne Animation) ---------- */
  const tabsRoot = $('[data-tabs]');
  const tabs = $$('[role="tab"]', tabsRoot);
  const screens = tabs.map((t) => d.getElementById(t.getAttribute('aria-controls')));
  const pauseBtn = $('[data-tabs-pause]', tabsRoot);
  let tabIndex = 0, autoplay = anim, tabTween = null, tabsVisible = false;
  function playScreen(i) {
    if (!anim) return;
    const s = screens[i];
    gsap.fromTo(s.children, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: 'expo.out', stagger: 0.06 });
  }
  function selectTab(i, focus) {
    const prev = tabIndex;
    tabIndex = i;
    tabs.forEach((t, k) => {
      const on = k === i;
      t.classList.toggle('is-active', on);
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      screens[k].hidden = !on;
      if (hasGsap) gsap.set($('.tab__bar i', t), { scaleY: 0 });
    });
    if (focus) tabs[i].focus();
    if (prev !== i || !focus) playScreen(i);
    runBar();
    refresh();
  }
  function runBar() {
    if (tabTween) tabTween.kill();
    const bar = $('.tab__bar i', tabs[tabIndex]);
    if (!hasGsap) return;
    if (!autoplay) { gsap.set(bar, { scaleY: 1 }); return; }
    tabTween = gsap.fromTo(bar, { scaleY: 0 }, { scaleY: 1, duration: 6, ease: 'none', paused: !tabsVisible, onComplete: () => selectTab((tabIndex + 1) % tabs.length) });
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => selectTab(i));
    t.addEventListener('keydown', (e) => {
      const keys = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 };
      if (e.key in keys) { e.preventDefault(); selectTab((i + keys[e.key] + tabs.length) % tabs.length, true); }
      if (e.key === 'Home') { e.preventDefault(); selectTab(0, true); }
      if (e.key === 'End') { e.preventDefault(); selectTab(tabs.length - 1, true); }
    });
  });
  if (!anim) pauseBtn.hidden = true;
  pauseBtn.addEventListener('click', () => {
    autoplay = !autoplay;
    pauseBtn.setAttribute('aria-pressed', String(!autoplay));
    $('span', pauseBtn).textContent = autoplay ? 'Automatisch wechseln anhalten' : 'Automatisch wechseln fortsetzen';
    $('use', pauseBtn).setAttribute('href', autoplay ? '#i-pause' : '#i-play');
    runBar();
  });

  /* ---------- Ohne Animation endet das Skript hier ---------- */
  if (!anim) return;

  /* ======================================================================
     GSAP
     ====================================================================== */
  gsap.registerPlugin(ScrollTrigger, SplitText);
  if (window.ScrollSmoother) gsap.registerPlugin(ScrollSmoother);
  gsap.config({ nullTargetWarn: false });
  if (fine && window.ScrollSmoother && innerWidth > 1080) {
    smoother = ScrollSmoother.create({ wrapper: '#smooth-wrapper', content: '#smooth-content', smooth: 1, effects: true });
  }

  /* ---------- Hero ---------- */
  const title = $('[data-hero-title]');
  const map = $('[data-map]');
  const pins = $$('.map__pin', map);
  const chips = $$('.chip__in', map);
  const intro = gsap.timeline({ delay: 0.15 });
  SplitText.create(title, {
    type: 'lines', mask: 'lines', autoSplit: true,
    onSplit: (self) => {
      gsap.set(title, { visibility: 'visible' });
      return gsap.from(self.lines, { yPercent: 105, duration: 1.1, ease: 'expo.out', stagger: 0.1, delay: 0.15 });
    },
  });
  intro
    .fromTo('[data-hero-in]', { y: 22, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.08 }, 0.1)
    .fromTo(map, { autoAlpha: 0, clipPath: 'circle(0% at 45% 50%)' }, { autoAlpha: 1, clipPath: 'circle(80% at 45% 50%)', duration: 1.6, ease: 'expo.inOut' }, 0.2)
    .fromTo(pins, { scale: 0.4, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: 0.6, ease: 'back.out(3)', stagger: 0.08 }, 1.1)
    .add(() => startChips(), 1.5);

  // Bewerbungs-Benachrichtigungen erscheinen nacheinander auf der Karte
  let chipIndex = 0, heroVisible = true;
  const visible = [];
  function showChip() {
    if (!heroVisible || d.hidden) { gsap.delayedCall(1, showChip); return; }
    const chip = chips[chipIndex % chips.length];
    const pin = pins[chipIndex % pins.length];
    chipIndex++;
    gsap.fromTo(chip, { autoAlpha: 0, y: 10, scale: 0.94 }, { autoAlpha: 1, y: 0, scale: 1, duration: 0.6, ease: 'expo.out' });
    gsap.fromTo(pin, { scale: 1.8 }, { scale: 1, duration: 0.8, ease: 'elastic.out(1, 0.4)' });
    visible.push(chip);
    if (visible.length > 2) {
      const old = visible.shift();
      gsap.to(old, { autoAlpha: 0, y: -8, scale: 0.97, duration: 0.35, ease: 'power2.in' });
    }
    gsap.delayedCall(1.9, showChip);
  }
  function startChips() { showChip(); }
  ScrollTrigger.create({ trigger: '.hero', start: 'top bottom', end: 'bottom top', onToggle: (s) => { heroVisible = s.isActive; } });
  gsap.to(map, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

  /* ---------- Navigation beim Runterscrollen ausblenden ---------- */
  const nav = $('[data-nav]');
  ScrollTrigger.create({ start: 0, end: 'max', onUpdate: (self) => nav.classList.toggle('is-hidden', self.direction === 1 && self.scroll() > 260 && !menuOpen) });

  /* ---------- Branchen-Laufband ---------- */
  const marquee = gsap.to('.branches__track', { xPercent: -100, duration: 40, ease: 'none', repeat: -1 });
  ScrollTrigger.create({
    trigger: '.branches', start: 'top bottom', end: 'bottom top',
    onToggle: (s) => (s.isActive ? marquee.play() : marquee.pause()),
    onUpdate: (s) => {
      const v = Math.min(5, 1 + Math.abs(s.getVelocity()) / 500);
      gsap.to(marquee, { timeScale: v, duration: 0.2, overwrite: true, onComplete: () => gsap.to(marquee, { timeScale: 1, duration: 1.2, ease: 'power2.out' }) });
    },
  });

  /* ---------- Überschriften ---------- */
  $$('[data-split]').forEach((el) => {
    SplitText.create(el, {
      type: 'lines', mask: 'lines', autoSplit: true,
      onSplit: (self) => gsap.from(self.lines, { yPercent: 105, duration: 1.05, ease: 'expo.out', stagger: 0.08, scrollTrigger: { trigger: el, start: 'top 88%', once: true } }),
    });
  });
  $$('.head .pill, .head .lead').forEach((el) => gsap.from(el, { y: 16, autoAlpha: 0, duration: 0.9, ease: 'expo.out', scrollTrigger: { trigger: el, start: 'top 90%', once: true } }));

  /* ---------- Probleme: kleine Szenen ---------- */
  gsap.set('.problem', { y: 40, autoAlpha: 0 });
  ScrollTrigger.batch('.problem', { start: 'top 88%', once: true, onEnter: (els) => gsap.to(els, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.12 }) });
  const inboxCard = $('.art-inbox__card');
  gsap.timeline({ scrollTrigger: { trigger: '.art-inbox', start: 'top 80%', once: true } })
    .fromTo(inboxCard, { y: 24, autoAlpha: 0, scale: 0.96 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.9, ease: 'expo.out' }, 0.3)
    .fromTo('.art-inbox__icon', { rotate: -8 }, { rotate: 0, duration: 0.8, ease: 'elastic.out(1, 0.35)' }, 0.6);
  const demand = $('.art-chart__demand'), team = $('.art-chart__team');
  if (demand && demand.getTotalLength) {
    const L = demand.getTotalLength();
    gsap.set(demand, { strokeDasharray: L, strokeDashoffset: L });
    gsap.timeline({ scrollTrigger: { trigger: '.art-chart', start: 'top 80%', once: true } })
      .fromTo(team, { opacity: 0 }, { opacity: 1, duration: 0.6 }, 0.2)
      .to(demand, { strokeDashoffset: 0, duration: 1.6, ease: 'power2.inOut' }, 0.3)
      .fromTo('.art-chart__label', { autoAlpha: 0, y: 6 }, { autoAlpha: 1, y: 0, stagger: 0.15, duration: 0.5, ease: 'expo.out' }, 1.4);
  }
  const todos = $$('.art-todo li');
  gsap.timeline({ scrollTrigger: { trigger: '.art-todo', start: 'top 80%', once: true } })
    .fromTo(todos, { x: -12, autoAlpha: 0 }, { x: 0, autoAlpha: 1, stagger: 0.12, duration: 0.6, ease: 'expo.out' }, 0.2)
    .fromTo(todos[todos.length - 1], { scale: 1 }, { scale: 1.04, duration: 0.25, yoyo: true, repeat: 3, ease: 'power1.inOut' }, 1.2);

  /* ---------- Leistungen: Autoplay nur, wenn sichtbar ---------- */
  ScrollTrigger.create({
    trigger: tabsRoot, start: 'top 75%', end: 'bottom 20%',
    onToggle: (s) => { tabsVisible = s.isActive; if (tabTween) (s.isActive ? tabTween.play() : tabTween.pause()); },
  });
  selectTab(0);
  gsap.from('.tabs__stage', { y: 50, autoAlpha: 0, duration: 1.1, ease: 'expo.out', scrollTrigger: { trigger: tabsRoot, start: 'top 80%', once: true } });
  gsap.from('.device', { rotate: -4, y: 30, duration: 1.4, ease: 'expo.out', scrollTrigger: { trigger: tabsRoot, start: 'top 80%', once: true } });

  /* ---------- Kreislauf ---------- */
  gsap.fromTo('[data-ring]', { rotate: -30, transformOrigin: '300px 300px' }, { rotate: 60, ease: 'none', scrollTrigger: { trigger: '[data-cycle]', start: 'top bottom', end: 'bottom top', scrub: true } });
  gsap.from('.cycle__center', { scale: 0.6, autoAlpha: 0, duration: 1, ease: 'back.out(2)', scrollTrigger: { trigger: '[data-cycle]', start: 'top 70%', once: true } });
  gsap.set('.ccard', { y: 40, autoAlpha: 0 });
  ScrollTrigger.batch('.ccard', { start: 'top 88%', once: true, onEnter: (els) => gsap.to(els, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.12 }) });

  /* ---------- Vergleich ---------- */
  const cmp = { trigger: '.compare__grid', start: 'top 80%', once: true };
  gsap.from('.vs--them li', { autoAlpha: 0, y: 14, stagger: 0.07, duration: 0.7, ease: 'expo.out', scrollTrigger: cmp });
  gsap.from('.vs--us li', { autoAlpha: 0, x: 20, stagger: 0.09, duration: 0.8, ease: 'expo.out', delay: 0.2, scrollTrigger: { ...cmp } });
  gsap.from('.vs--us li svg', { scale: 0.4, stagger: 0.09, duration: 0.6, ease: 'back.out(3)', delay: 0.35, scrollTrigger: { ...cmp } });

  /* ---------- Ablauf ---------- */
  const tls = $$('.tl');
  gsap.to('[data-timeline-fill]', {
    scaleY: 1, ease: 'none',
    scrollTrigger: {
      trigger: '[data-timeline]', start: 'top 70%', end: 'bottom 60%', scrub: 0.5,
      onUpdate: (self) => tls.forEach((t, i) => t.classList.toggle('is-reached', self.progress >= (i + 0.15) / tls.length)),
    },
  });
  tls.forEach((t) => {
    gsap.from($('.tl__body', t), { y: 30, autoAlpha: 0, duration: 1, ease: 'expo.out', scrollTrigger: { trigger: t, start: 'top 82%', once: true } });
    gsap.fromTo($('.tl__no', t), { yPercent: 30 }, { yPercent: -30, ease: 'none', scrollTrigger: { trigger: t, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  /* ---------- Kontakt & FAQ ---------- */
  gsap.from('.contact__box', { y: 60, autoAlpha: 0, duration: 1.2, ease: 'expo.out', scrollTrigger: { trigger: '.contact', start: 'top 80%', once: true } });
  gsap.from('.funnel', { y: 30, rotate: 1, autoAlpha: 0, duration: 1.1, ease: 'expo.out', delay: 0.2, scrollTrigger: { trigger: '.contact', start: 'top 70%', once: true } });
  gsap.from('.qa', { y: 20, autoAlpha: 0, stagger: 0.05, duration: 0.8, ease: 'expo.out', scrollTrigger: { trigger: '[data-faq]', start: 'top 85%', once: true } });

  /* ---------- Feinschliff ---------- */
  window.addEventListener('load', refresh);
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(refresh);
  if (location.hash.length > 1) {
    const t = d.getElementById(location.hash.slice(1));
    if (t) window.addEventListener('load', () => setTimeout(() => scrollToTarget(t), 60));
  }
})();
