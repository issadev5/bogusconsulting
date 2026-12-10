#!/usr/bin/env python3
"""Baut index.html aus src/template.html + src/speisekarte.json.

Aufruf:  python3 build.py
Preise oder Gerichte ändern: src/speisekarte.json bearbeiten, dann neu bauen.
"""
import html
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "src/speisekarte.json").read_text(encoding="utf-8"))
TEMPLATE = (ROOT / "src/template.html").read_text(encoding="utf-8")

NAV_LABELS = {
    "pizza": "Pizza",
    "drehspiess": "Drehspieß",
    "pizzabroetchen": "Pizzabrötchen",
    "ciabatta": "Ciabatta",
    "salate": "Salate",
    "schnitzel": "Schnitzel",
    "chicken": "Chicken",
    "pommes": "Wurst & Pommes",
    "getraenke": "Getränke",
}

CODES = {**DATA["zusatzstoffe"], **DATA["allergene"]}

PLUS = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'
CHECK = '<svg class="i i--check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


def esc(s):
    return html.escape(str(s), quote=True)


def euro(v):
    return f"{v:.2f}".replace(".", ",")


def codes_html(codes):
    if not codes:
        return ""
    parts = []
    for c in [c.strip() for c in codes.split(",")]:
        title = CODES.get(c, "")
        parts.append(f'<abbr title="{esc(title)}">{esc(c)}</abbr>')
    return f'<sup class="codes" aria-label="Kennzeichnung {esc(codes)}">{",".join(parts)}</sup>'


def price_button(item, value, size):
    name = item["name"]
    nr = item.get("nr", "")
    label_bits = [f"Nr. {nr}" if nr else "", name, size, f"{euro(value)} Euro"]
    aria = ", ".join(b for b in label_bits if b) + ", auf den Bestellzettel"
    size_html = f'<span class="price__size">{esc(size)}</span>' if size else ""
    return (
        f'<button class="price" type="button" data-nr="{esc(nr)}" data-name="{esc(name)}" '
        f'data-size="{esc(size)}" data-price="{value:.2f}" aria-label="{esc(aria)}">'
        f'{size_html}<span class="price__val">{euro(value)}</span>{PLUS}{CHECK}</button>'
    )


def dish_html(item, cat):
    nr = item.get("nr", "")
    cols = cat.get("spalten") or []
    prices = []
    if "preise" in item:
        for i, v in enumerate(item["preise"]):
            size = cols[i] if i < len(cols) else ""
            prices.append(price_button(item, v, size))
        price_cls = "dish__prices dish__prices--2"
    elif "single" in item:
        s = item["single"]
        prices.append(price_button(item, s["preis"], s["label"]))
        price_cls = "dish__prices dish__prices--single"
    else:
        prices.append(price_button(item, item["preis"], ""))
        price_cls = "dish__prices"

    search = " ".join([nr, item["name"], item.get("desc", ""), cat["titel"], NAV_LABELS.get(cat["id"], "")]).lower()
    nr_cls = "dish__nr dish__nr--ex" if item.get("ex") else "dish__nr"
    nr_html = (
        f'<span class="{nr_cls}"><span class="sr-only">Nummer </span>{esc(nr)}</span>'
        if nr
        else '<span class="dish__nr dish__nr--none" aria-hidden="true"></span>'
    )
    desc = f'<p class="dish__desc">{esc(item["desc"])}</p>' if item.get("desc") else ""
    anchor = f' id="nr-{esc(nr)}"' if nr else ""
    return (
        f'<li class="dish"{anchor} data-search="{esc(search)}">'
        f"{nr_html}"
        f'<div class="dish__body"><p class="dish__name">{esc(item["name"])}{codes_html(item.get("codes"))}</p>{desc}</div>'
        f'<div class="{price_cls}">{"".join(prices)}</div>'
        f"</li>"
    )


def list_html(items, cat):
    cols = cat.get("spalten") or []
    head = ""
    if cols:
        head = (
            '<li class="dish-cols" aria-hidden="true"><span></span><span></span>'
            f'<span class="dish-cols__sizes">{"".join(f"<span>{esc(c)}</span>" for c in cols)}</span></li>'
        )
    return f'<ul class="dishes" role="list">{head}{"".join(dish_html(i, cat) for i in items)}</ul>'


