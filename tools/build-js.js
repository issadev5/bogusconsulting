// Bündelt das 3D-Modul (Three.js) zu assets/js/hero3d.js
// Aufruf: node tools/build-js.js <pfad-zu-node_modules>
const path = require('path');
const nm = process.argv[2];
const esbuild = require(path.join(nm, 'esbuild'));
esbuild.buildSync({
  entryPoints: [path.join(__dirname, 'hero3d.src.js')],
  bundle: true, format: 'esm', minify: true, target: 'es2020',
  nodePaths: [nm],
  outfile: path.join(__dirname, '../assets/js/hero3d.js'),
  legalComments: 'eof',
});
console.log('ok');
