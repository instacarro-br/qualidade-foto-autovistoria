// Brilho e nitidez de uma foto da autovistoria, e o nível de aviso. Roda no navegador, local e offline.
// Mesma conta de python/medir_foto.py.
//
// Foto já tirada:   const bmp = await createImageBitmap(arquivo, { imageOrientation: 'from-image' });
//                   const { brilho, nitidez } = medirFoto(bmp);
// Frame do preview: desenhe o <video> num canvas de no máximo 800 px no lado maior e chame
//                   medirPixels(ctx.getImageData(0, 0, w, h).data, w, h).
// Atenção: os limites foram calibrados em fotos enviadas (ver README). No preview os valores podem mudar.

const PAINEL = ['foto_hodometer', 'photo_painel_ligado_com_hodometro_visivel', 'panel_alert', 'photo_dashboard'];

export const LIMITE_FORTE = 12; // brilho < 12 ou nitidez < 12
export const LIMITE_DICA_BRILHO = 22; // dica leve: brilho de 12 a 22 (não usada na 1ª versão)

export type Nivel = 'forte' | 'dica' | 'nenhum';

export function medirPixels(rgba: ArrayLike<number>, w: number, h: number): { brilho: number; nitidez: number } {
  const g = new Float32Array(w * h); // tons de cinza
  let soma = 0;
  for (let i = 0; i < w * h; i++) {
    g[i] = Math.round(0.299 * rgba[4 * i] + 0.587 * rgba[4 * i + 1] + 0.114 * rgba[4 * i + 2]);
    soma += g[i];
  }
  const brilho = soma / (w * h); // 0 (preto) a 255 (branco)

  let s = 0, s2 = 0, n = 0; // variância do Laplaciano (4 vizinhos)
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x;
    const lap = g[i - 1] + g[i + 1] + g[i - w] + g[i + w] - 4 * g[i];
    s += lap; s2 += lap * lap; n++;
  }
  return { brilho, nitidez: s2 / n - (s / n) ** 2 };
}

export function medirFoto(bitmap: ImageBitmap): { brilho: number; nitidez: number } {
  const esc = Math.min(1, 800 / Math.max(bitmap.width, bitmap.height)); // mesma escala para todas as fotos
  const w = Math.round(bitmap.width * esc), h = Math.round(bitmap.height * esc);
  const ctx = new OffscreenCanvas(w, h).getContext('2d')!;
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(bitmap, 0, 0, w, h);
  return medirPixels(ctx.getImageData(0, 0, w, h).data, w, h);
}

export function nivelAviso(tipoFoto: string, brilho: number, nitidez: number): Nivel {
  const usaBrilho = !PAINEL.includes(tipoFoto); // painel aceso é escuro e está ok
  const usaNitidez = tipoFoto !== 'roof_damage'; // forro do teto é liso por natureza
  if ((usaBrilho && brilho < LIMITE_FORTE) || (usaNitidez && nitidez < LIMITE_FORTE)) return 'forte';
  if (usaBrilho && brilho < LIMITE_DICA_BRILHO) return 'dica';
  return 'nenhum';
}
