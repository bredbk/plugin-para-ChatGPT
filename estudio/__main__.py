import argparse
import json
import os
import sys
from pathlib import Path

from .episodio import Episodio
from .fila import Fila
from .narracao import aviso_tomada


def digitou(palavra):
    return input(f"Digite {palavra} para enviar ao YouTube como privado: ").strip() == palavra


def agendar(fila, a):
    """Atalho: público, título, descrição e tags saem da ficha do vídeo aprovado."""
    from .envio import Envios, mostrar
    from .youtube import _ler

    envios = Envios(fila)
    dados = _ler(envios._aprovado(a.id, a.lang)[1] / "ficha.json").get("publicacao") or {}
    if dados.get("infantil") is None:
        raise ValueError('Decida o público no roteiro: "publicacao": {"infantil": false} ou true')
    pedido = (a.id, a.lang, dados["infantil"], a.quando, None, bool(dados.get("sintetico")))
    print(mostrar(envios.preparar(*pedido, gravar=False)))
    if a.conferir:
        return print("\nSó conferência. Nada foi enviado.")
    if not digitou("AGENDAR"):
        return print("Cancelado. Nada foi enviado.")
    envios.preparar(*pedido)
    r = envios.enviar(a.id, a.lang)
    print(f"Agendado: https://studio.youtube.com/video/{r['video']}/edit")
    if r["erro"]:
        print("Aviso:", r["erro"])


def comando_envio(a, fila):
    from .envio import Envios, mostrar

    envios = Envios(fila)
    if a.yt == "agenda":
        for r in envios.agenda():
            print(f"{r['canal']} · {r['episodio']} · {r['estado']} · {r['publicar'] or 'sem agendamento'} · {r['video'] or '-'}")
            if r["erro"]:
                print("  " + r["erro"])
        return
    if a.yt == "cancelar":
        envios.cancelar(a.episodio, a.lang, a.conferi_no_studio)
        return print("Envio cancelado")
    if a.yt == "enviar":
        r = envios.preparar(
            a.episodio, a.lang, a.infantil == "sim", a.publicar,
            a.descricao.read_text(encoding="utf-8-sig") if a.descricao else None, a.sintetico, gravar=False,
        )
        print(mostrar(r))
        if not a.confirmar:
            return print("\nNada foi enviado. Confira e repita com --confirmar.")
        if not digitou("ENVIAR"):
            return print("Cancelado. Nada foi enviado.")
        envios.preparar(
            a.episodio, a.lang, a.infantil == "sim", a.publicar,
            a.descricao.read_text(encoding="utf-8-sig") if a.descricao else None, a.sintetico,
        )
    r = envios.enviar(a.episodio, a.lang)
    print(f"\nEnviado como privado e conferido: https://studio.youtube.com/video/{r['video']}/edit")
    print("Publicação:", r["publicar"] or "sem agendamento")
    if r["erro"]:
        print("Aviso:", r["erro"])


def comando_youtube(a, fila):
    from . import youtube

    if a.yt == "rotina":
        from . import rotina

        return print("\n".join(rotina.executar(fila)))
    if a.yt == "hoje":
        from .rotina import tarefas

        return print("\n".join(f"[{t['tipo']}] {t['texto']}" for t in tarefas(fila)) or "Nada pendente")
    if a.yt == "automatizar":
        from .rotina import automatizar

        automatizar(fila, a.hora, a.desligar)
        return print("Rotina diária desligada" if a.desligar else f"Rotina diária ligada, às {a.hora}")
    if a.yt == "vincular":
        youtube.vincular(fila, a.lang, a.episodio, a.video)
        return print(f"{a.video} ligado a {a.episodio}")
    if a.yt in ("agenda", "enviar", "retomar", "cancelar"):
        return comando_envio(a, fila)
    canal = youtube.Canal(a.lang, fila.base, envio=getattr(a, "envio", False))
    if a.yt == "conectar":
        canal.conectar(a.cliente)
        return print(f"{canal.nome} conectado, " + ("para envio" if a.envio else "só para leitura"))
    if a.yt == "coletar":
        c = canal.coletar(a.dias)
        return print(f"{canal.nome}: {len(c['videos'])} vídeos, de {c['inicio']} a {c['fim']}")
    if a.yt == "relatorio":
        return print(youtube.relatorio(canal, fila))
    if canal.apagar():
        return print(f"{canal.nome}: acesso retirado e coleta apagada. Nada mudou no YouTube.")
    print(f"{canal.nome}: dados locais apagados. Retire o acesso também em https://myaccount.google.com/permissions")


