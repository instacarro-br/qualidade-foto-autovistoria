// Confere que a versão JavaScript dá os mesmos números e avisos da versão Python. Uso: node tests/test_js.mjs
import { readFileSync } from 'node:fs';
import { medirPixels, nivelAviso } from '../web/medirFoto.js';

const fix = new URL('./fixtures/', import.meta.url);
const esperado = JSON.parse(readFileSync(new URL('esperado.json', fix)));
let falhas = 0;
for (const [nome, e] of Object.entries(esperado)) {
  const px = readFileSync(new URL(`${nome}.rgba`, fix));
  const { brilho, nitidez } = medirPixels(px, e.w, e.h);
  const ok = Math.abs(brilho - e.brilho) < 0.01 && Math.abs(nitidez - e.nitidez) / Math.max(1, e.nitidez) < 0.001
    && nivelAviso('', brilho, nitidez) === e.aviso
    && nivelAviso('photo_dashboard', brilho, nitidez) === e.aviso_painel
    && nivelAviso('roof_damage', brilho, nitidez) === e.aviso_teto;
  console.log(`${ok ? 'ok   ' : 'FALHA'} ${nome.padEnd(10)} brilho ${brilho.toFixed(2)} (py ${e.brilho.toFixed(2)})  nitidez ${nitidez.toFixed(2)} (py ${e.nitidez.toFixed(2)})`);
  if (!ok) falhas++;
}
if (falhas) { console.error(`${falhas} caso(s) com diferença`); process.exit(1); }
console.log('js: ok');
