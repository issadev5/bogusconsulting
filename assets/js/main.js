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
  let stackST = null;
  const mcards = $$('.mcard');
  const refresh = () => { if (hasGsap) ScrollTrigger.refresh(); };
  // Auf schmalen Bildschirmen passt nur das Beispiel in das Suchfeld
  const hintPrefix = (el) => (el.clientWidth < 340 ? 'z. B. ' : 'Wonach suchen Sie? z. B. ');

  /* ---------- Anker ---------- */
  // Im Kartenstapel liegen alle Module übereinander: Ziel ist dann die Scrollposition, an der die Karte vorne liegt
  function stackPos(target) {
    const i = mcards.indexOf(target);
    if (!stackST || i < 0) return null;
    return stackST.start + (stackST.end - stackST.start) * (i / (mcards.length - 1));
  }
  function scrollToTarget(target, focus = true) {
    if (!target) return;
    const pos = stackPos(target);
    if (pos !== null) {
      if (smoother) smoother.scrollTo(pos, true);
      else window.scrollTo({ top: pos, behavior: reduce ? 'auto' : 'smooth' });
    } else if (smoother) smoother.scrollTo(target, true, 'top 110px');
    else target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    if (!focus) return;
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

  /* ---------- Modul-Suche im Hero ---------- */
  const finder = $('[data-finder]');
  if (finder) {
    const input = $('input', finder);
    const list = $('.finder__list', finder);
    input.placeholder = `${hintPrefix(input)}Fachkräfte finden`;
    const modules = $$('[data-module]').map((li, i) => {
      const card = li.closest('.mcard');
      li.id = li.id || `modul-item-${i}`;
      return {
        li, card,
        title: $('b', li).textContent,
        text: $('small', li).textContent,
        cat: $('.mcard__tag', card).textContent.replace(/^\d+\s*\/\s*/, ''),
      };
    });
    const norm = (t) => t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ß/g, 'ss');
    const synonyms = { fachkraft: 'recruiting mitarbeiter stelle personal bewerb', mitarbeiter: 'recruiting stelle personal bewerb', personal: 'recruiting stelle bewerb', kunden: 'lead anfrage auftrag google', auftrag: 'lead anfrage kunden', website: 'webseite homepage landingpage', homepage: 'website unternehmenswebsite', werbung: 'kampagne anzeigen ads', instagram: 'social facebook kampagne', facebook: 'social instagram kampagne' };
    let results = [], active = -1;
    function render(q) {
      const nq = norm(q.trim());
      const words = nq.split(/\s+/).filter(Boolean);
      const expanded = words.flatMap((w) => [w, ...Object.entries(synonyms).filter(([k]) => w.startsWith(k.slice(0, Math.max(4, Math.min(w.length, k.length))))).flatMap(([, v]) => v.split(' '))]);
      results = !words.length ? modules : modules.filter((m) => {
        const hay = norm(`${m.title} ${m.text} ${m.cat}`);
        return expanded.some((w) => w.length > 2 && hay.includes(w));
      });
      active = -1;
      list.innerHTML = '';
      if (!results.length) {
        const li = d.createElement('li');
        li.className = 'finder__empty';
        li.textContent = 'Kein passendes Modul gefunden. Fragen Sie uns einfach im Erstgespräch.';
        list.appendChild(li);
      }
      results.forEach((m, i) => {
        const li = d.createElement('li');
        li.id = `finder-opt-${i}`;
        li.setAttribute('role', 'option');
        li.setAttribute('aria-selected', 'false');
        li.innerHTML = '<span></span><small></small>';
        li.firstChild.textContent = m.title;
        li.lastChild.textContent = m.cat;
        li.addEventListener('mousedown', (e) => { e.preventDefault(); choose(i); });
        list.appendChild(li);
      });
      open(true);
    }
    function open(state) {
      list.hidden = !state;
      input.setAttribute('aria-expanded', String(state));
      if (!state) input.removeAttribute('aria-activedescendant');
    }
    function highlight(i) {
      const opts = $$('[role="option"]', list);
      if (!opts.length) return;
      active = (i + opts.length) % opts.length;
      opts.forEach((o, k) => o.setAttribute('aria-selected', String(k === active)));
      input.setAttribute('aria-activedescendant', opts[active].id);
      opts[active].scrollIntoView({ block: 'nearest' });
    }
    function choose(i) {
      const m = results[i];
      if (!m) return;
      input.value = m.title;
      open(false);
      $$('[data-module]').forEach((li) => li.classList.remove('is-found'));
      m.li.classList.add('is-found');
      scrollToTarget(m.card, false);
      if (anim) gsap.fromTo(m.li, { scale: 0.97 }, { scale: 1, duration: 0.6, ease: 'elastic.out(1, 0.5)', delay: 0.9 });
      setTimeout(() => m.li.classList.remove('is-found'), 4000);
    }
    input.addEventListener('input', () => render(input.value));
    input.addEventListener('focus', () => render(input.value));
    input.addEventListener('blur', () => setTimeout(() => open(false), 120));
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { e.preventDefault(); if (list.hidden) render(input.value); highlight(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); highlight(active - 1); }
      else if (e.key === 'Enter') { e.preventDefault(); choose(active >= 0 ? active : 0); }
      else if (e.key === 'Escape') { open(false); }
    });
  }

  /* ---------- Phasen ---------- */
  const phases = $$('.phase');
  let phaseIdx = 0, phaseTimer = null, phaseHover = false, phasesVisible = false;
  function setPhase(i) {
    phaseIdx = i;
    phases.forEach((p, k) => p.classList.toggle('is-active', k === i));
  }
  phases.forEach((p, i) => {
    p.addEventListener('mouseenter', () => { phaseHover = true; setPhase(i); });
    p.addEventListener('mouseleave', () => { phaseHover = false; });
    p.addEventListener('focus', () => setPhase(i));
    p.addEventListener('click', () => setPhase(i));
  });
  function phaseLoop() {
    clearTimeout(phaseTimer);
    phaseTimer = setTimeout(() => {
      if (phasesVisible && !phaseHover && !d.hidden) setPhase((phaseIdx + 1) % phases.length);
      phaseLoop();
    }, 3600);
  }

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
    const EMAIL = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[a-z]{2,}$/i;
    const isContact = (v) => EMAIL.test(v) || (/^[+0-9 ()/.-]+$/.test(v) && v.replace(/\D/g, '').length >= 6);
    let step = 0;
    let sending = false;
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
      if (step === 0 && !$('input[name="anliegen"]:checked', pane)) { err.textContent = 'Bitte wählen Sie eine Option aus.'; return false; }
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
        const kontakt = $('input[name="kontakt"]', pane);
        if (!isContact(kontakt.value.trim())) {
          kontakt.setAttribute('aria-invalid', 'true');
          err.textContent = 'Bitte geben Sie eine gültige Telefonnummer oder E-Mail-Adresse an.';
          kontakt.focus();
          return false;
        }
      }
      return true;
    }
    function fields() {
      const f = new FormData(funnel);
      const v = (k) => (f.get(k) || '').toString().trim();
      return { anliegen: v('anliegen'), details: v('details'), ort: v('ort'), name: v('name'), kontakt: v('kontakt'), website: v('website'), datenschutz: f.get('datenschutz') !== null };
    }
    // Ausweichweg, falls der Versand scheitert: vorbereitete E-Mail
    function mailtoHref(data) {
      const body = [
        'Hallo,', '', 'ich interessiere mich für ein kostenloses Erstgespräch.', '',
        `Anliegen: ${data.anliegen || '–'}`, `Details: ${data.details || '–'}`, `Ort des Betriebs: ${data.ort || '–'}`,
        `Name: ${data.name || '–'}`, `Kontakt: ${data.kontakt || '–'}`, '', 'Viele Grüße', data.name,
      ].join('\n');
      return `mailto:issabogus5@gmail.com?subject=${encodeURIComponent(`Anfrage Erstgespräch – ${data.name}`)}&body=${encodeURIComponent(body)}`;
    }
    function setBusy(on) {
      sending = on;
      funnel.setAttribute('aria-busy', String(on));
      next.disabled = on;
      back.disabled = on;
      next.textContent = on ? 'Wird gesendet …' : 'Anfrage senden';
    }
    function sendFailed(data) {
      const mail = d.createElement('a');
      mail.href = mailtoHref(data);
      mail.textContent = 'per E-Mail';
      const tel = d.createElement('a');
      tel.href = 'tel:+4915170651866';
      tel.textContent = '+49 1517 0651866';
      err.replaceChildren('Das Senden hat leider nicht geklappt. Bitte versuchen Sie es noch einmal, schicken Sie uns Ihre Anfrage ', mail, ' oder rufen Sie an: ', tel, '.');
    }
    async function submit() {
      if (sending) return;
      const data = fields();
      err.textContent = '';
      setBusy(true);
      try {
        const res = await fetch('/api/contact', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data),
          signal: 'timeout' in AbortSignal ? AbortSignal.timeout(20000) : undefined,
        });
        const out = await res.json().catch(() => ({}));
        if (!res.ok || !out.ok) throw new Error(out.error || `HTTP ${res.status}`);
      } catch {
        setBusy(false);
        sendFailed(data);
        return;
      }
      setBusy(false);
      panes[step].hidden = true;
      done.hidden = false;
      $('.funnel__nav', funnel).hidden = true;
      count.textContent = 'Fertig';
      bar.style.transform = 'scaleX(1)';
      if (anim) gsap.fromTo(done, { y: 16, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.6, ease: 'expo.out' });
      done.focus();
      refresh();
    }
    next.addEventListener('click', () => { if (sending || !validate()) return; if (step < panes.length - 1) show(step + 1, 1); else submit(); });
    back.addEventListener('click', () => { if (step > 0) show(step - 1, -1); });
    funnel.addEventListener('submit', (e) => { e.preventDefault(); next.click(); });
    $$('input[name="anliegen"]', funnel).forEach((r) => r.addEventListener('change', () => { setTimeout(() => { if (step === 0) next.click(); }, 260); }));
    $$('input', funnel).forEach((el) => el.addEventListener('input', () => el.removeAttribute('aria-invalid')));
    show(0);
  }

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
  SplitText.create(title, {
    type: 'lines', mask: 'lines', autoSplit: true,
    onSplit: (self) => {
      gsap.set(title, { visibility: 'visible' });
      return gsap.from(self.lines, { yPercent: 105, duration: 1.1, ease: 'expo.out', stagger: 0.1, delay: 0.15 });
    },
  });
  gsap.timeline({ delay: 0.15 })
    .fromTo('[data-hero-in]', { y: 22, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.08 }, 0.1)
    .fromTo(map, { autoAlpha: 0, clipPath: 'circle(0% at 45% 50%)' }, { autoAlpha: 1, clipPath: 'circle(80% at 45% 50%)', duration: 1.6, ease: 'expo.inOut' }, 0.2)
    .fromTo(pins, { scale: 0.4, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: 0.6, ease: 'back.out(3)', stagger: 0.08 }, 1.1)
    .add(() => showChip(), 1.5);

  // Benachrichtigungen erscheinen nacheinander auf der Karte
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
    if (visible.length > 2) gsap.to(visible.shift(), { autoAlpha: 0, y: -8, scale: 0.97, duration: 0.35, ease: 'power2.in' });
    gsap.delayedCall(1.9, showChip);
  }
  ScrollTrigger.create({ trigger: '.hero', start: 'top bottom', end: 'bottom top', onToggle: (s) => { heroVisible = s.isActive; } });
  gsap.to(map, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

  // Platzhalter der Suche tippt Beispiele
  const finderInput = $('#finder-input');
  if (finderInput) {
    const examples = ['Fachkräfte finden', 'Neue Kunden gewinnen', 'Website erstellen', 'Bewerbungen bekommen', 'Google-Anzeigen schalten'];
    const state = { n: 0 };
    let ei = 0;
    const typeNext = () => {
      if (d.activeElement === finderInput || finderInput.value) { gsap.delayedCall(2, typeNext); return; }
      const word = examples[ei++ % examples.length];
      const prefix = hintPrefix(finderInput);
      gsap.timeline({ onComplete: () => gsap.delayedCall(1.6, typeNext) })
        .fromTo(state, { n: 0 }, { n: word.length, duration: word.length * 0.055, ease: 'none', onUpdate: () => { finderInput.placeholder = `${prefix}${word.slice(0, Math.round(state.n))}`; } });
    };
    gsap.delayedCall(2.4, typeNext);
  }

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

  /* ---------- Probleme ---------- */
  gsap.set('.problem', { y: 40, autoAlpha: 0 });
  ScrollTrigger.batch('.problem', { start: 'top 88%', once: true, onEnter: (els) => gsap.to(els, { y: 0, autoAlpha: 1, duration: 1, ease: 'expo.out', stagger: 0.12 }) });
  gsap.timeline({ scrollTrigger: { trigger: '.art-inbox', start: 'top 80%', once: true } })
    .fromTo('.art-inbox__card', { y: 24, autoAlpha: 0, scale: 0.96 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.9, ease: 'expo.out' }, 0.3)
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
  gsap.timeline({ scrollTrigger: { trigger: '.art-talk', start: 'top 80%', once: true } })
    .fromTo('.art-talk__bubble--a', { y: 14, autoAlpha: 0, scale: 0.95 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.6, ease: 'back.out(2)' }, 0.3)
    .fromTo('.art-talk__bubble--b', { y: 14, autoAlpha: 0, scale: 0.95 }, { y: 0, autoAlpha: 1, scale: 1, duration: 0.6, ease: 'back.out(2)' }, 1.1)
    .fromTo('.art-talk__meta', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.5 }, 1.8);

  /* ---------- Module: Karten legen sich beim Scrollen übereinander ---------- */
  const stack = $('[data-stack]');
  gsap.matchMedia().add('(min-width: 1081px) and (min-height: 700px)', () => {
    stack.classList.add('is-stacked');
    const tl = gsap.timeline({ defaults: { ease: 'none', duration: 1 } });
    mcards.forEach((card, i) => {
      if (!i) return;
      tl.fromTo(card, { y: () => window.innerHeight * 0.95 }, { y: 0, ease: 'power2.out' }, i - 1);
      mcards.slice(0, i).forEach((prev, k) => {
        const depth = i - k;
        tl.to(prev, { y: -16 * depth, scale: 1 - 0.04 * depth, '--dim': Math.min(0.03 * depth, 0.09) }, i - 1);
      });
    });
    stackST = ScrollTrigger.create({
      trigger: stack, start: 'top 150px', end: () => `+=${(mcards.length - 1) * window.innerHeight * 0.75}`,
      pin: true, scrub: true, animation: tl, invalidateOnRefresh: true,
    });
    return () => { stackST = null; stack.classList.remove('is-stacked'); };
  });
  gsap.from('.mcard__list li', { y: 18, autoAlpha: 0, duration: 0.7, ease: 'expo.out', stagger: 0.04, scrollTrigger: { trigger: '.stack', start: 'top 80%', once: true } });

  /* ---------- Phasen: wechseln automatisch, solange sichtbar ---------- */
  ScrollTrigger.create({ trigger: '[data-phases]', start: 'top 80%', end: 'bottom 20%', onToggle: (s) => { phasesVisible = s.isActive; } });
  phaseLoop();
  gsap.from('.phase', { y: 50, autoAlpha: 0, duration: 1, ease: 'expo.out', stagger: 0.1, scrollTrigger: { trigger: '[data-phases]', start: 'top 85%', once: true } });

  /* ---------- Vergleich ---------- */
  gsap.from('.ctable tbody tr', { autoAlpha: 0, y: 14, stagger: 0.07, duration: 0.7, ease: 'expo.out', scrollTrigger: { trigger: '.ctable', start: 'top 80%', once: true } });
  gsap.from('.ctable .ctable__us .yes', { scale: 0.3, stagger: 0.08, duration: 0.6, ease: 'back.out(3)', delay: 0.3, scrollTrigger: { trigger: '.ctable', start: 'top 80%', once: true } });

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
  gsap.from('.faq__card', { y: 30, autoAlpha: 0, duration: 1, ease: 'expo.out', scrollTrigger: { trigger: '.faq__grid', start: 'top 85%', once: true } });
  gsap.from('.qa', { y: 16, autoAlpha: 0, stagger: 0.05, duration: 0.7, ease: 'expo.out', scrollTrigger: { trigger: '[data-faq]', start: 'top 88%', once: true } });

  /* ---------- Feinschliff ---------- */
  window.addEventListener('load', refresh);
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(refresh);
  if (location.hash.length > 1) {
    const t = d.getElementById(location.hash.slice(1));
    if (t) window.addEventListener('load', () => setTimeout(() => scrollToTarget(t), 60));
  }
})();