def previa(a):
    """Um idioma só, para o dono avaliar. Não passa pela fila, não aprova e não envia nada."""
    from .producao import QUATRO_K, produzir

    ep = Episodio.model_validate_json(a.arquivo.read_bytes())
    for aviso in ep.avisos():
        print("Aviso:", aviso, file=sys.stderr)
    if a.quatro_k and ep.visual != "scarlett":
        raise ValueError("O 4K só vale para o visual scarlett")
    if a.modo != "teste" and ep.genero == "real" and len(ep.dominios()) < 2:
        raise ValueError("História real sem fontes de dois domínios: só a prévia em modo teste")
    base = Fila().base
    pasta = a.pasta or base / "previas" / ep.id
    video = pasta / a.lang / "final.mp4"
    if video.exists():
        raise ValueError(f"Já existe um vídeo em {video}. Escolha outra pasta com --pasta")
    ficha = produzir(ep, pasta, a.modo, cache=base / "cache", idiomas=[a.lang],
                     **(dict(zip(("largura", "fator"), QUATRO_K)) if a.quatro_k else {}))[a.lang]
    for c in json.loads((pasta / a.lang / "timeline.json").read_text(encoding="utf8"))["cenas"]:
        print(f"{c['id']:<16}{c['letras_por_s']:>5} letras/s  leitura {c['tentativa']}  {'; '.join(c['problemas'])}")
    qc = ficha["qc"]
    print("Controle técnico:", "aprovado" if qc["aprovado"] else "CONFIRA", f"{qc['lufs']} LUFS")
    print(video)
    if a.lang == "pt" and a.modo == "local" and qc["aprovado"]:
        from .painel_local import SAIDAS, atualizar
        destino = video.parent.resolve()
        # Não indexar testes, a fila, ou projetos externos ao acervo do canal.
        if destino.parent.parent.parent == SAIDAS and destino.parent.name.startswith("V"):
            try:
                print("Painel local:", atualizar(destino))
            except (OSError, ValueError, KeyError) as erro:
                print("Vídeo preservado. Confira o painel local:", erro, file=sys.stderr)


def quatro_k(a):
    """Vídeo pronto refeito em 4K, com o mesmo áudio."""
    from .producao import refazer_em_4k

    ep = Episodio.model_validate_json(a.arquivo.read_bytes())
    qc = refazer_em_4k(ep, a.origem, a.pasta)["qc"]
    print("Controle técnico:", "aprovado" if qc["aprovado"] else "CONFIRA", "x".join(map(str, qc["formato"])))
    print(a.pasta / "final.mp4")


