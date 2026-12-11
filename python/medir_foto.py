"""Brilho e nitidez de uma foto da autovistoria, e o nível de aviso (versão usada no estudo, Python).
Uso: python medir_foto.py foto.jpg [tipo_da_foto]
Requer: pip install pillow numpy"""
import sys
import numpy as np
from PIL import Image, ImageOps

PAINEL = {"foto_hodometer", "photo_painel_ligado_com_hodometro_visivel", "panel_alert", "photo_dashboard"}


def medir_foto(caminho):
    im = ImageOps.exif_transpose(Image.open(caminho)).convert("L")  # tons de cinza, orientação correta
    im.thumbnail((800, 800))                                           # mesma escala para todas as fotos
    g = np.asarray(im, dtype=np.float32)
    brilho = float(g.mean())                                           # 0 (preto) a 255 (branco)
    lap = g[1:-1, :-2] + g[1:-1, 2:] + g[:-2, 1:-1] + g[2:, 1:-1] - 4 * g[1:-1, 1:-1]
    nitidez = float(lap.var())                                         # variância do Laplaciano
    return brilho, nitidez


def nivel_aviso(tipo_foto, brilho, nitidez):
    usa_brilho = tipo_foto not in PAINEL       # painel aceso é escuro e está ok
    usa_nitidez = tipo_foto != "roof_damage"   # forro do teto é liso por natureza
    if (usa_brilho and brilho < 12) or (usa_nitidez and nitidez < 12):
        return "forte"
    if usa_brilho and brilho < 22:
        return "dica"
    return "nenhum"


if __name__ == "__main__":
    b, n = medir_foto(sys.argv[1])
    tipo = sys.argv[2] if len(sys.argv) > 2 else ""
    print(f"brilho={b:.1f} nitidez={n:.1f} aviso={nivel_aviso(tipo, b, n)}")
