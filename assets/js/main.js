{
  const nav = document.querySelector(".nav");
  const onScroll = () => nav.classList.toggle("is-scrolled", window.scrollY > 8);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* Statement in Wörter zerlegen (für den Scroll-Reveal) */
  const statement = document.querySelector(".statement");
  if (statement) {
    const words = statement.textContent.trim().split(/\s+/);
    statement.setAttribute("aria-label", statement.textContent.trim());
    statement.innerHTML = words.map((w) => `<span class="w" aria-hidden="true">${w.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`)}</span>`).join(" ");
  }

  /* Trichter: Punkte erzeugen */
  const SVGNS = "http://www.w3.org/2000/svg";
  const dotLayer = document.getElementById("dots");
  const target = document.getElementById("target");
  const DOTS = window.matchMedia("(max-width: 600px)").matches ? 70 : 110;
  const dots = [];
  for (let i = 0; i < DOTS; i++) {
    const c = document.createElementNS(SVGNS, "circle");
    c.setAttribute("r", "4.5");
    c.setAttribute("cx", "260");
    c.setAttribute("cy", "90");
    dotLayer.appendChild(c);
    dots.push(c);
  }

  // Geometrie des Trichters: oben y=160 (x 30–490), unten y=440 (x 230–290), Hals bis y=520
  const CX = 260;
  const halfWidth = (y) => 230 - 200 * ((y - 160) / 280);
  const rand = (a, b) => a + Math.random() * (b - a);
  const posAt = (u, y) => CX + u * (halfWidth(y) - 10);

  if (typeof gsap === "undefined") {
    // Fallback ohne GSAP: statisches Bild
    dots.forEach((c) => { c.setAttribute("cx", rand(40, 480)); c.setAttribute("cy", rand(30, 140)); });
  } else {
    gsap.registerPlugin(ScrollTrigger);
    const mm = gsap.matchMedia();

    /* ---------- Statisches Bild bei reduzierter Bewegung ---------- */
    mm.add("(prefers-reduced-motion: reduce)", () => {
      dots.forEach((c, i) => {
        const r = i / dots.length;
        let x, y;
        if (r < 0.55) { x = rand(40, 480); y = rand(60, 145); }
        else if (r < 0.85) { y = rand(190, 380); x = posAt(rand(-0.9, 0.9), y); }
        else { y = rand(400, 515); x = posAt(rand(-0.6, 0.6), Math.min(y, 440)); }
        gsap.set(c, { attr: { cx: x, cy: y } });
      });
    });

    /* ---------- Volle Animation ---------- */
    mm.add("(prefers-reduced-motion: no-preference)", () => {
      // 1) Hero-Intro: Zeilen fahren hoch und "atmen" von schmal nach breit
      const intro = gsap.timeline({ defaults: { ease: "expo.out" } });
      intro
        .from(".hero-title .line-in", { yPercent: 110, fontStretch: "62%", duration: 1.3, stagger: 0.12 })
        .from(".hero .reveal", { y: 24, autoAlpha: 0, duration: 1, stagger: 0.1 }, "-=0.8")
        .from(".funnel-shape > *", { scaleY: 0, transformOrigin: "50% 0%", autoAlpha: 0, duration: 1.1, stagger: 0.08 }, 0.3)
        .from(".funnel-labels text", { autoAlpha: 0, x: -10, duration: 0.8, stagger: 0.12 }, 0.7);

      // 2) Trichter-Simulation: viele Kontakte oben, wenige Anfragen unten
      const pulse = () => gsap.fromTo(target, { scale: 1.45 }, { scale: 1, duration: 0.6, ease: "elastic.out(1, 0.45)", overwrite: true });
      const current = new Map(); // Punkt -> laufende Timeline (feste Größe, kein Speicherleck)
      const idle = [];
      let active = true;
      const next = (c) => { if (active) runDot(c, false); else idle.push(c); };
      const runDot = (c, first) => {
        const x0 = rand(40, 480);
        const y0 = rand(30, 140);
        const u = Math.max(-0.95, Math.min(0.95, (x0 - CX) / 230 + rand(-0.15, 0.15)));
        const fate = Math.random(); // < .55 springt früh ab, < .85 springt spät ab, Rest wird Anfrage
        gsap.set(c, { attr: { cx: x0, cy: y0 }, opacity: 0, fill: "#000" });
        const tl = gsap.timeline({ delay: first ? rand(0, 6) : rand(0.2, 2.5), onComplete: () => next(c) });
        current.set(c, tl);
        tl.to(c, { opacity: 1, duration: 0.5 })
          .to(c, { attr: { cx: posAt(u, 170), cy: 170 }, duration: rand(1.2, 2), ease: "sine.inOut" });
        if (fate < 0.55) {
          const y = rand(200, 300);
          tl.to(c, { attr: { cx: posAt(u * 1.05, y), cy: y }, fill: "#b5b5b5", duration: 1.3, ease: "none" })
            .to(c, { opacity: 0, duration: 0.6 }, "-=0.4");
          return;
        }
        tl.to(c, { attr: { cx: posAt(u * 0.9, 300), cy: 300 }, duration: 1.1, ease: "none" });
        if (fate < 0.85) {
          const y = rand(330, 420);
          tl.to(c, { attr: { cx: posAt(u * 0.9, y), cy: y }, fill: "#b5b5b5", duration: 1, ease: "none" })
            .to(c, { opacity: 0, duration: 0.5 }, "-=0.3");
          return;
        }
        tl.to(c, { attr: { cx: posAt(u * 0.6, 440), cy: 440 }, duration: 0.9, ease: "none" })
          .to(c, { attr: { cx: CX + u * 12, cy: 520 }, duration: 0.5, ease: "none" })
          .to(c, { attr: { cx: CX, cy: 592 }, duration: 0.35, ease: "power2.in" })
          .add(pulse)
          .set(c, { opacity: 0 });
      };
      const startFunnel = gsap.delayedCall(0.9, () => dots.forEach((c) => runDot(c, true)));

      // Simulation pausieren, wenn der Hero nicht sichtbar ist (spart Akku)
      const visibility = ScrollTrigger.create({
        trigger: ".funnel",
        start: "top bottom",
        end: "bottom top",
        onToggle: (self) => {
          active = self.isActive;
          if (active) idle.splice(0).forEach((c) => runDot(c, true));
        },
      });

      // 3) Marquee: läuft endlos, reagiert auf Scroll-Tempo und -Richtung
      const track = document.querySelector(".marquee-track");
      const loop = gsap.to(track, { xPercent: -50, duration: 38, ease: "none", repeat: -1 });
      let dir = 1;
      const marqueeST = ScrollTrigger.create({
        start: 0,
        end: "max",
        onUpdate: (self) => {
          if (self.direction !== dir) dir = self.direction;
          const boost = Math.min(6, 1 + Math.abs(self.getVelocity()) / 400);
          gsap.to(loop, { timeScale: dir * boost, duration: 0.2, overwrite: true });
          gsap.to(loop, { timeScale: dir, duration: 1.2, delay: 0.2, ease: "power2.out" });
        },
      });

      return () => { startFunnel.kill(); current.forEach((t) => t.kill()); visibility.kill(); marqueeST.kill(); };
    });

    /* Ablauf: horizontale Strecke auf großen Bildschirmen */
    mm.add("(prefers-reduced-motion: no-preference) and (min-width: 901px)", () => {
      const steps = document.querySelector(".steps");
      const distance = () => Math.max(0, steps.scrollWidth - window.innerWidth);
      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: ".process",
          pin: ".process-pin",
          start: "top top",
          end: () => "+=" + distance(),
          scrub: 0.6,
          invalidateOnRefresh: true,
        },
      });
      tl.to(steps, { x: () => -distance(), ease: "none" }, 0)
        .to(".progress-bar", { scaleX: 1, ease: "none" }, 0);
    });

    mm.add("(prefers-reduced-motion: no-preference)", () => {
      // 5) Statement: Wörter werden beim Lesen schwarz
      gsap.fromTo(".statement .w", { opacity: 0.14 }, {
        opacity: 1, stagger: 0.1, ease: "none",
        scrollTrigger: { trigger: ".statement", start: "top 80%", end: "bottom 45%", scrub: true },
      });

      // 6) Kontakt-Headline: Zeile "atmet" in die Breite
      gsap.from(".contact h2", {
        fontStretch: "70%", letterSpacing: "0em", ease: "none",
        scrollTrigger: { trigger: ".contact", start: "top 90%", end: "top 30%", scrub: true },
      });

      // 7) Wortmarke im Footer zieht sich beim Erreichen des Seitenendes auseinander
      gsap.fromTo(".wordmark", { "--w": 62 }, {
        "--w": 125, ease: "none",
        scrollTrigger: { trigger: ".footer", start: "top bottom", end: "bottom bottom", scrub: true },
      });
    });

    // Positionen neu berechnen, sobald die Schrift geladen ist
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => ScrollTrigger.refresh());
  }
}