def main():
    p = argparse.ArgumentParser(prog="python -m estudio")
    sub = p.add_subparsers(dest="acao", required=True)
    for acao in ("validar", "importar", "revisar", "produzir"):
        s = sub.add_parser(acao)
        s.add_argument(
            "arquivo",
            type=Path,
            help="JSON do episódio, ou o ID cadastrado" if acao == "produzir" else None,
        )
        if acao == "produzir":
            s.add_argument(
                "--modo", choices=["teste", "local", "pocket"], default="teste"
            )
    r = sub.add_parser("previa", help="vídeo de um idioma só, para avaliar, sem passar pela fila")
    r.add_argument("arquivo", type=Path)
    r.add_argument("--lang", choices=["pt", "en"], default="pt")
    r.add_argument("--modo", choices=["teste", "local"], default="local")
    r.add_argument("--pasta", type=Path, help="padrão: previas/ID, na pasta de dados")
    r.add_argument("--4k", dest="quatro_k", action="store_true", help="imagem em 2160 x 3840, mais lenta")
    r = sub.add_parser("4k", help="refaz em 4K a imagem de um vídeo pronto, com o mesmo áudio")
    r.add_argument("arquivo", type=Path, help="JSON do episódio")
    r.add_argument("origem", type=Path, help="pasta do vídeo pronto, ex.: saidas/NOME/V1/pt")
    r.add_argument("--pasta", type=Path, required=True, help="pasta nova, ex.: saidas/NOME/V1-4K/pt")
    r = sub.add_parser("regravar", help="outra tomada da fala de uma cena")
    r.add_argument("id")
    r.add_argument("cena")
    r.add_argument("lang", choices=["pt", "en"])
    h = sub.add_parser("historico", help="versões substituídas de um episódio")
    h.add_argument("id")
    h = sub.add_parser("roteiro", help="JSON salvo de um episódio, para corrigir e usar em revisar")
    h.add_argument("id")
    v = sub.add_parser("baixar-vozes", help="baixa os modelos das fontes oficiais")
    v.add_argument("motores", nargs="*", metavar="motor",
                   help="supertonic, kokoro e/ou pocket (padrão: pocket)")
    y = sub.add_parser("youtube", help="métricas, envio privado e agenda dos canais").add_subparsers(dest="yt", required=True)
    for acao, ajuda in (
        ("conectar", "login no canal"), ("coletar", "busca as métricas"),
        ("relatorio", "relatório para planejar os próximos episódios"),
        ("vincular", "liga um vídeo publicado a um episódio"),
        ("apagar", "retira o acesso e apaga a coleta local"),
    ):
        s = y.add_parser(acao, help=ajuda)
        s.add_argument("lang", choices=["pt", "en"])
        if acao == "conectar":
            s.add_argument("cliente", type=Path, nargs="?", help="JSON do cliente OAuth, no primeiro login")
            s.add_argument("--envio", action="store_true", help="login separado, com permissão de enviar vídeos")
        if acao == "coletar":
            s.add_argument("--dias", type=int, default=28, choices=(7, 28, 90))
        if acao == "vincular":
            s.add_argument("episodio")
            s.add_argument("video", help="ID do vídeo no YouTube")
    s = y.add_parser("rotina", help="atualiza as métricas dos canais conectados")
    s.add_argument("--dados", type=Path, help=argparse.SUPPRESS)
    s.add_argument("--credenciais", type=Path, help=argparse.SUPPRESS)
    y.add_parser("hoje", help="o que falta fazer")
    s = y.add_parser("automatizar", help="roda a rotina todo dia pelo Agendador do Windows")
    s.add_argument("--hora", default="09:10", help="hora do computador (padrão: 09:10)")
    s.add_argument("--desligar", action="store_true")
    y.add_parser("agenda", help="envios preparados, agendados e com erro")
    for acao, ajuda in (
        ("enviar", "envia um vídeo aprovado como privado; sem --confirmar só mostra o resumo"),
        ("retomar", "continua um envio interrompido"),
        ("cancelar", "esquece um envio que não chegou ao YouTube"),
    ):
        s = y.add_parser(acao, help=ajuda)
        s.add_argument("lang", choices=["pt", "en"])
        s.add_argument("episodio")
        if acao == "enviar":
            s.add_argument("--infantil", choices=["sim", "nao"], required=True, help="feito para crianças?")
            s.add_argument("--sintetico", action="store_true", help="tem conteúdo realista alterado ou sintético")
            s.add_argument("--publicar", help='horário de Brasília, ex.: "2026-12-28 18:00"; vazio fica só privado')
            s.add_argument("--descricao", type=Path, help="arquivo de texto com a descrição")
            s.add_argument("--confirmar", action="store_true", help="envia de verdade")
        if acao == "cancelar":
            s.add_argument("--conferi-no-studio", action="store_true", help="confirmo que o vídeo não está no canal")
    for acao in ("schema", "painel", "status", "retomar", "mcp", "pedido", "verificar", "config-mcp"):
        sub.add_parser(acao)
    c = sub.add_parser("ritmo", help="grava várias tomadas de uma frase e mostra a velocidade de cada uma")
    c.add_argument("frase")
    c.add_argument("--lang", choices=["pt", "en"], default="pt")
    c.add_argument("--candidatas", type=int, default=8)
    c.add_argument("--semente", type=int, default=43)
    c.add_argument("--temperatura", type=float)
    c.add_argument("--passos", type=int)
    c.add_argument("--pasta", type=Path, help="onde gravar os WAV (padrão: ritmo, na pasta de dados)")
    c = sub.add_parser("conectar", help="login do Google para enviar a um canal")
    c.add_argument("lang", choices=["pt", "en"])
    c.add_argument("cliente", type=Path, nargs="?", help="JSON do cliente OAuth, no primeiro login")
    c = sub.add_parser("agendar", help="mostra e, com a sua confirmação, envia ao YouTube como privado e agendado")
    c.add_argument("id")
    c.add_argument("lang", choices=["pt", "en"])
    c.add_argument("quando", help='data no horário de Brasília, ex.: "2026-12-24 18:00"')
    c.add_argument("--conferir", action="store_true", help="só mostra, sem enviar")
    c = sub.add_parser("descartar-envio", help="esquece um envio que não terminou")
    c.add_argument("id")
    c.add_argument("lang", choices=["pt", "en"])
    c = sub.add_parser("licenca", help="registra a licença confirmada da voz de um episódio produzido")
    c.add_argument("id")
    c.add_argument("lang", choices=["pt", "en"])
    c.add_argument("licenca", help="nome da licença e link de onde foi confirmada")
    c.add_argument("--credito", default="", help="crédito exigido, vai para a descrição")
    a = p.parse_args()
    if a.acao == "ritmo":
        from .narracao import narrador
        from .voz.comparar import comparar

        try:
            pasta = a.pasta or Fila().base / "ritmo"
            return comparar(narrador("local", a.lang), a.frase, a.lang, pasta, a.candidatas, a.semente,
                            a.temperatura, a.passos)
        except (ValueError, OSError) as e:
            sys.exit(f"Erro: {e}")

    if a.acao in ("previa", "4k"):
        try:
            return previa(a) if a.acao == "previa" else quatro_k(a)
        except (ValueError, OSError) as e:
            sys.exit(f"Erro: {e}")
    for saida in (sys.stdout, sys.stderr):  # console do Windows em cp1252
        if a.acao != "mcp" and hasattr(saida, "reconfigure"):
            saida.reconfigure(encoding="utf-8", errors="replace")
    if a.acao == "schema":
        return print(
            json.dumps(Episodio.model_json_schema(), ensure_ascii=False, indent=2)
        )
    if a.acao == "pedido":
        from .pedido import pedido_completo

        return print(pedido_completo([(r["id"], r["titulo"]) for r in Fila().listar()]))
    if a.acao == "verificar":
        from .verificar import verificar

        return None if verificar() else sys.exit(1)
    if a.acao == "baixar-vozes":
        from .vozes import baixar

        try:
            return baixar(a.motores or ("pocket",))
        except (ValueError, OSError) as e:
            sys.exit(f"Erro: {e}")
    if a.acao == "config-mcp":
        from .verificar import config_mcp

        return print(config_mcp())
    if a.acao == "painel":
        import uvicorn

        from .painel import aplicativo
        from .rotina import manter_atualizado

        fila = Fila()
        manter_atualizado(fila)
        return uvicorn.run(aplicativo(fila), host="127.0.0.1", port=8765)
    if a.acao == "mcp":
        from .ponte import mcp

        return mcp.run(transport="stdio")
    try:
        fila = None
        if a.acao == "produzir" and not a.arquivo.is_file() and a.arquivo.suffix != ".json":
            # Pelo ID: produz a versão salva, com as revisões e tomadas já pedidas.
            fila = Fila()
            ep = fila.roteiro(str(a.arquivo))
            for aviso in ep.avisos():
                print("Aviso:", aviso, file=sys.stderr)
        elif hasattr(a, "arquivo"):
            ep = Episodio.model_validate_json(a.arquivo.read_bytes())
            for aviso in ep.avisos():
                print("Aviso:", aviso, file=sys.stderr)
            if a.acao == "validar":
                return print("Válido", ep.id, len(ep.cenas))
        if getattr(a, "credenciais", None):
            os.environ["ESTUDIO_CREDENCIAIS"] = str(a.credenciais)
        fila = fila or Fila(getattr(a, "dados", None))
        if a.acao == "youtube":
            return comando_youtube(a, fila)
        if a.acao == "conectar":
            from .youtube import Canal

            canal = Canal(a.lang, fila.base, envio=True)
            canal.conectar(a.cliente)
            return print("Conectado para envio:", canal.nome)
        if a.acao == "agendar":
            return agendar(fila, a)
        if a.acao == "descartar-envio":
            from .envio import Envios

            Envios(fila).cancelar(a.id, a.lang)
            return print("Envio descartado")
        if a.acao == "licenca":
            from .licencas import registrar

            fichas = fila.status(a.id)["fichas"]
            if a.lang not in fichas:
                raise ValueError("Produza o episódio com a voz antes de registrar a licença")
            registrar(fichas[a.lang]["motor"], a.licenca, a.credito)
            return print("Licença registrada. Produza de novo para incluir o crédito na descrição."
                         if a.credito else "Licença registrada.")
        if a.acao == "regravar":
            aviso = aviso_tomada(a.lang)
            print("tomada", fila.regravar(a.id, a.cena, a.lang))
            if aviso:
                print("Aviso:", aviso, file=sys.stderr)
            return print(f"Para gerar: python -m estudio produzir {a.id} --modo teste|local|pocket")
        if a.acao == "roteiro":
            salvo = json.loads(fila.item(a.id)["roteiro"])
            return print(json.dumps(salvo, indent=2, ensure_ascii=False))
        if a.acao == "historico":
            return print(json.dumps(fila.historico(a.id), indent=2, ensure_ascii=False))
        if a.acao == "revisar":
            return print("Revisado" if fila.revisar(ep) else "Sem mudanças", ep.id)
        if a.acao == "importar":
            return print(fila.importar(ep))
        if a.acao == "produzir":
            try:
                fila.importar(ep)
            except ValueError:
                salvo = fila.roteiro(ep.id)
                tomadas = {c.id: c.tomada for c in salvo.cenas}
                for c in ep.cenas:
                    c.tomada = {**tomadas.get(c.id, {}), **c.tomada}
                if salvo != ep:
                    raise ValueError(
                        "O arquivo é diferente da versão salva. Use 'revisar ARQUIVO' para "
                        f"substituí-la ou 'produzir {ep.id}' para usar a versão salva."
                    )
            fila.enfileirar(ep.id, a.modo)
        if a.acao in ("retomar", "produzir"):
            if not fila.executar():
                raise ValueError(
                    "Outro produtor ativo. Consulte status e use retomar se necessário."
                )
        if a.acao == "produzir":
            r = fila.status(ep.id)
            if r["estado"] != "revisao":
                raise ValueError(
                    r["erro"] or "Verifique o relatório de qualidade no painel."
                )
            print(fila.base / r["lote"])
        else:
            print(json.dumps(fila.listar(), indent=2, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
