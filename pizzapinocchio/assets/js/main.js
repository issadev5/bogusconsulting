/* Pizzeria Pinocchio II – Interaktion & Bewegung
   - Live-Status der Lieferzeiten (Zeitzone Europe/Berlin)
   - Donnerstag = "Dönnerstag" wird automatisch hervorgehoben
   - Suche + Kategorie-Leiste in der Speisekarte
   - Bestellzettel (lokal gespeichert) zum Vorlesen beim Anruf
   - GSAP: Pizza-Aufbau im Hero, Drehung beim Scrollen, Stempel, "+1"-Flug
*/
(function () {
  "use strict";

  var doc = document.documentElement;
  var hasGsap = typeof window.gsap !== "undefined";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  if (window.__animFallback) clearTimeout(window.__animFallback);
  if (!hasGsap) doc.classList.remove("anim");

  if (hasGsap) {
    gsap.registerPlugin(ScrollTrigger, ScrollToPlugin, SplitText, DrawSVGPlugin);
  }

  function euro(v) {
    return v.toFixed(2).replace(".", ",") + " €";
  }

  /* ------------------------------------------------ Zeit & Status */
  var HOURS = { 0: [900, 1320], 1: [1020, 1320], 2: [1020, 1320], 3: [1020, 1320], 4: [1020, 1320], 5: [1020, 1380], 6: [1020, 1380] };

  function berlinNow() {
    var params = new URLSearchParams(location.search);
    var f = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Berlin", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
    var p = {};
    f.formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
    var days = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
    var now = { day: days[p.weekday], min: parseInt(p.hour, 10) * 60 + parseInt(p.minute, 10) };
    // Vorschau für Präsentationen: ?tag=do oder ?tag=4, ?zeit=18:30
    var tag = params.get("tag");
    if (tag) {
      var map = { so: 0, mo: 1, di: 2, mi: 3, do: 4, fr: 5, sa: 6 };
      now.day = tag in map ? map[tag] : (parseInt(tag, 10) % 7);
    }
    var zeit = params.get("zeit");
    if (zeit && /^\d{1,2}:\d{2}$/.test(zeit)) {
      var z = zeit.split(":");
      now.min = parseInt(z[0], 10) * 60 + parseInt(z[1], 10);
    }
    return now;
  }

  function fmtTime(m) {
    var h = Math.floor(m / 60), mm = m % 60;
    return mm ? h + ":" + String(mm).padStart(2, "0") : String(h);
  }

  function updateStatus() {
    var now = berlinNow();
    var el = $("[data-status]");
    var txt = $("[data-status-text]");
    var today = HOURS[now.day];
    el.classList.remove("is-open", "is-closed");
    if (now.min >= today[0] && now.min < today[1]) {
      txt.textContent = "Jetzt geöffnet, Lieferung bis " + fmtTime(today[1]) + " Uhr";
      el.classList.add("is-open");
    } else if (now.min < today[0]) {
      txt.textContent = "Heute ab " + fmtTime(today[0]) + " Uhr geöffnet";
    } else {
      var next = (now.day + 1) % 7;
      txt.textContent = "Geschlossen, morgen ab " + fmtTime(HOURS[next][0]) + " Uhr wieder da";
      el.classList.add("is-closed");
    }
    doc.classList.toggle("is-thu", now.day === 4);
    $$(".hours tr").forEach(function (tr) {
      var days = tr.getAttribute("data-days").split(",").map(Number);
      tr.classList.toggle("is-today", days.indexOf(now.day) !== -1);
    });
  }
  updateStatus();
  setInterval(updateStatus, 60 * 1000);

  /* ------------------------------------------------ Header-Linie */
  var top = $("[data-top]");
  var ticking = false;
  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      top.classList.toggle("is-scrolled", window.scrollY > 8);
      ticking = false;
    });
  }, { passive: true });

  /* ------------------------------------------------ Kategorie-Leiste */
  var cats = $$(".cat");
  var chips = $$("[data-chip]");
  var track = $(".cats__track");

  function stickyOffset() {
    return $("[data-top]").offsetHeight + $("[data-cats]").offsetHeight + 12;
  }

  function setActive(id) {
    chips.forEach(function (c) {
      var on = c.getAttribute("data-chip") === id;
      c.classList.toggle("is-active", on);
      if (on) {
        c.setAttribute("aria-current", "true");
        var l = c.offsetLeft, r = l + c.offsetWidth;
        if (l < track.scrollLeft || r > track.scrollLeft + track.clientWidth) {
          track.scrollTo({ left: l - 12, behavior: reduceMotion ? "auto" : "smooth" });
        }
      } else {
        c.removeAttribute("aria-current");
      }
    });
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function (e) {
      var id = chip.getAttribute("data-chip");
      var target = document.getElementById("cat-" + id);
      if (!target || target.hidden) return;
      e.preventDefault();
      setActive(id);
      if (hasGsap) {
        gsap.to(window, { scrollTo: { y: target, offsetY: stickyOffset() - 10 }, duration: reduceMotion ? 0 : 0.7, ease: "power3.inOut", overwrite: true });
      } else {
        target.scrollIntoView();
      }
      history.replaceState(null, "", "#cat-" + id);
    });
  });

  if (hasGsap) {
    cats.forEach(function (cat) {
      ScrollTrigger.create({
        trigger: cat,
        start: function () { return "top " + (stickyOffset() + 8); },
        end: function () { return "bottom " + (stickyOffset() + 8); },
        onToggle: function (self) { if (self.isActive) setActive(cat.getAttribute("data-cat")); }
      });
    });
  }

  /* ------------------------------------------------ Suche */
  var input = $("#suche");
  var clearBtn = $(".search__clear");
  var statusEl = $("#suche-status");
  var emptyEl = $("[data-empty]");
  var dishes = $$(".dish").map(function (li) {
    var nrEl = li.querySelector(".dish__nr");
    return {
      el: li,
      nr: (li.id || "").replace("nr-", ""),
      text: norm(li.getAttribute("data-search")),
      name: " " + norm(li.querySelector(".dish__name").firstChild.textContent) + " "
    };
  });

  function norm(s) {
    return String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/ß/g, "ss").trim();
  }

  var refreshTimer;
  function applySearch(q) {
    var tokens = norm(q).split(/[\s,]+/).filter(Boolean);
    var hits = 0;
    dishes.forEach(function (d) {
      var ok = tokens.every(function (t) {
        if (/^\d+$/.test(t)) return d.nr.indexOf(t) === 0 || d.name.indexOf(" " + t + " ") !== -1;
        return d.text.indexOf(t) !== -1;
      });
      d.el.hidden = !ok;
      if (ok) hits++;
    });
    $$(".dishes").forEach(function (ul) {
      ul.hidden = !ul.querySelector(".dish:not([hidden])");
    });
    cats.forEach(function (cat) {
      var any = !!cat.querySelector(".dish:not([hidden])");
      cat.hidden = !any;
      var chip = $('[data-chip="' + cat.getAttribute("data-cat") + '"]');
      if (chip) chip.classList.toggle("is-empty", !any);
    });
    emptyEl.hidden = hits !== 0;
    if (tokens.length) {
      var first = cats.filter(function (c) { return !c.hidden; })[0];
      if (first) setActive(first.getAttribute("data-cat"));
    }
    clearBtn.hidden = tokens.length === 0;
    statusEl.textContent = tokens.length ? (hits === 1 ? "1 Gericht gefunden" : hits + " Gerichte gefunden") : "";
    if (hasGsap) {
      clearTimeout(refreshTimer);
      refreshTimer = setTimeout(function () { ScrollTrigger.refresh(); }, 150);
    }
  }
  input.addEventListener("input", function () { applySearch(input.value); });
  clearBtn.addEventListener("click", function () {
    input.value = "";
    applySearch("");
    input.focus();
  });

  /* ------------------------------------------------ Bestellzettel */
  var KEY = "pinocchio2-bestellzettel";
  var items = [];
  try { items = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { items = []; }

  var dockBtn = $("[data-open-zettel]");
  var countEl = $("[data-count]");
  var sumEl = $("[data-sum]");
  var dialog = $("[data-zettel]");
  var panel = $("[data-zettel-panel]");
  var scrim = $(".zettel__scrim");
  var listEl = $("[data-zettel-list]");
  var totalEl = $("[data-zettel-total]");
  var live = $("[data-live]");

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(items)); } catch (e) { /* privater Modus */ }
  }
  function totals() {
    return items.reduce(function (a, it) { a.count += it.qty; a.sum += it.qty * it.price; return a; }, { count: 0, sum: 0 });
  }

  function renderDock() {
    var t = totals();
    countEl.textContent = t.count;
    sumEl.textContent = euro(t.sum);
    dockBtn.setAttribute("aria-label", "Bestellzettel öffnen, " + t.count + (t.count === 1 ? " Gericht, " : " Gerichte, ") + euro(t.sum));
    var wasHidden = dockBtn.hidden;
    dockBtn.hidden = t.count === 0;
    if (wasHidden && !dockBtn.hidden && hasGsap && !reduceMotion) {
      gsap.fromTo(dockBtn, { y: 18, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 0.35, ease: "power3.out", clearProps: "transform,opacity,visibility" });
    }
  }

  function renderList() {
    listEl.innerHTML = "";
    if (!items.length) {
      var empty = document.createElement("li");
      empty.className = "zettel__empty";
      empty.textContent = "Noch leer. Tippen Sie in der Speisekarte auf einen Preis.";
      listEl.appendChild(empty);
    }
    items.forEach(function (it, i) {
      var li = document.createElement("li");
      li.className = "zettel__item";
      var nr = it.nr ? '<span class="dish__nr">' + esc(it.nr) + "</span>" : "";
      var meta = [it.size, "je " + euro(it.price)].filter(Boolean).join(", ");
      li.innerHTML =
        '<div><p class="zettel__name">' + nr + esc(it.name) + '</p><p class="zettel__meta">' + esc(meta) + "</p></div>" +
        '<p class="zettel__line">' + euro(it.qty * it.price) + "</p>" +
        '<div class="zettel__qty">' +
        '<button type="button" data-dec="' + i + '" aria-label="Eins weniger: ' + esc(it.name) + '"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg></button>' +
        '<output aria-live="polite">' + it.qty + "</output>" +
        '<button type="button" data-inc="' + i + '" aria-label="Eins mehr: ' + esc(it.name) + '"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></button>' +
        "</div>";
      listEl.appendChild(li);
    });
    totalEl.textContent = euro(totals().sum);
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function addItem(btn) {
    var it = {
      nr: btn.getAttribute("data-nr") || "",
      name: btn.getAttribute("data-name"),
      size: btn.getAttribute("data-size") || "",
      price: parseFloat(btn.getAttribute("data-price"))
    };
    var key = it.nr + "|" + it.name + "|" + it.size;
    var found = items.filter(function (x) { return x.nr + "|" + x.name + "|" + x.size === key; })[0];
    if (found) found.qty += 1; else { it.qty = 1; items.push(it); }
    save();
    renderDock();
    renderList();

    btn.classList.add("is-added");
    clearTimeout(btn.__t);
    btn.__t = setTimeout(function () { btn.classList.remove("is-added"); }, 1100);

    var t = totals();
    live.textContent = (it.nr ? "Nummer " + it.nr + ", " : "") + it.name + (it.size ? ", " + it.size : "") + " notiert. Zettel: " + t.count + " Gerichte, " + euro(t.sum) + ".";
    fly(btn);
  }

  function bump() {
    if (!hasGsap || reduceMotion) return;
    gsap.fromTo(countEl, { scale: 1.4 }, { scale: 1, duration: 0.4, ease: "back.out(3)", overwrite: true });
  }

  function fly(fromEl) {
    var target = dockBtn.hidden ? null : countEl;
    if (!hasGsap || reduceMotion || !target) return bump();
    var a = fromEl.getBoundingClientRect();
    var b = target.getBoundingClientRect();
    var chip = document.createElement("span");
    chip.className = "fly";
    chip.setAttribute("aria-hidden", "true");
    chip.textContent = "+1";
    document.body.appendChild(chip);
    var w = chip.offsetWidth, h = chip.offsetHeight;
    var x0 = a.left + a.width / 2 - w / 2, y0 = a.top + a.height / 2 - h / 2;
    var x1 = b.left + b.width / 2 - w / 2, y1 = b.top + b.height / 2 - h / 2;
    gsap.set(chip, { x: x0, y: y0, scale: 0.7, autoAlpha: 0 });
    gsap.timeline({ onComplete: function () { chip.remove(); bump(); } })
      .to(chip, { autoAlpha: 1, scale: 1, duration: 0.12, ease: "power2.out" })
      .to(chip, { x: x1, duration: 0.55, ease: "power1.inOut" }, 0.04)
      .to(chip, { y: y1, duration: 0.55, ease: "back.in(1.4)" }, 0.04)
      .to(chip, { scale: 0.55, autoAlpha: 0, duration: 0.14, ease: "power2.out" }, ">-0.1");
  }

  document.addEventListener("click", function (e) {
    var addBtn = e.target.closest(".price, .coupon__add");
    if (addBtn) { addItem(addBtn); return; }
    var inc = e.target.closest("[data-inc]");
    var dec = e.target.closest("[data-dec]");
    if (inc || dec) {
      var i = parseInt((inc || dec).getAttribute(inc ? "data-inc" : "data-dec"), 10);
      items[i].qty += inc ? 1 : -1;
      var removed = items[i].qty <= 0 ? items.splice(i, 1)[0] : null;
      save(); renderDock(); renderList();
      if (removed) live.textContent = removed.name + " vom Zettel gestrichen.";
      var again = listEl.querySelector('[data-' + (inc ? "inc" : "dec") + '="' + i + '"]') || listEl.querySelector("button") || $("[data-close-zettel].zettel__close");
      if (again) again.focus();
    }
  });

  $("[data-clear-zettel]").addEventListener("click", function () {
    items = [];
    save(); renderDock(); renderList();
    live.textContent = "Bestellzettel geleert.";
  });

  function isDesktop() { return window.matchMedia("(min-width: 900px)").matches; }

  function openZettel() {
    renderList();
    dialog.showModal();
    doc.style.overflow = "hidden";
    if (hasGsap && !reduceMotion) {
      var from = isDesktop() ? { xPercent: 100 } : { yPercent: 100 };
      gsap.fromTo(panel, from, { xPercent: 0, yPercent: 0, duration: 0.45, ease: "expo.out", overwrite: true });
      gsap.fromTo(scrim, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, ease: "power2.out", overwrite: true });
    }
  }

  function closeZettel() {
    var done = function () { dialog.close(); doc.style.overflow = ""; gsap && gsap.set([panel, scrim], { clearProps: "all" }); };
    if (hasGsap && !reduceMotion) {
      var to = isDesktop() ? { xPercent: 100 } : { yPercent: 100 };
      to.duration = 0.25; to.ease = "power2.inOut"; to.overwrite = true; to.onComplete = done;
      gsap.to(panel, to);
      gsap.to(scrim, { autoAlpha: 0, duration: 0.22, ease: "power2.out", overwrite: true });
    } else {
      dialog.close(); doc.style.overflow = "";
    }
  }

  dockBtn.addEventListener("click", openZettel);
  $$("[data-close-zettel]").forEach(function (b) { b.addEventListener("click", closeZettel); });
  dialog.addEventListener("cancel", function (e) { e.preventDefault(); closeZettel(); });

  renderDock();
  renderList();

  /* ------------------------------------------------ Bewegung (GSAP) */
  if (!hasGsap) return;

  var mm = gsap.matchMedia();

  mm.add("(prefers-reduced-motion: no-preference)", function () {
    // 1) Einziger orchestrierter Moment: Die Pizza wird belegt.
    var ready = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    var split;
    ready.then(function () {
      split = SplitText.create(".hero__title", { type: "lines", mask: "lines", linesClass: "hl" });

      var intro = gsap.timeline({ defaults: { ease: "power4.out" } });
      intro
        .from(".status", { autoAlpha: 0, y: 10, duration: 0.5 }, 0)
        .from(split.lines, { yPercent: 105, duration: 0.9, stagger: 0.09 }, 0.05)
        .from(".hero__lead", { autoAlpha: 0, y: 14, duration: 0.7 }, 0.35)
        .from(".callnum__in", { yPercent: 112, duration: 1, stagger: 0.1, ease: "expo.out" }, 0.3)
        .from([".hero__actions", ".hero__facts"], { autoAlpha: 0, y: 12, duration: 0.6, stagger: 0.08 }, 0.65);

      var pz = gsap.timeline({ defaults: { ease: "power3.out" } });
      pz
        .from(".pz-shadow", { autoAlpha: 0, duration: 0.4 }, 0)
        .from(".pz-crust, .pz-char", { autoAlpha: 0, scale: 0.86, svgOrigin: "220 220", duration: 0.6, ease: "back.out(1.4)" }, 0)
        .from(".pz-sauce", { scale: 0.2, rotation: -100, svgOrigin: "220 220", duration: 0.75, ease: "expo.out" }, 0.25)
        .from(".pz-cheese", { autoAlpha: 0, scale: 0.3, transformOrigin: "50% 50%", duration: 0.45, stagger: { each: 0.025, from: "random" }, ease: "back.out(2)" }, 0.55)
        .from(".pz-top", { autoAlpha: 0, y: -60, rotation: function () { return gsap.utils.random(-90, 90); }, transformOrigin: "50% 50%", duration: 0.5, stagger: { each: 0.03, from: "random" }, ease: "back.out(1.6)" }, 0.8)
        .from(".pz-cut", { drawSVG: "50% 50%", duration: 0.3, stagger: 0.07, ease: "power2.inOut" }, "+=0.05")
        .from(".sticker", { autoAlpha: 0, scale: 0.6, rotation: -30, duration: 0.5, ease: "back.out(2.2)" }, "-=0.2");
      intro.add(pz, 0.1);

      gsap.set([".hero__title", ".hero__lead", ".callnum", ".hero__actions", ".hero__facts", ".status", ".pizza", ".sticker"], { visibility: "visible" });
      doc.classList.remove("anim");
    });

    // 2) Beim Scrollen dreht sich die Pizza weiter, wie auf dem Schieber.
    gsap.to(".pz-spin", {
      rotation: 70,
      svgOrigin: "220 220",
      ease: "none",
      scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: 0.5 }
    });

    // 3) Der Stempel im Dönnerstag-Block wird einmal "aufgedrückt".
    gsap.from("[data-stamp] .stamp__ring", {
      scale: 1.7,
      rotation: -40,
      autoAlpha: 0,
      duration: 0.55,
      ease: "back.out(1.8)",
      scrollTrigger: { trigger: ".donner", start: "top 70%", once: true }
    });

    return function () { if (split) split.revert(); };
  });

  window.addEventListener("load", function () { ScrollTrigger.refresh(); });
})();
