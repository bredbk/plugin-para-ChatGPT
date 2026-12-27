"""Voz primeiro, vídeo depois: a duração real de cada fala define a cena.

Fluxo:
1. valida o texto de todas as cenas (legenda e fala têm de dizer o mesmo);
2. sintetiza cada fala, trata (fades, volume) e avalia; se tiver defeito,
   tenta outra semente;
3. mantém os cortes na grade do roteiro (30 fps por padrão). Cada cena começa num
   quadro inteiro e a voz entra num ponto exato em amostras, então nunca há
   deriva entre boca, legenda e áudio;
4. se o total exceder o limite, indica as falas longas. No modo puro
   do Scarlett, preserva o ritmo em vez de acelerar para caber;
5. grava voz.wav, timeline.json (com o envelope da boca por quadro),
   legendas.srt e qc.json.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .audio import RITMO_NATURAL, avaliar_fala, espalhar_picos, fim_do_som, gravar_wav, mudar_ritmo, nivelar, reamostrar, tratar_fala
from .ritmo import VELOCIDADE, RitmoNarrativo, Trecho
from .texto import (aplicar_dicionario, numero_por_extenso, pausa_apos,
                    texto_para_fala, validar_cena, validar_dicionario)

ATRASO_VOZ_S = 0.15      # a cena aparece um instante antes da voz
CENA_MINIMA_S = 1.2
VELOCIDADE_MAXIMA = 1.12
PASSO_VELOCIDADE = 0.02


class ErroEpisodio(Exception):
    pass


def fala_da_cena(cena: dict, idioma: str, dicionario: dict | None, nomes: dict | None = None) -> str:
    """O que a voz diz: a pronúncia, se houver; senão a legenda com dicionário e números por extenso."""
    base = (cena.get("pronuncia") or {}).get(idioma) or aplicar_dicionario(cena["texto"][idioma], dicionario, nomes)

    def troca(m: re.Match) -> str:
        return numero_por_extenso(int(m.group()), idioma) or m.group()

    return texto_para_fala(re.sub(r"\b\d{1,2}\b", troca, base))


def validar_episodio(ep: dict, idioma: str) -> list[str]:
    erros = []
    if idioma not in ep.get("idiomas", {}):
        erros.append(f"idioma {idioma!r} não configurado em 'idiomas'")
    dic = (ep.get("dicionario_pronuncia") or {}).get(idioma)
    nomes = (ep.get("nomes_foneticos") or {}).get(idioma)
    textos = [c["texto"][idioma] for c in ep.get("cenas", []) if idioma in c.get("texto", {})]
    erros += validar_dicionario(textos, dic, nomes, idioma)
    ids = set()
    for c in ep.get("cenas", []):
        if c["id"] in ids:
            erros.append(f"id de cena repetido: {c['id']}")
        ids.add(c["id"])
        if idioma not in c.get("texto", {}):
            erros.append(f"{c['id']}: sem texto em {idioma}")
            continue
        erros += validar_cena(c["id"], c["texto"][idioma], (c.get("pronuncia") or {}).get(idioma), idioma, nomes)
        fala = fala_da_cena(c, idioma, dic, nomes)
        if re.search(r"\d", fala):
            erros.append(f"{c['id']}/{idioma}: número que a voz não sabe ler: {fala!r} — escreva por extenso em 'pronuncia'")
    if not ep.get("cenas"):
        erros.append("episódio sem cenas")
    return erros


class Cache:
    """Guarda falas já sintetizadas: mudar uma frase só regera aquela frase."""

    def __init__(self, pasta: str | Path | None):
        self.pasta = Path(pasta) if pasta else None
        if self.pasta:
            self.pasta.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def chave(*partes) -> str:
        return hashlib.sha256(json.dumps(partes, ensure_ascii=False).encode()).hexdigest()[:24]

    def ler(self, chave: str):
        if self.pasta and (self.pasta / f"{chave}.npz").exists():
            d = np.load(self.pasta / f"{chave}.npz")
            return d["y"], int(d["sr"])
        return None

    def gravar(self, chave: str, y: np.ndarray, sr: int) -> None:
        if self.pasta:
            np.savez_compressed(self.pasta / f"{chave}.npz", y=y, sr=sr)


@dataclass
class Fala:
    y: np.ndarray
    sr: int
    semente: int
    tentativa: int
    problemas: list[str]
    caracteres_por_s: float
    indice_tomada: int = 0


def semente_da_cena(semente_base: int, cena_id: str, tomada: int = 0) -> int:
    """Semente estável por cena: depende do id e da tomada, não da posição na lista.

    Inserir, tirar ou reordenar cenas não muda a voz das outras (falha F3).
    Mudar a ``tomada`` de uma cena regrava só aquela fala (falha F4).
    """
    h = hashlib.sha256(f"{semente_base}|{cena_id}|{tomada}".encode()).digest()
    return int.from_bytes(h[:4], "big") % 1_000_000_007


def desacelerar(y, sr, texto, idioma, av):
    """Fala boa, só um pouco corrida: reduz até 12% sem mudar o tom, em vez de reprovar o vídeo."""
    alvo = 0.96 * RITMO_NATURAL[idioma][1]
    if len(av.problemas) != 1 or not av.problemas[0].startswith("ritmo") or av.caracteres_por_s <= alvo:
        return None
    fator = alvo / av.caracteres_por_s
    if fator < 0.88:
        return None
    y = tratar_fala(mudar_ritmo(y, sr, fator), sr)
    return y, avaliar_fala(y, sr, texto, idioma)


RITMOS = {"lento": 14.8, "natural": 16.1, "rapido": 18.0}  # letras por segundo. Natural é o do Flame V2.2
TOLERANCIA_RITMO = 0.025


def sintetizar_fala(motor, texto: str, idioma: str, velocidade: float, semente_cena: int,
                    cache: Cache, tentativas: int = 3, ritmo=None, esticar: bool = False,
                    *, preservar_final: bool = True) -> Fala:
    """Gera a fala; se o controle de qualidade achar defeito, tenta outras sementes e fica com a melhor.

    Com ``ritmo``, grava até ``tentativas`` tomadas e fica com a de velocidade mais próxima. O Pocket TTS
    não tem controle de velocidade, mas a mesma frase varia perto de 10% de uma semente para outra.
    """
    alvo = RITMOS.get(ritmo, ritmo)
    melhor = None
    dito = motor.leitura(texto) if hasattr(motor, "leitura") else texto  # som trocado também refaz o cache
    if not getattr(motor, "usa_semente", True):
        tentativas = 1  # o motor devolveria o mesmo áudio
    for t in range(tentativas):
        semente = semente_cena + t * 7919  # tentativas seguintes da mesma cena
        extra = [v] if (v := getattr(motor, "variacao", "")) else []
        chave = Cache.chave(motor.id_modelo, dito, round(velocidade, 3), semente, *extra)
        r = cache.ler(chave)
        if r is None:
            r = motor.sintetizar(dito, velocidade, semente)
            cache.gravar(chave, *r)
        y, sr = r
        y = tratar_fala(y, sr, preservar_final=preservar_final)
        av = avaliar_fala(y, sr, texto, idioma)
        lenta = desacelerar(y, sr, texto, idioma, av) if esticar and not alvo else None
        if lenta is not None:
            y, av = lenta
        f = Fala(y, sr, semente, t + 1, av.problemas, av.caracteres_por_s)
        erro = abs(f.caracteres_por_s / alvo - 1) if alvo else 0.0
        if av.ok and erro <= TOLERANCIA_RITMO:
            return f
        nota = len(f.problemas), erro
        if melhor is None or nota < melhor_nota:
            melhor, melhor_nota = f, nota
    return melhor


def _reamostrar(y: np.ndarray, de: int, para: int) -> np.ndarray:
    if de == para:
        return y
    n = int(round(len(y) * para / de))
    return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)


def envelope_boca(trilha: np.ndarray, sr: int, fps: int, quadros: int) -> list[float]:
    """Abertura da boca por quadro (0 a 1), com ataque rápido e soltura suave."""
    env = np.zeros(quadros)
    for q in range(quadros):
        bloco = trilha[q * sr // fps:(q + 1) * sr // fps]
        env[q] = np.sqrt(np.mean(bloco ** 2)) if len(bloco) else 0.0
    ref = np.percentile(env[env > 0], 95) if np.any(env > 0) else 1.0
    env = np.clip(env / max(ref, 1e-9), 0, 1)
    env[env < 0.08] = 0
    suave, atual = np.zeros_like(env), 0.0
    # Mesma soltura em segundos para qualquer taxa de vídeo.
    retencao = 0.55 ** (30 / fps)
    for q, v in enumerate(env):
        atual = v if v > atual else atual * retencao + v * (1 - retencao)
        suave[q] = atual
    return [round(float(v), 3) for v in suave]


def _srt_tempo(s: float) -> str:
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    seg, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{seg:02d},{ms:03d}"


def gerar_srt(cenas: list[dict]) -> str:
    blocos = []
    for n, c in enumerate(cenas, 1):
        texto = "\n".join(p.strip() for p in c["legenda"].split("|"))
        fim = max(c["voz_fim_s"], c["fim_s"] - 0.05)
        blocos.append(f"{n}\n{_srt_tempo(c['voz_inicio_s'])} --> {_srt_tempo(fim)}\n{texto}\n")
    return "\n".join(blocos)


@dataclass
class PlanoDeVoz:
    velocidade: float
    cenas: list[dict]
    audio: list[np.ndarray]
    trechos: list[Trecho]
    quadros: int
    sr: int
    medida: dict | None

    def distancia(self, ritmo: RitmoNarrativo) -> float:
        return abs(self.medida["ppm_medido"] - ritmo.meta)


def gerar_voz(ep: dict, idioma: str, motor, pasta_saida: str | Path,
              pasta_cache: str | Path | None = None, tentativas: int = 3,
              log=print, *, fps_video: int | None = None) -> dict:
    """Gera voz.wav, timeline.json, legendas.srt e qc.json do episódio num idioma."""
    if ep.get("visual") == "scarlett":
        return _gerar_scarlett(ep, idioma, motor, pasta_saida, pasta_cache, tentativas, log)
    erros = validar_episodio(ep, idioma)
    if erros:
        raise ErroEpisodio("Corrija o episódio antes de gerar a voz:\n- " + "\n- ".join(erros))
    cfg = ep["idiomas"][idioma]
    fps = int(ep.get("fps", 30))
    # Preserve a grade de cortes do roteiro e subdivida só os quadros de vídeo.
    if fps_video is None:
        fps_video = fps
    if not isinstance(fps_video, int) or fps <= 0 or fps_video <= 0 or fps_video % fps:
        raise ValueError("A taxa de vídeo deve ser múltipla da taxa do roteiro")
    fator = fps_video // fps
    limite = float(ep.get("duracao_max_s", 60))
    dic = (ep.get("dicionario_pronuncia") or {}).get(idioma)
    nomes = (ep.get("nomes_foneticos") or {}).get(idioma)
    cache = Cache(pasta_cache)
    saida = Path(pasta_saida)
    saida.mkdir(parents=True, exist_ok=True)

    ritmo = RitmoNarrativo(idioma, cfg) if ep.get("versao") == 2 else None
    velocidade = float(cfg.get("velocidade", VELOCIDADE if ritmo else 1.0))
    original = None
    medida = None
    semente = int(cfg.get("semente", 75))
    falas_txt = [fala_da_cena(c, idioma, dic, nomes) for c in ep["cenas"]]
    atraso_q = round(ATRASO_VOZ_S * fps)

    while True:
        falas = [sintetizar_fala(motor, t, idioma, velocidade,
                                 semente_da_cena(semente, c["id"], int((c.get("tomada") or {}).get(idioma, 0))),
                                 cache, tentativas, preservar_final=False)
                 for c, t in zip(ep["cenas"], falas_txt)]
        sr = falas[0].sr
        falas_y = [_reamostrar(f.y, f.sr, sr) for f in falas]
        trechos = ritmo.planejar(ep["cenas"], falas_y, sr, fps) if ritmo else []
        cenas, cursor = [], 0
        for i, (c, f, y) in enumerate(zip(ep["cenas"], falas, falas_y)):
            detalhes = {}
            if ritmo:
                trecho = trechos[i]
                inicio_voz_s = trecho.inicio_voz / sr
                fim_voz_s = trecho.fim_voz / sr
                fim_q = trecho.quadro_fim
                detalhes = dict(tipo_pausa=trecho.tipo, pausa_alvo_s=trecho.alvo,
                                pausa_medida_s=round(trecho.intervalo, 4))
            else:
                ultima = i == len(falas) - 1
                pausa = float(c.get("pausa_s", pausa_apos(c["texto"][idioma], ultima)))
                inicio_voz_s = (cursor + atraso_q) / fps
                fim_voz_s = inicio_voz_s + len(y) / sr
                fim_q = max(math.ceil((fim_voz_s + pausa) * fps), cursor + math.ceil(CENA_MINIMA_S * fps))
            cenas.append(dict(
                id=c["id"], quadro_inicio=cursor, quadro_fim=fim_q,
                inicio_s=round(cursor / fps, 4), fim_s=round(fim_q / fps, 4),
                voz_inicio_s=round(inicio_voz_s, 4), voz_fim_s=round(fim_voz_s, 4),
                legenda=c["texto"][idioma], fala=falas_txt[i], semente=f.semente,
                tomada=int((c.get("tomada") or {}).get(idioma, 0)),
                tentativa=f.tentativa, letras_por_s=round(f.caracteres_por_s, 1),
                problemas=f.problemas, **detalhes,
            ))
            cursor = fim_q
        # Quadros sem fala depois da última cena (convite de inscrição), dentro do limite.
        fim_da_historia_s = cursor / fps
        cursor += round(float(ep.get("encerramento_s", 0)) * fps)
        total_s = cursor / fps
        if ritmo:
            medida = ritmo.medir(falas_txt, fim_da_historia_s)  # o convite não tem fala
        plano = PlanoDeVoz(velocidade, cenas, falas_y, trechos, cursor, sr, medida)
        if original is not None:
            # Preserva a primeira síntese quando a alternativa não melhora o resultado.
            if (total_s > limite or any(f.problemas for f in falas)
                    or plano.distancia(ritmo) >= original.distancia(ritmo)):
                plano = original
            break
        if total_s <= limite:
            if ritmo and not any(f.problemas for f in falas):
                nova = ritmo.sugerir_velocidade(medida, trechos, sr, velocidade, VELOCIDADE_MAXIMA)
                if nova != velocidade:
                    original = plano
                    velocidade = nova
                    continue
            break
        if velocidade + PASSO_VELOCIDADE > VELOCIDADE_MAXIMA + 1e-9:
            longas = sorted(cenas, key=lambda c: c["voz_fim_s"] - c["voz_inicio_s"], reverse=True)[:4]
            raise ErroEpisodio(
                f"O episódio dá {total_s:.1f} s mesmo com a voz a {velocidade:.2f}× (limite {limite:.0f} s). "
                f"Encurte {total_s - limite:.1f} s de texto; as falas mais longas são: "
                + "; ".join(f"{c['id']} ({c['voz_fim_s'] - c['voz_inicio_s']:.1f} s)" for c in longas)
            )
        velocidade = round(velocidade + PASSO_VELOCIDADE, 3)
        log(f"[voz] {total_s:.1f} s passa de {limite:.0f} s; tentando velocidade {velocidade:.2f}")

    quadros, sr, velocidade = plano.quadros, plano.sr, plano.velocidade
    cenas, trechos, medida = plano.cenas, plano.trechos, plano.medida
    trilha = np.zeros(quadros * sr // fps, np.float32)
    for i, (c, y) in enumerate(zip(cenas, plano.audio)):
        pos = trechos[i].posicao if ritmo else (c["quadro_inicio"] + atraso_q) * sr // fps
        trilha[pos:pos + len(y)] += y
    gravar_wav(str(saida / "voz.wav"), trilha, sr)

    quadros_video = quadros * fator
    for cena in cenas:
        cena["quadro_inicio"] *= fator
        cena["quadro_fim"] *= fator
    timeline = dict(
        episodio=ep.get("id"), idioma=idioma, fps=fps_video, quadros=quadros_video,
        duracao_s=round(quadros / fps, 3), taxa_amostragem=sr, velocidade=velocidade,
        quadro_encerramento=cenas[-1]["quadro_fim"], motor=motor.id_modelo, cenas=cenas,
        boca=envelope_boca(trilha, sr, fps_video, quadros_video),
    )
    if ritmo:
        intervalos = [t.intervalo for t in trechos[:-1]]
        medida.update(atraso_inicial_s=cenas[0]["voz_inicio_s"],
                      pausa_media_s=round(sum(intervalos) / len(intervalos), 4) if intervalos else None,
                      ajuste_solicitado=ritmo.ajustar, velocidade_final=velocidade)
        timeline["ritmo"] = medida
    (saida / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    (saida / "legendas.srt").write_text(gerar_srt(cenas), encoding="utf-8")

    pausas = [b["voz_inicio_s"] - a["voz_fim_s"] for a, b in zip(cenas, cenas[1:])]
    qc = dict(
        duracao_s=timeline["duracao_s"], limite_s=limite, velocidade=velocidade,
        maior_pausa_s=round(max(pausas, default=0), 3),
        cenas_com_problema=[{"id": c["id"], "problemas": c["problemas"]} for c in cenas if c["problemas"]],
        regeradas=[{"id": c["id"], "tentativas": c["tentativa"]} for c in cenas if c["tentativa"] > 1],
    )
    qc["aprovado"] = not qc["cenas_com_problema"]
    if ritmo:
        qc["ritmo"] = medida
        qc["maior_pausa_s"] = round(max((t.intervalo for t in trechos[:-1]), default=0), 4)
        qc["aprovado"] = qc["aprovado"] and qc["maior_pausa_s"] <= 0.8
    (saida / "qc.json").write_text(json.dumps(qc, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"[voz] {idioma}: {len(cenas)} cenas, {timeline['duracao_s']:.2f} s, velocidade {velocidade:.2f}, "
        f"maior pausa {qc['maior_pausa_s']:.2f} s, {'aprovado' if qc['aprovado'] else 'COM PROBLEMAS'}")
    return timeline


def cena_no_quadro(timeline: dict, quadro: int) -> tuple[int, float]:
    """Para o gatos.py: índice da cena e progresso 0–1 dentro dela (substitui f//100 e f%100/100)."""
    for i, c in enumerate(timeline["cenas"]):
        if quadro < c["quadro_fim"]:
            return i, (quadro - c["quadro_inicio"]) / max(1, c["quadro_fim"] - c["quadro_inicio"])
    return len(timeline["cenas"]) - 1, 1.0


def _gerar_scarlett(ep: dict, idioma: str, motor, pasta_saida: str | Path,
              pasta_cache: str | Path | None = None, tentativas: int = 3,
              log=print) -> dict:
    """Gera voz.wav, timeline.json, legendas.srt e qc.json do episódio num idioma."""
    erros = validar_episodio(ep, idioma)
    if erros:
        raise ErroEpisodio("Corrija o episódio antes de gerar a voz:\n- " + "\n- ".join(erros))
    cfg = ep["idiomas"][idioma]
    fps = int(ep.get("fps", 30))
    limite = float(ep.get("duracao_max_s", 60))
    dic = (ep.get("dicionario_pronuncia") or {}).get(idioma)
    nomes = (ep.get("nomes_foneticos") or {}).get(idioma)
    cache = Cache(pasta_cache)
    saida = Path(pasta_saida)
    saida.mkdir(parents=True, exist_ok=True)

    velocidade = float(cfg.get("velocidade", 1.0))
    semente = int(cfg.get("semente", 75))
    falas_txt = [fala_da_cena(c, idioma, dic, nomes) for c in ep["cenas"]]
    atraso_q = round(ATRASO_VOZ_S * fps)
    puro = cfg.get("tratamento") == "puro"
    pausas = RitmoNarrativo(idioma, cfg)
    if hasattr(motor, "configurar"):
        motor.configurar(cfg.get("temperatura"), cfg.get("passos"))
    ritmos = [None if r == "livre" else r for r in (c.get("ritmo") or cfg.get("ritmo") for c in ep["cenas"])]
    if any(ritmos) and not getattr(motor, "varia_ritmo", True):
        ritmos = [None] * len(ritmos)
        log(f"[voz] {idioma}: a velocidade deste motor não muda com a semente, então o ritmo não se aplica")

    direcao_pt = idioma == "pt" and "portuguese_24l" in getattr(motor, "id_modelo", "")
    if direcao_pt:
        from .entonacao import aviso_pergunta, direcao, selecionar
        falas_txt = [t.rstrip("!.")+"." if direcao(c)=="explicacao" else t
                     for c,t in zip(ep["cenas"],falas_txt)]

    def interpretar(c, t, r):
        def gerar(tomada):
            fixada = idioma in c.get("tomada", {})
            n = 1 if fixada else (int(cfg.get("candidatas", 8)) if r else tentativas)
            f = sintetizar_fala(motor, t, idioma, velocidade, semente_da_cena(semente, c["id"], int(tomada)),
                                cache, n, r, not puro)
            f.indice_tomada = int(tomada)
            return f
        if direcao_pt and direcao(c)!="natural":
            # A escolha prioriza a intenção. Não repetir o seletor de ritmo em cada tomada.
            r=None
            return selecionar(c,gerar,int(cfg.get("candidatas",8)))
        return gerar((c.get("tomada") or {}).get(idioma,0))
    while True:
        falas = [interpretar(c,t,r) for c,t,r in zip(ep["cenas"],falas_txt,ritmos)]
        if direcao_pt:
            for c, f in zip(ep["cenas"], falas):
                if aviso := aviso_pergunta(c, f):
                    log(f"[voz] {c['id']}: {aviso}")
        sr = falas[0].sr
        sons = [fim_do_som(f.y, f.sr) for f in falas]  # a cauda da voz se apaga dentro da pausa
        falas_y = [reamostrar(f.y, f.sr, sr) if puro else nivelar(espalhar_picos(reamostrar(f.y, f.sr, sr), sr), sr) for f in falas]
        cenas, cursor = [], 0
        for i, (c, f, y) in enumerate(zip(ep["cenas"], falas, falas_y)):
            ultima = i == len(falas) - 1
            if idioma in c.get("pausa_apos", {}):
                # pausa_apos mede até a próxima voz, pausa_s até o corte visual.
                pausa = max(0, pausas.pausa(c, ultima)[1] - atraso_q / fps)
            else:
                pausa = float(c.get("pausa_s") or pausa_apos(c["texto"][idioma], ultima))
            voz_ini_q = cursor + atraso_q
            fim_voz_s = voz_ini_q / fps + sons[i]
            fim_q = max(math.ceil((fim_voz_s + pausa) * fps), cursor + math.ceil(CENA_MINIMA_S * fps))
            cenas.append(dict(
                id=c["id"], quadro_inicio=cursor, quadro_fim=fim_q,
                inicio_s=round(cursor / fps, 4), fim_s=round(fim_q / fps, 4),
                voz_inicio_s=round(voz_ini_q / fps, 4), voz_fim_s=round(fim_voz_s, 4),
                legenda=c["texto"][idioma], fala=falas_txt[i], semente=f.semente,
                tomada=f.indice_tomada,
                tentativa=f.tentativa, letras_por_s=round(f.caracteres_por_s, 1),
                problemas=f.problemas,
            ))
            cursor = fim_q
        # Quadros sem fala depois da última cena (convite de inscrição), dentro do limite.
        encerramento = cursor
        cursor += round(float(ep.get("encerramento_s", 0)) * fps)
        total_s = cursor / fps
        if total_s <= limite:
            break
        if puro or velocidade + PASSO_VELOCIDADE > VELOCIDADE_MAXIMA + 1e-9:
            longas = sorted(cenas, key=lambda c: c["voz_fim_s"] - c["voz_inicio_s"], reverse=True)[:4]
            raise ErroEpisodio(
                f"O episódio dá {total_s:.1f} s mesmo com a voz a {velocidade:.2f}× (limite {limite:.0f} s). "
                f"Encurte {total_s - limite:.1f} s de texto; as falas mais longas são: "
                + "; ".join(f"{c['id']} ({c['voz_fim_s'] - c['voz_inicio_s']:.1f} s)" for c in longas)
            )
        velocidade = round(velocidade + PASSO_VELOCIDADE, 3)
        log(f"[voz] {total_s:.1f} s passa de {limite:.0f} s; tentando velocidade {velocidade:.2f}")

    quadros = cursor
    trilha = np.zeros(quadros * sr // fps + sr // fps, np.float32)
    for c, y in zip(cenas, falas_y):
        pos = c["quadro_inicio"] * sr // fps + atraso_q * sr // fps  # posição exata, sem arredondar segundos
        trilha[pos:pos + len(y)] += y
    trilha = trilha[: quadros * sr // fps]
    gravar_wav(str(saida / "voz.wav"), trilha, sr)

    timeline = dict(
        episodio=ep.get("id"), idioma=idioma, fps=fps, quadros=quadros,
        duracao_s=round(quadros / fps, 3), taxa_amostragem=sr, velocidade=velocidade,
        quadro_encerramento=encerramento, motor=motor.id_modelo,
        tratamento="puro" if puro else "nivelado", cenas=cenas, boca=envelope_boca(trilha, sr, fps, quadros),
    )
    (saida / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    (saida / "legendas.srt").write_text(gerar_srt(cenas), encoding="utf-8")

    pausas = [b["voz_inicio_s"] - a["voz_fim_s"] for a, b in zip(cenas, cenas[1:])]
    qc = dict(
        duracao_s=timeline["duracao_s"], limite_s=limite, velocidade=velocidade,
        maior_pausa_s=round(max(pausas, default=0), 3),
        cenas_com_problema=[{"id": c["id"], "problemas": c["problemas"]} for c in cenas if c["problemas"]],
        regeradas=[{"id": c["id"], "tentativas": c["tentativa"]} for c in cenas if c["tentativa"] > 1],
    )
    qc["aprovado"] = not qc["cenas_com_problema"]
    (saida / "qc.json").write_text(json.dumps(qc, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"[voz] {idioma}: {len(cenas)} cenas, {timeline['duracao_s']:.2f} s, velocidade {velocidade:.2f}, "
        f"maior pausa {qc['maior_pausa_s']:.2f} s, {'aprovado' if qc['aprovado'] else 'COM PROBLEMAS'}")
    return timeline
