// Copies the game and its libraries into www/, so the app works with no internet.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), www = path.join(here, 'www'), nm = path.join(here, 'node_modules'), put = (from, to) => { fs.mkdirSync(path.dirname(path.join(www, to)), { recursive: true }); fs.copyFileSync(from, path.join(www, to)); };
fs.rmSync(www, { recursive: true, force: true });
for (const f of ['game.js', 'sim.js', 'levels.js', 'text.js', 'sound.js', 'style.css']) put(path.join(here, '..', f), f);
put(path.join(nm, 'planck/dist/planck.mjs'), 'lib/planck.js'); put(path.join(nm, '@capacitor/core/dist/index.js'), 'lib/capacitor.js'); put(path.join(here, 'src/native.js'), 'native.js');
for (const f of ['three.module.js', 'three.core.js']) put(path.join(nm, 'three/build', f), 'lib/' + f);
for (const f of ['geometries/RoundedBoxGeometry.js', 'objects/Reflector.js', 'utils/BufferGeometryUtils.js']) put(path.join(nm, 'three/examples/jsm', f), 'lib/addons/' + f);
const ads = JSON.parse(fs.readFileSync(path.join(here, 'ads.json'), 'utf8')); fs.writeFileSync(path.join(www, 'ads.js'), `export default ${JSON.stringify({ rewarded: ads.rewarded, interstitial: ads.interstitial })};\n`);
const faces = [['Lilita One', 'lilita-one', 400, ['latin', 'latin-ext']], ['Nunito', 'nunito', 700, ['latin', 'latin-ext']], ['Nunito', 'nunito', 900, ['latin', 'latin-ext']], ['Lalezar', 'lalezar', 400, ['arabic']]], range = { latin: 'U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122', 'latin-ext': 'U+0100-0130,U+0132-0151,U+0154-024F', arabic: 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC' };
let css = ''; for (const [name, pkg, w, sets] of faces) for (const s of sets) { const f = `${pkg}-${s}-${w}-normal.woff2`; put(path.join(nm, '@fontsource', pkg, 'files', f), 'fonts/' + f); css += `@font-face{font-family:"${name}";font-weight:${w};font-display:swap;src:url(fonts/${f}) format("woff2");unicode-range:${range[s]}}\n`; }
fs.writeFileSync(path.join(www, 'fonts.css'), css);
let html = fs.readFileSync(path.join(here, '../index.html'), 'utf8'); const n = html.length;
html = html.replace(/<meta name="claude:search"[^>]*>\n/, '').replace(/<link rel="stylesheet" href="https:[^>]*>/, '<link rel="stylesheet" href="fonts.css">').replace(/<script type="importmap">.*?<\/script>/, `<script type="importmap">${JSON.stringify({ imports: { three: './lib/three.module.js', 'three/addons/': './lib/addons/', planck: './lib/planck.js', '@capacitor/core': './lib/capacitor.js' } })}</script>`).replace('<script type="module" src="game.js">', '<script type="module" src="native.js"></script>\n<script type="module" src="game.js">');
if (html.includes('https://')) throw new Error('The app page still loads something from the internet'); fs.writeFileSync(path.join(www, 'index.html'), html); console.log('www ready');
