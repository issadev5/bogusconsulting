// Baut aus Lucide-Icons ein SVG-Sprite (assets/img/icons.svg), das in die HTML-Seiten eingebettet wird.
// Aufruf: node tools/build-icons.js <pfad-zu-node_modules>
const fs = require('fs'), path = require('path');
const dir = path.join(process.argv[2], 'lucide-static/icons');
const names = ['check','x','map-pin','badge-check','phone','mail','plus','megaphone','users','search','target','clock',
  'euro','shield-check','menu','user-round','send','heart','bell','ellipsis','chevron-down','chevron-right','sparkles',
  'bookmark','message-circle','trending-up','calendar-check','hammer','zap','flame','car','heart-pulse','truck','chef-hat',
  'factory','hard-hat','inbox','list-checks','pause','play','user-check','filter','refresh-cw','smartphone',
  'briefcase-business','file-text','circle-check','square','square-check','radar','image','video','mail-open',
  'monitor-smartphone','globe','chart-column','mouse-pointer-click','user-search','award','layers','layout-template',
  'camera','repeat-2','calendar-days','palette','house','brick-wall','construction','anvil','paint-roller','solar-panel',
  'shovel','cog','flask-conical','bell-ring'];
// Marken-Icons (simple-icons, CC0) als gefüllte Symbole
const brands = ['facebook', 'instagram'];
let out = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">';
for (const n of names) {
  const src = fs.readFileSync(path.join(dir, n + '.svg'), 'utf8');
  const inner = src.replace(/<!--[\s\S]*?-->/, '').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/\s+/g, ' ').trim();
  out += `<symbol id="i-${n}" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">${inner}</g></symbol>`;
}
for (const n of brands) {
  const src = fs.readFileSync(path.join(process.argv[2], 'simple-icons/icons', n + '.svg'), 'utf8');
  const d = src.match(/ d="([^"]+)"/)[1];
  out += `<symbol id="b-${n}" viewBox="0 0 24 24"><path fill="currentColor" d="${d}"/></symbol>`;
}
out += '</svg>';
fs.writeFileSync(path.join(__dirname, '../assets/img/icons.svg'), out);
console.log(names.length + ' Icons, ' + out.length + ' Bytes');
