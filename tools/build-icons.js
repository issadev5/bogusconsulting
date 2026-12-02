// Baut aus Lucide-Icons ein SVG-Sprite (assets/img/icons.svg), das in die HTML-Seiten eingebettet wird.
// Aufruf: node tools/build-icons.js <pfad-zu-node_modules>
const fs = require('fs'), path = require('path');
const dir = path.join(process.argv[2], 'lucide-static/icons');
const names = ['check','x','map-pin','badge-check','layers','wallet','phone','mail','plus','megaphone','users','search',
  'monitor-smartphone','chart-column','target','mouse-pointer-2','message-circle','calendar-check','trending-up','clock',
  'euro','handshake','shield-check','menu','user-round','send','heart','bell','ellipsis','chevron-down','chevron-right',
  'arrow-up-right','user-search','hourglass','globe','zap','receipt','sparkles','thumbs-up','repeat-2','bookmark'];
let out = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">';
for (const n of names) {
  const src = fs.readFileSync(path.join(dir, n + '.svg'), 'utf8');
  const inner = src.replace(/<!--[\s\S]*?-->/, '').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/\s+/g, ' ').trim();
  out += `<symbol id="i-${n}" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">${inner}</g></symbol>`;
}
out += '</svg>';
fs.writeFileSync(path.join(__dirname, '../assets/img/icons.svg'), out);
console.log(names.length + ' Icons, ' + out.length + ' Bytes');