def category_html(cat):
    items = cat["gerichte"]
    if len(items) > 6:
        half = math.ceil(len(items) / 2)
        lists = list_html(items[:half], cat) + list_html(items[half:], cat)
        grid_cls = "cat__lists cat__lists--split"
    else:
        lists = list_html(items, cat)
        grid_cls = "cat__lists"
    notes = list(cat.get("hinweise") or [])
    notes_html = "".join(f"<li>{esc(n)}</li>" for n in notes)
    if cat.get("zeigeEx"):
        notes_html += '<li class="note-ex"><span class="dish__nr dish__nr--ex" aria-hidden="true">47</span> Rote Nummer: nicht in den Lieferangeboten wählbar</li>'
    sub = f'<p class="cat__sub">{esc(cat["untertitel"])}</p>' if cat.get("untertitel") else ""
    notes_block = f'<ul class="cat__notes" role="list">{notes_html}</ul>' if notes_html else ""
    return (
        f'<section class="cat" id="cat-{esc(cat["id"])}" data-cat="{esc(cat["id"])}" aria-labelledby="h-{esc(cat["id"])}">'
        f'<header class="cat__head"><div><h3 class="cat__title" id="h-{esc(cat["id"])}">{esc(cat["titel"])}</h3>{sub}</div>{notes_block}</header>'
        f'<div class="{grid_cls}">{lists}</div>'
        f"</section>"
    )


def nav_html():
    out = []
    for cat in DATA["kategorien"]:
        out.append(
            f'<a class="chip" href="#cat-{esc(cat["id"])}" data-chip="{esc(cat["id"])}">{esc(NAV_LABELS[cat["id"]])}</a>'
        )
    return "".join(out)


def angebote_html():
    out = []
    for a in DATA["angebote"]:
        lis = "".join(f"<li>{esc(x)}</li>" for x in a["inhalt"])
        aria = f'{a["titel"]}, {euro(a["preis"])} Euro, auf den Bestellzettel'
        out.append(
            f'<article class="coupon" aria-labelledby="t-{a["id"]}">'
            f'<div class="coupon__main"><h3 class="coupon__title" id="t-{a["id"]}">{esc(a["titel"])}</h3><ul class="coupon__list" role="list">{lis}</ul></div>'
            f'<div class="coupon__stub"><p class="coupon__price"><span class="sr-only">Preis: </span>{euro(a["preis"])}<span class="coupon__eur"> €</span></p>'
            f'<button class="btn btn--small btn--line coupon__add" type="button" data-nr="" data-name="{esc(a["titel"])}" '
            f'data-size="Lieferangebot" data-price="{a["preis"]:.2f}" aria-label="{esc(aria)}">'
            f'{PLUS}{CHECK}<span>Auf den Zettel</span></button></div>'
            f"</article>"
        )
    return "".join(out)


def legend_html():
    z = "".join(f"<li><b>{esc(k)}</b> {esc(v)}</li>" for k, v in DATA["zusatzstoffe"].items())
    a = "".join(f"<li><b>{esc(k)}</b> {esc(v)}</li>" for k, v in DATA["allergene"].items())
    return (
        '<div class="legend__cols"><div><h3>Zusatzstoffe</h3><ul role="list">' + z + "</ul></div>"
        '<div><h3>Allergene</h3><ul role="list">' + a + "</ul></div></div>"
    )


# ---------------------------------------------------------------- Pizza-SVG
def smooth_closed(pts):
    n = len(pts)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + "Z"


def blob(rng, cx, cy, r, n=10, jitter=0.18):
    pts = []
    off = rng.uniform(0, math.tau)
    for i in range(n):
        a = off + math.tau * i / n
        rr = r * (1 + rng.uniform(-jitter, jitter))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return smooth_closed(pts)


def scatter(rng, count, rmax, min_dist, taken, tries=4000):
    pts = []
    for _ in range(tries):
        if len(pts) >= count:
            break
        a = rng.uniform(0, math.tau)
        r = rmax * math.sqrt(rng.uniform(0.02, 1))
        p = (220 + r * math.cos(a), 220 + r * math.sin(a))
        if all(math.dist(p, q) >= d for q, d in taken + [(x, min_dist) for x in pts]):
            pts.append(p)
    for p in pts:
        taken.append((p, min_dist * 0.85))
    return pts


