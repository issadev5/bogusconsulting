// Erzeugt alle Logo-Dateien von BogusConsulting als SVG (Schrift in Pfade umgewandelt).
// Aufruf: node tools/build-brand.js <pfad-zu-node_modules>
const fs = require('fs');
const path = require('path');
const nm = process.argv[2];
const opentype = require(path.join(nm, 'opentype.js'));
const F = path.join(nm, 'geist/dist/fonts/geist-sans/');
const semi = opentype.loadSync(F + 'Geist-SemiBold.ttf');
const reg = opentype.loadSync(F + 'Geist-Regular.ttf');
const root = path.join(__dirname, '..');

// Bildmarke: zwei Balken (flach links, rund rechts) + Signal-Punkt. Artwork-Box x 12..81, y 12..88
const MARK = {
  bars: 'M14.5,12 H39 A17,17 0 0 1 39,46 H14.5 Q12,46 12,43.5 V14.5 Q12,12 14.5,12 Z M14.5,54 H64 A17,17 0 0 1 64,88 H14.5 Q12,88 12,85.5 V56.5 Q12,54 14.5,54 Z',
  dot: { cx: 72, cy: 29, r: 9 },
  box: { x: 12, y: 12, w: 69, h: 76 },
};
const markInner = (fill) => `<path fill="${fill}" d="${MARK.bars}"/><circle fill="${fill}" cx="${MARK.dot.cx}" cy="${MARK.dot.cy}" r="${MARK.dot.r}"/>`;

function wordmark(size) {
  const t1 = 'Bogus', t2 = 'Consulting';
  const track = -0.02 * size; // leichte Laufweitenreduktion
  let x = 0, d = '';
  for (const [font, text] of [[semi, t1], [reg, t2]]) {
    for (const ch of text) {
      const g = font.charToGlyph(ch);
      d += g.getPath(x, 0, size).toPathData(2) + ' ';
      x += g.advanceWidth * size / font.unitsPerEm + track;
    }
  }
  return { d, w: x - track };
}

const files = {};
// 1) Bildmarke
for (const [name, fill] of [['black', '#000'], ['white', '#fff']]) {
  files[`brand/bogusconsulting-bildmarke-${name}.svg`] =
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${MARK.box.x} ${MARK.box.y} ${MARK.box.w} ${MARK.box.h}" width="${MARK.box.w * 4}" height="${MARK.box.h * 4}">${markInner(fill)}</svg>`;
}
// 2) Logo horizontal (Bildmarke + Wortmarke)
const size = 100, cap = semi.tables.os2.sCapHeight * size / semi.unitsPerEm; // Versalhöhe
const markH = cap * 1.22, sc = markH / MARK.box.h, markW = MARK.box.w * sc;
const gap = size * 0.24;
const wm = wordmark(size);
const desc = -semi.descender * size / semi.unitsPerEm; // Unterlänge (g)
const W = markW + gap + wm.w, H = Math.max(markH, cap + (markH - cap) / 2 + desc * 0.92);
const yOff = (markH - cap) / 2; // Wortmarke vertikal auf Bildmarke zentriert (Versalhöhe)
const logo = (fill) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W.toFixed(2)} ${H.toFixed(2)}" width="${(W * 2).toFixed(0)}" height="${(H * 2).toFixed(0)}"><g transform="scale(${sc.toFixed(5)}) translate(${-MARK.box.x},${-MARK.box.y})">${markInner(fill)}</g><path fill="${fill}" transform="translate(${(markW + gap).toFixed(2)},${(cap + yOff).toFixed(2)})" d="${wm.d}"/></svg>`;
files['brand/bogusconsulting-logo-black.svg'] = logo('#000');
files['brand/bogusconsulting-logo-white.svg'] = logo('#fff');
// 3) App-Icon (weiße Marke auf schwarzem, abgerundetem Quadrat)
const icon = (r) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="512" height="512"><rect width="100" height="100" rx="${r}" fill="#000"/><g transform="translate(50,50) scale(0.62) translate(${-(MARK.box.x + MARK.box.w / 2)},${-(MARK.box.y + MARK.box.h / 2)})">${markInner('#fff')}</g></svg>`;
files['brand/bogusconsulting-app-icon.svg'] = icon(22);
files['assets/img/favicon.svg'] = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#000"/><g transform="translate(50,50) scale(0.66) translate(${-(MARK.box.x + MARK.box.w / 2)},${-(MARK.box.y + MARK.box.h / 2)})">${markInner('#fff')}</g></svg>`;
// 4) Fürs Web: Logo-Symbol zum Einbetten
files['assets/img/logo.svg'] = logo('currentColor');
fs.writeFileSync(path.join(root, 'brand/mark.json'), JSON.stringify({ ...MARK, logo: { W, H, sc, markW, gap, cap, yOff, wordmark: wm.d } }));
for (const [f, c] of Object.entries(files)) fs.writeFileSync(path.join(root, f), c);
console.log('geschrieben:', Object.keys(files).join(', '));
console.log('Logo-Seitenverhältnis', (W / H).toFixed(3));
