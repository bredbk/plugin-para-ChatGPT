"""Defeitos que só apareciam com voz de verdade, e a preparação do PC do estúdio."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from estudio.episodio import Episodio
from estudio.fila import Fila
from estudio.narracao import conferir_voz, pasta_modelos
from estudio.painel import aplicativo
from estudio.producao import produzir
from estudio.voz.audio import avaliar_fala, gravar_wav, ler_wav, limitar, medir_loudness, normalizar_duas_passagens

RAIZ = Path(__file__).parents[1]
LUA = json.loads((RAIZ / "estudio/exemplos/lua.json").read_text(encoding="utf8"))
SR = 48000


def fala_com_picos(segundos=6):
    """Sílabas de ataque forte: média baixa e pico alto, como numa voz real."""
    t = np.arange(int(segundos * SR)) / SR
    fase = t % .22
    y = .9 * np.exp(-fase * 28) * np.sin(2 * np.pi * 190 * t) + .02 * np.sin(2 * np.pi * 300 * t)
    return y * (t % 1.5 < 1.1)


def test_volume_e_duracao_com_picos_altos(tmp_path):
    """Antes: volume abaixo da meta e áudio dois quadros mais longo que o vídeo."""
    y = fala_com_picos()
    gravar_wav(str(tmp_path / "a.wav"), y, SR)
    antes = medir_loudness(str(tmp_path / "a.wav"))
    assert float(antes["input_tp"]) - float(antes["input_i"]) > 12.5  # não cabe só com ganho
    normalizar_duas_passagens(str(tmp_path / "a.wav"), str(tmp_path / "b.wav"))
    depois = medir_loudness(str(tmp_path / "b.wav"))
    assert abs(float(depois["input_i"]) + 14) < .3 and float(depois["input_tp"]) <= -1.4
    assert len(ler_wav(str(tmp_path / "b.wav"))[0]) == len(y)
    assert [p.name for p in tmp_path.glob("*.norm.wav")] == []


def test_limitador():
    y = fala_com_picos(2)
    z = limitar(y, SR, .3)
    assert len(z) == len(y) and np.max(np.abs(z)) <= .3 + 1e-9
    assert limitar(y, SR, 1.0) is y  # sem pico acima do teto, nada muda


def test_silencio_nao_quebra(tmp_path):
    gravar_wav(str(tmp_path / "a.wav"), np.zeros(SR), SR)
    normalizar_duas_passagens(str(tmp_path / "a.wav"), str(tmp_path / "b.wav"))
    assert len(ler_wav(str(tmp_path / "b.wav"))[0]) == SR


@pytest.mark.parametrize("sr", [24000, 44100])
def test_consoante_nao_e_estalo(sr):
    t = np.arange(int(1.6 * sr)) / sr
    y = .2 * np.sin(2 * np.pi * 180 * t)
    q, n = int(.8 * sr), int(.012 * sr)
    # Pausa curta com bordas suaves e explosão de ruído, como em "t" e "k".
    y *= np.interp(np.arange(len(y)) - q, np.array([-.08, -.06, .012, .03]) * sr, [1, 0, 0, 1])
    consoante = y.copy()
    consoante[q:q + n] += np.random.default_rng(3).normal(0, .12, n) * np.exp(-np.arange(n) / (.005 * sr))
    estalo = y.copy()
    estalo[q - int(.03 * sr)] += .4
    texto = "a gata foi para casa"
    assert not any("estalo" in p for p in avaliar_fala(consoante, sr, texto, "pt").problemas)
    assert any("estalo" in p for p in avaliar_fala(estalo, sr, texto, "pt").problemas)


def test_falta_de_voz_aparece_antes_de_renderizar(tmp_path, monkeypatch):
    for v in ("ESTUDIO_MOTOR_PT", "ESTUDIO_MOTOR_EN", "ESTUDIO_VOZ_PT", "ESTUDIO_VOZ_EN"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("ESTUDIO_MODELOS", str(tmp_path))
    with pytest.raises(ValueError, match="M1.json"):
        conferir_voz("local", "pt")
    monkeypatch.setattr("estudio.producao.conferir_voz",
                        lambda modo, lang: conferir_voz(modo, lang) if lang == "en" else None)
    with pytest.raises(ValueError, match="kokoro-v1.0.onnx"):  # EN falta: nem o PT começa
        produzir(Episodio.model_validate(LUA), tmp_path / "saida", "local")
    assert not (tmp_path / "saida").exists()


def test_pastas_nao_dependem_do_diretorio_atual(tmp_path, monkeypatch):
    """Um cliente MCP inicia o servidor de outra pasta e precisa ver a mesma fila do painel."""
    monkeypatch.delenv("ESTUDIO_MODELOS", raising=False)
    monkeypatch.chdir(tmp_path)
    assert pasta_modelos() == RAIZ / "modelos"
    r = subprocess.run([sys.executable, "-c", "from estudio import fila; print(fila.RAIZ)"], cwd=tmp_path,
                       env={"PYTHONPATH": str(RAIZ), "PATH": ""}, capture_output=True, text=True, check=True)
    assert Path(r.stdout.strip()) == RAIZ


def test_pedido_completo(tmp_path):
    f = Fila(tmp_path)
    f.importar(Episodio.model_validate(LUA))
    with TestClient(aplicativo(f), base_url="http://localhost") as c:
        texto = c.get("/pedido").json()
    for trecho in ("- lua: Lua e a bola vermelha", '"versao":2', "nomes_foneticos", "Tema de hoje"):
        assert trecho in texto
