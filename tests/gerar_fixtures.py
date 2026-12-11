"""Gera imagens sintéticas (nenhuma foto real) e os valores esperados pela versão Python.
Saída em tests/fixtures/: <nome>.png, <nome>.rgba (pixels crus para o teste em JavaScript) e esperado.json.
Uso: python tests/gerar_fixtures.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parent / "python"))
from medir_foto import medir_foto, nivel_aviso  # noqa: E402

W, H = 320, 240
rng = np.random.default_rng(42)


def textura(media, amplitude):
    base = rng.normal(media, amplitude, (H, W, 1)).clip(0, 255)
    cor = np.concatenate([base, base * 0.95, base * 1.05], axis=2).clip(0, 255)
    return Image.fromarray(cor.astype(np.uint8), "RGB")


casos = {
    "preta": Image.new("RGB", (W, H), (5, 5, 5)),                         # lente tampada / sem luz
    "lisa": Image.new("RGB", (W, H), (128, 128, 128)),                    # sem nenhum detalhe
    "boa": textura(120, 40),                                              # clara e com detalhe
    "meia_luz": textura(17, 6),                                           # um pouco escura
    "borrada": textura(120, 40).filter(ImageFilter.GaussianBlur(6)),      # tremida / fora de foco
}

saida = RAIZ / "fixtures"
saida.mkdir(exist_ok=True)
esperado = {}
for nome, im in casos.items():
    png = saida / f"{nome}.png"
    im.save(png)
    (saida / f"{nome}.rgba").write_bytes(im.convert("RGBA").tobytes())
    b, n = medir_foto(png)
    esperado[nome] = {"w": W, "h": H, "brilho": b, "nitidez": n,
                      "aviso": nivel_aviso("", b, n),
                      "aviso_painel": nivel_aviso("photo_dashboard", b, n),
                      "aviso_teto": nivel_aviso("roof_damage", b, n)}
(saida / "esperado.json").write_text(json.dumps(esperado, indent=1))
for nome, e in esperado.items():
    print(f"{nome:10s} brilho={e['brilho']:6.1f} nitidez={e['nitidez']:8.1f} aviso={e['aviso']}")