def pizza_svg():
    rng = random.Random(41236)
    C = 220
    parts = []
    parts.append(
        '<defs>'
        '<pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">'
        '<circle cx="3.5" cy="3.5" r="1.25" fill="#1E1915"/></pattern>'
        f'<clipPath id="sauceClip"><path d="{blob(random.Random(7), C, C, 166, 18, 0.035)}"/></clipPath>'
        '</defs>'
    )
    parts.append('<g class="pz-spin">')
    # harter Druck-Schatten
    parts.append(f'<circle class="pz-shadow" cx="{C + 9}" cy="{C + 11}" r="200" fill="#1E1915"/>')
    # Rand
    parts.append(
        f'<path class="pz-crust" d="{blob(rng, C, C, 200, 26, 0.02)}" fill="#E4B672" stroke="#1E1915" stroke-width="5"/>'
    )
    parts.append(f'<circle class="pz-crust" cx="{C}" cy="{C}" r="179" fill="none" stroke="#B9854A" stroke-width="3" opacity=".55"/>')
    # Leopardierung (Steinofen-Brandflecken)
    chars = []
    for _ in range(26):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(181, 195)
        x, y = C + r * math.cos(a), C + r * math.sin(a)
        chars.append(f'<path d="{blob(rng, x, y, rng.uniform(2.5, 7.5), 7, 0.35)}"/>')
    parts.append(f'<g class="pz-char" fill="#1E1915" opacity=".78">{"".join(chars)}</g>')
    # Tomatensauce + Raster
    sauce = blob(random.Random(7), C, C, 166, 18, 0.035)
    parts.append(
        f'<g class="pz-sauce"><path d="{sauce}" fill="#C3261A"/>'
        f'<rect x="40" y="40" width="360" height="360" fill="url(#dots)" opacity=".16" clip-path="url(#sauceClip)"/></g>'
    )
    taken = []
    # Käse
    cheese = []
    for (x, y) in scatter(rng, 13, 128, 46, taken):
        cheese.append(f'<path class="pz-cheese" d="{blob(rng, x, y, rng.uniform(19, 30), 9, 0.28)}" fill="#F6E4B4"/>')
    parts.append("".join(cheese))
    taken = []
    # Salami
    salami = []
    for (x, y) in scatter(rng, 8, 128, 58, taken):
        dots = "".join(
            f'<circle cx="{x + rng.uniform(-12, 12):.1f}" cy="{y + rng.uniform(-12, 12):.1f}" r="{rng.uniform(1.8, 3.2):.1f}" fill="#EBB29A"/>'
            for _ in range(5)
        )
        salami.append(
            f'<g class="pz-top"><circle cx="{x:.1f}" cy="{y:.1f}" r="23" fill="#A11C15" stroke="#1E1915" stroke-width="3"/>{dots}</g>'
        )
    parts.append("".join(salami))
    # Oliven
    olives = []
    for (x, y) in scatter(rng, 10, 138, 30, taken):
        olives.append(
            f'<g class="pz-top"><circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="none" stroke="#1E1915" stroke-width="5.5"/></g>'
        )
    parts.append("".join(olives))
    # Basilikum
    leaves = []
    for (x, y) in scatter(rng, 4, 110, 60, taken):
        rot = rng.uniform(0, 360)
        leaves.append(
            f'<g class="pz-top pz-basil" transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f})">'
            '<path d="M0,-19 C13,-11 13,11 0,19 C-13,11 -13,-11 0,-19Z" fill="#3D6B33" stroke="#1E1915" stroke-width="2.5"/>'
            '<path d="M0,-15 L0,15" stroke="#1E1915" stroke-width="1.6" opacity=".7"/></g>'
        )
    parts.append("".join(leaves))
    # Schnitte
    cuts = []
    for k in range(4):
        a = math.radians(22.5 + 45 * k)
        x1, y1 = C + 196 * math.cos(a), C + 196 * math.sin(a)
        x2, y2 = C - 196 * math.cos(a), C - 196 * math.sin(a)
        cuts.append(
            f'<path class="pz-cut" d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="#1E1915" stroke-width="3" stroke-linecap="round" opacity=".45" fill="none"/>'
        )
    parts.append("".join(cuts))
    parts.append("</g>")
    return (
        '<svg class="pizza" viewBox="0 0 440 440" role="img" aria-label="Illustration: Steinofenpizza mit Salami, Oliven und Basilikum">'
        + "".join(parts)
        + "</svg>"
    )


def main():
    out = TEMPLATE
    out = out.replace("{{NAV}}", nav_html())
    out = out.replace("{{MENU}}", "".join(category_html(c) for c in DATA["kategorien"]))
    out = out.replace("{{ANGEBOTE}}", angebote_html())
    out = out.replace("{{LEGENDE}}", legend_html())
    out = out.replace("{{PIZZA_SVG}}", pizza_svg())
    count = sum(len(c["gerichte"]) for c in DATA["kategorien"])
    out = out.replace("{{ANZAHL}}", str(count))
    (ROOT.parent / "index.html").write_text(out, encoding="utf-8")
    print(f"index.html gebaut: {count} Gerichte in {len(DATA['kategorien'])} Kategorien")


if __name__ == "__main__":
    main()
