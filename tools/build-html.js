// Bettet das Icon- und Logo-Sprite in alle HTML-Seiten ein (wiederholbar).
// Aufruf: node tools/build-html.js
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
const m = require('../brand/mark.json');
const icons = fs.readFileSync(path.join(root, 'assets/img/icons.svg'), 'utf8')
  .replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '');
// Signal-Punkt: Farbe per CSS-Variable --logo-dot (sonst wie das Logo)
const markInner = `<path d="${m.bars}"/><circle cx="${m.dot.cx}" cy="${m.dot.cy}" r="${m.dot.r}" style="fill:var(--logo-dot,currentColor)"/>`;
const L = m.logo;
const logoFull = `<symbol id="logo-full" viewBox="0 0 ${L.W.toFixed(2)} ${L.H.toFixed(2)}"><g fill="currentColor"><g transform="scale(${L.sc.toFixed(5)}) translate(-12,-12)">${markInner}</g><path transform="translate(${(L.markW + L.gap).toFixed(2)},${(L.cap + L.yOff).toFixed(2)})" d="${L.wordmark.trim()}"/></g></symbol>`;
const logoMark = `<symbol id="logo-mark" viewBox="12 12 69 76"><g fill="currentColor">${markInner}</g></symbol>`;
const sprite = `<!--SPRITE:START--><svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true">${logoFull}${logoMark}${icons}</svg><!--SPRITE:END-->`;
for (const f of fs.readdirSync(root).filter((f) => f.endsWith('.html'))) {
  const p = path.join(root, f);
  let s = fs.readFileSync(p, 'utf8');
  if (s.includes('<!--ICON-SPRITE-->')) s = s.replace('<!--ICON-SPRITE-->', sprite);
  else if (s.includes('<!--SPRITE:START-->')) s = s.replace(/<!--SPRITE:START-->[\s\S]*?<!--SPRITE:END-->/, sprite);
  else continue;
  fs.writeFileSync(p, s);
  console.log('Sprite eingebettet:', f);
}
