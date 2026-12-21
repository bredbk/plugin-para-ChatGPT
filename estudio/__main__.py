import argparse
import json
import sys
from pathlib import Path

from .episodio import Episodio
from .fila import Fila


def main():
    p = argparse.ArgumentParser(prog="python -m estudio")
    sub = p.add_subparsers(dest="acao", required=True)
    for acao in ("validar", "importar", "produzir"):
        s = sub.add_parser(acao)
        s.add_argument("arquivo", type=Path)
        if acao == "produzir":
            s.add_argument(
                "--modo", choices=["teste", "local", "pocket"], default="teste"
            )
    r = sub.add_parser("regravar", help="outra tomada da fala de uma cena")
    r.add_argument("id")
    r.add_argument("cena")
    r.add_argument("lang", choices=["pt", "en"])
    for acao in ("schema", "painel", "status", "retomar", "mcp", "pedido"):
        sub.add_parser(acao)
    a = p.parse_args()
    if a.acao == "schema":
        return print(
            json.dumps(Episodio.model_json_schema(), ensure_ascii=False, indent=2)
        )
    if a.acao == "pedido":
        return print(Path(__file__).with_name("pedido.md").read_text(encoding="utf8"))
    if a.acao == "painel":
        import uvicorn

        from .painel import aplicativo

        return uvicorn.run(aplicativo(), host="127.0.0.1", port=8765)
    if a.acao == "mcp":
        from .ponte import mcp

        return mcp.run(transport="stdio")
    try:
        if hasattr(a, "arquivo"):
            ep = Episodio.model_validate_json(a.arquivo.read_bytes())
            for aviso in ep.avisos():
                print("Aviso:", aviso, file=sys.stderr)
            if a.acao == "validar":
                return print("Válido", ep.id, len(ep.cenas))
        fila = Fila()
        if a.acao == "regravar":
            return print("tomada", fila.regravar(a.id, a.cena, a.lang))
        if a.acao == "importar":
            return print(fila.importar(ep))
        if a.acao == "produzir":
            try:
                fila.importar(ep)
            except ValueError:
                if Episodio.model_validate_json(fila.item(ep.id)["roteiro"]) != ep:
                    raise ValueError("Escolha um novo ID para a revisão.")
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
