"""Rotina diária: atualiza as métricas e diz o que falta fazer.

Só lê o YouTube. Enviar, agendar e aprovar continuam sendo decisões do dono no painel.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

from filelock import FileLock, Timeout

from .envio import FUSO, Envios
from .episodio import CANAIS
from .fila import RAIZ
from .youtube import Canal, _episodios, _gravar, _ler, limpar_vencidas, pasta_credenciais

NOVA_S = 20 * 3600  # coleta mais nova que isso ainda serve para o dia
TAREFA = "Estudio - rotina do YouTube"


# Execução


def arq_estado(base):
    return Path(base) / "youtube" / "rotina.json"


def atualizar(fila, lang, http=None):
    """Coleta um canal e guarda se deu certo. Guarda só a situação, sem números do YouTube."""
    estado = _ler(arq_estado(fila.base)) or {}
    try:
        Canal(lang, fila.base, http).coletar()
        estado[lang] = dict(em=time.time(), erro=None)
    except Exception as e:
        estado[lang] = dict(em=time.time(), erro=str(e) if isinstance(e, ValueError) else type(e).__name__)
        raise
    finally:
        _gravar(arq_estado(fila.base), estado)


def executar(fila, http=None, so_velhas=False):
    """Uma passada. Um canal com erro não impede o outro. Devolve uma linha por ação."""
    try:
        with FileLock(str(fila.base / "rotina.lock"), timeout=0):
            return _executar(fila, http, so_velhas)
    except Timeout:
        return ["A rotina já está em andamento"]


def _executar(fila, http, so_velhas):
    limpar_vencidas(fila.base)
    feito, envios = [], Envios(fila, http)
    for lang, nome in CANAIS.items():
        canal = Canal(lang, fila.base, http)
        if not canal.arq_token.exists():
            feito.append(f"{nome}: não conectado")
            continue
        c = _ler(canal.arq_coleta)
        if so_velhas and c and time.time() - c["em"] < NOVA_S:
            feito.append(f"{nome}: métricas já atualizadas hoje")
            continue
        try:
            atualizar(fila, lang, http)
            feito.append(f"{nome}: métricas atualizadas")
        except Exception as e:
            feito.append(f"{nome}: {e if isinstance(e, ValueError) else type(e).__name__}")
    for e in envios.agenda():
        # O vídeo já está no canal: aqui só se lê de volta. Envio parado espera o dono.
        if e["estado"] == "conferir" and e["video"]:
            try:
                envios.enviar(e["episodio"], e["lang"], legenda=False)
                feito.append(f"{e['canal']}: {e['episodio']} conferido")
            except Exception as x:
                feito.append(f"{e['canal']}: {x if isinstance(x, ValueError) else type(x).__name__}")
    return feito


def manter_atualizado(fila, espera_s=3600):
    """Enquanto o painel está aberto, renova as coletas velhas. Cobre quem não ligou a tarefa diária."""
    def repetir():
        while True:
            try:
                executar(fila, so_velhas=True)
            except Exception as e:
                print(f"Rotina do YouTube: {type(e).__name__}", file=sys.stderr)
            time.sleep(espera_s)

    threading.Thread(target=repetir, daemon=True).start()


# O que fazer hoje


def tarefas(fila, agora=None):
    """Pendências em ordem de urgência, com os dados que já estão neste computador."""
    agora = agora or datetime.now(timezone.utc)
    urgente, fazer, planejar = [], [], []
    with fila.db() as db:
        itens = [dict(r) for r in db.execute("SELECT id,roteiro,estado,modo,erro,aprovacoes FROM fila ORDER BY atualizado")]
    agenda = {(e["episodio"], e["lang"]): e for e in Envios(fila).itens()}
    situacao = _ler(arq_estado(fila.base)) or {}

    for r in itens:
        if r["estado"] == "erro":
            urgente.append(f"{r['id']}: a produção falhou. Veja o motivo no episódio.")
        elif r["estado"] == "reprovado":
            fazer.append(f"{r['id']}: o controle de qualidade reprovou. Regrave ou revise.")
        elif r["estado"] == "revisao" and r["modo"] != "teste" and _real(r):
            faltam = [CANAIS[i] for i in CANAIS if i not in json.loads(r["aprovacoes"])]
            fazer.append(f"{r['id']}: assista e aprove ({' e '.join(faltam)}).")

    for lang, nome in CANAIS.items():
        canal, envio = Canal(lang, fila.base), Canal(lang, fila.base, envio=True)
        c = _ler(canal.arq_coleta)
        videos = c["videos"] if c else {}
        if not canal.arq_token.exists():
            planejar.append(f"{nome}: conecte o canal para ver as métricas (docs/integracao-youtube.md).")
        elif situacao.get(lang, {}).get("erro"):
            urgente.append(f"{nome}: a última coleta falhou. {situacao[lang]['erro']}")
        marcados = {}
        for (ep, i), e in agenda.items():
            if i != lang:
                continue
            if e["estado"] == "enviado" and not e["legenda"]:
                fazer.append(f"{nome}: falta a legenda de {ep}. Use Retomar envio.")
            if e["estado"] in ("erro", "conferir"):
                urgente.append(f"{nome}: o envio de {ep} parou. {e['erro']}")
            if e["publicar"]:
                quando = datetime.fromisoformat(e["publicar"])
                if e["estado"] == "enviado":
                    marcados[e["video"]] = quando
                visto = videos.get(e["video"])
                if visto and quando.timestamp() < c["em"] - 3600 and visto["privacidade"] != "public":
                    urgente.append(f"{nome}: {ep} devia estar público e não está. Abra o Studio.")
        # A coleta conhece também o que foi agendado ou remarcado direto no Studio.
        for i, v in videos.items():
            if v.get("agendado"):
                marcados[i] = datetime.fromisoformat(v["agendado"])
        prontos = [r["id"] for r in itens if lang in json.loads(r["aprovacoes"]) and (r["id"], lang) not in agenda]
        ligados = {e["id"] for e in _episodios(fila, lang, videos).values()} if videos else set()
        prontos = [i for i in prontos if i not in ligados]
        if prontos:
            fazer.append(f"{nome}: aprovado e ainda não enviado: {', '.join(prontos)}.")
        if not c and not envio.arq_token.exists():
            continue
        hoje = agora.astimezone(FUSO).date()
        cheios = {t.astimezone(FUSO).date() for t in marcados.values()}
        livres = [d for d in (hoje + timedelta(days=k) for k in range(1, 8)) if d not in cheios]
        if livres:
            estoque = sum(1 for r in itens if _real(r) and (r["id"], lang) not in agenda and r["id"] not in ligados)
            faltam = len(livres) - estoque
            texto = f"{nome}: {len(livres)} dos próximos 7 dias sem vídeo agendado ({', '.join(f'{d:%d/%m}' for d in livres)}). "
            texto += f"Episódios em preparo: {estoque}."
            if faltam > 0:
                texto += f" Para publicar todo dia, faltam {faltam} roteiro(s)."
            planejar.append(texto)
    return [dict(tipo=t, texto=x) for t, lista in (("urgente", urgente), ("fazer", fazer), ("planejar", planejar)) for x in lista]


def _real(r):
    try:
        return json.loads(r["roteiro"]).get("genero") == "real"
    except ValueError:
        return False


# Agendador do Windows


def xml_tarefa(hora, base):
    """Todo dia na hora marcada; se o PC estava desligado, roda quando ele ligar."""
    python = Path(sys.executable)
    janela = python.with_name("pythonw.exe")  # sem abrir janela preta
    argumentos = subprocess.list2cmdline(
        ["-m", "estudio", "youtube", "rotina", "--dados", str(base), "--credenciais", str(pasta_credenciais().resolve())])
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Atualiza as métricas do GatoDrama e do KittyDrama. Só leitura.</Description></RegistrationInfo>
  <Triggers><CalendarTrigger>
    <StartBoundary>2026-01-01T{hora}:00</StartBoundary><Enabled>true</Enabled>
    <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
  </CalendarTrigger></Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT30M</ExecutionTimeLimit>
  </Settings>
  <Actions Context="Author"><Exec>
    <Command>{escape(str(janela if janela.is_file() else python))}</Command>
    <Arguments>{escape(argumentos)}</Arguments>
    <WorkingDirectory>{escape(str(RAIZ))}</WorkingDirectory>
  </Exec></Actions>
</Task>
"""


def automatizar(fila, hora="09:10", desligar=False, rodar=subprocess.run, windows=os.name == "nt"):
    """Cria ou remove a tarefa diária no Agendador do Windows, só para este usuário."""
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", hora):
        raise ValueError("Hora: use o formato 09:10")
    if not windows:
        raise ValueError("Só no Windows. Em outro sistema, agende: python -m estudio youtube rotina")
    if desligar:
        r = rodar(["schtasks", "/Delete", "/TN", TAREFA, "/F"], capture_output=True, text=True, errors="replace")
    else:
        with tempfile.TemporaryDirectory() as pasta:
            arq = Path(pasta) / "tarefa.xml"
            arq.write_text(xml_tarefa(hora, fila.base), encoding="utf-16")
            r = rodar(["schtasks", "/Create", "/TN", TAREFA, "/XML", str(arq), "/F"],
                      capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise ValueError(f"O Agendador do Windows recusou: {(r.stderr or r.stdout or '').strip()}")
