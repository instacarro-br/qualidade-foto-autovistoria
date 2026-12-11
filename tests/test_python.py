"""Confere a versão Python contra os casos sintéticos. Uso: python -m pytest tests  (ou python tests/test_python.py)"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parent / "python"))
from medir_foto import medir_foto, nivel_aviso  # noqa: E402

FIX = RAIZ / "fixtures"
ESPERADO = json.loads((FIX / "esperado.json").read_text())


def test_niveis():
    aviso = {k: v["aviso"] for k, v in ESPERADO.items()}
    assert aviso == {"preta": "forte", "lisa": "forte", "boa": "nenhum", "meia_luz": "dica", "borrada": "forte"}


def test_excecoes():
    # painel: sem regra de brilho; teto interno: sem regra de nitidez
    assert ESPERADO["preta"]["aviso_painel"] == "forte"   # preta também é lisa, a nitidez ainda avisa
    assert ESPERADO["meia_luz"]["aviso_painel"] == "nenhum"
    assert ESPERADO["borrada"]["aviso_teto"] == "nenhum"
    assert nivel_aviso("roof_damage", 5, 3) == "forte"     # teto escuro ainda avisa pelo brilho


def test_valores_estaveis():
    for nome, e in ESPERADO.items():
        b, n = medir_foto(FIX / f"{nome}.png")
        assert abs(b - e["brilho"]) < 1e-6 and abs(n - e["nitidez"]) < 1e-6


if __name__ == "__main__":
    test_niveis(); test_excecoes(); test_valores_estaveis()
    print("python: ok")
