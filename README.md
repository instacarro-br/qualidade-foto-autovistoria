# Qualidade da foto da autovistoria: brilho e nitidez

Mede o brilho e a nitidez de uma foto do carrossel e diz se ela deve receber aviso. É o código do spike da SUI-2262 (Feedback de qualidade na captura de fotos). Roda no aparelho, sem internet e sem modelo: são duas contas simples sobre os pixels.

## A regra

| Medida | Como calcula | Aviso forte |
|---|---|---|
| Brilho | média dos tons de cinza (0 = preto, 255 = branco) | brilho < 12 |
| Nitidez | variância do Laplaciano (4 vizinhos) | nitidez < 12 |

Antes de medir, a foto é convertida para tons de cinza e reduzida para no máximo 800 px no lado maior. **Os limites só valem com essa escala**, porque a nitidez muda com a resolução.

Exceções por tipo de foto:
- **Painel/hodômetro** (`foto_hodometer`, `photo_painel_ligado_com_hodometro_visivel`, `panel_alert`, `photo_dashboard`): sem regra de brilho. O painel aceso numa cabine escura é legível.
- **Teto interno** (`roof_damage`): sem regra de nitidez. O forro é liso e parece borrado.

O código também devolve um nível `dica` (brilho de 12 a 22), mas a 1ª versão da SUI-2262 usa só o `forte`.

## Uso

**Navegador / WebView** (`web/medirFoto.ts` ou `web/medirFoto.js`):

```js
import { medirFoto, medirPixels, nivelAviso } from './medirFoto.js';

// Foto já tirada
const bmp = await createImageBitmap(arquivo, { imageOrientation: 'from-image' });
const { brilho, nitidez } = medirFoto(bmp);
nivelAviso('rear_tire', brilho, nitidez); // 'forte' | 'dica' | 'nenhum'

// Frame do preview: desenhe o <video> num canvas de até 800 px no lado maior
const { data } = ctx.getImageData(0, 0, w, h);
const medida = medirPixels(data, w, h);
```

**Python** (`python/medir_foto.py`, a versão usada no estudo):

```
pip install pillow numpy
python python/medir_foto.py foto.jpg rear_tire
# brilho=87.3 nitidez=412.5 aviso=nenhum
```

## Desempenho do aviso forte no estudo

Fotos reais da autovistoria (desde 15/08/2026), com 449 delas classificadas a olho como boa ou ruim:

| Indicador | Valor |
|---|---|
| Fotos boas com aviso | ~0,15% (1 em cada ~700) |
| Avisos certos (foto realmente ruim) | 9 em cada 10 |
| Fotos ruins pegas | ~metade |
| Fotos com aviso | ~1,5% |
| Vistorias com algum aviso | ~8% |

Cuidados:
- A calibração foi feita em **fotos já enviadas**. Um frame do preview tem outra resolução, exposição e compressão, então os números podem mudar e os limites precisam ser conferidos lá.
- Um único avaliador classificou as fotos, em miniatura, e os limites foram escolhidos nessa mesma amostra. A validação com as fotos classificadas pela Qualidade ainda está pendente.

## Testes

Imagens sintéticas (nenhuma foto real) em `tests/fixtures/`. O teste em Node confere que a versão JavaScript dá os mesmos números e avisos da versão Python.

```
python tests/gerar_fixtures.py   # só se mudar a conta em Python
python tests/test_python.py
node tests/test_js.mjs
```
