"""Servidor MCP local por stdio. O cliente só pode ler e criar rascunhos."""

from mcp.server.fastmcp import FastMCP

from .episodio import Episodio
from .fila import Fila
from .pedido import instrucoes

mcp = FastMCP("Estúdio", instructions=instrucoes())


@mcp.tool()
def catalogo() -> dict:
    """Obtenha o JSON Schema e os valores aceitos para cenas e personagens."""
    return Episodio.model_json_schema()


@mcp.tool()
def validar(roteiro: dict) -> dict:
    """Valide o episódio bilíngue sem persistir. Corrija os avisos antes de salvar."""
    ep = Episodio.model_validate(roteiro)
    return dict(id=ep.id, cenas=len(ep.cenas), avisos=ep.avisos())


@mcp.tool()
def rascunho(roteiro: dict) -> str:
    """Cadastre um roteiro inédito para revisão local. Não inicia a produção."""
    return Fila().importar(Episodio.model_validate(roteiro))


@mcp.tool()
def pauta() -> list[dict]:
    """Liste os episódios cadastrados e o estado de cada um."""
    return [
        {k: r[k] for k in ("id", "titulo", "estado", "aprovados")}
        for r in Fila().listar()
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")
