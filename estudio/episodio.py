"""Contrato v2. Modelos e credenciais são decisões do operador local."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from .voz.ritmo import ATRASO, PADRAO, PPM, VELOCIDADE
from .voz.timeline import validar_episodio

Id = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")]
Texto = Annotated[str, Field(min_length=1, max_length=85, pattern=r"^[^\x00-\x1f]+$")]
CANAIS = {"pt": "GatoDrama", "en": "KittyDrama"}
DISTANCIA_MINIMA = 0.15  # fração da largura entre dois atores no mesmo plano
SO_SCARLETT = {"abrigo", "escola", "porta_fechada", "porta_aberta", "porta_abrindo", "balcao", "carta", "alcançar",
               "bueiro", "caminhao", "tigela", "preso", "resgatar", "segurar", "iluminar",
               "quartel", "bueiro_fechado", "caminhao_bueiro", "portao_abrindo", "entrar", "deitar"}
NO_CHAO_DE_FORA = {"bueiro", "bueiro_fechado", "caminhao_bueiro"}
ANIMAIS, GENTE = {"gato", "cao"}, {"adulto", "crianca"}
EMOCOES_PESADAS = {"triste", "assustado", "preocupado", "bravo"}
ENCERRAMENTO_S = 2.4  # convite de inscrição, depois da última fala
Idioma = Literal["pt", "en"]
Palavra = Annotated[str, Field(min_length=1, max_length=40, pattern=r"^[^\x00-\x1f]+$")]


class Contrato(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )


Cor = Annotated[str, Field(pattern="^#[0-9a-fA-F]{6}$")]


class Bilingue(Contrato):
    pt: Texto
    en: Texto


class Placa(Contrato):
    """Letreiro curto no cenário (visual scarlett)."""
    pt: Annotated[str, Field(min_length=1, max_length=14)]
    en: Annotated[str, Field(min_length=1, max_length=14)]


class TextoPublicacao(Contrato):
    """O que vai para o YouTube. Campo vazio é montado a partir do roteiro."""
    titulo: Annotated[str, Field(min_length=5, max_length=100, pattern=r"^[^<>\x00-\x1f]+$")] | None = None
    descricao: Annotated[str, Field(min_length=10, max_length=3000, pattern=r"^[^<>]+$")] | None = None
    tags: list[Annotated[str, Field(min_length=2, max_length=40, pattern=r"^[^<>,#\x00-\x1f]+$")]] = Field(
        default_factory=list, max_length=20)


class Publicacao(Contrato):
    pt: TextoPublicacao = Field(default_factory=TextoPublicacao)
    en: TextoPublicacao = Field(default_factory=TextoPublicacao)
    # Decisão do editor (P34). Sem resposta, o envio é recusado.
    infantil: bool | None = None
    # Divulgação de conteúdo realista alterado ou sintético.
    sintetico: bool = False


class Pronuncia(Contrato):
    """Como a voz deve falar a cena (o texto da legenda continua o de ``texto``)."""
    pt: Texto | None = None
    en: Texto | None = None


Intervalo = Annotated[float, Field(ge=0.10, le=0.80, strict=True)]
TipoPausa = Literal[
    "continuacao", "virgula", "acao", "ponto", "exclamacao",
    "interrogacao", "suspense", "emocao"
]


class Pausas(Contrato):
    continuacao: Intervalo = PADRAO["continuacao"]
    virgula: Intervalo = PADRAO["virgula"]
    acao: Intervalo = PADRAO["acao"]
    ponto: Intervalo = PADRAO["ponto"]
    exclamacao: Intervalo = PADRAO["exclamacao"]
    interrogacao: Intervalo = PADRAO["interrogacao"]
    suspense: Intervalo = PADRAO["suspense"]
    emocao: Intervalo = PADRAO["emocao"]
    encerramento: float = Field(default=PADRAO["encerramento"], ge=0.3, le=1.5, strict=True)


# "livre" fica com a primeira leitura boa, sem escolher pela velocidade.
Ritmo = Literal["livre", "lento", "natural", "rapido"] | Annotated[float, Field(ge=10, le=22)]
RITMO_PADRAO = {"pt": "natural"}  # Rafael no Flame, aprovado pelo dono em 22/12/2026


class Voz(Contrato):
    """Ajuste da narração por canal. Mudar a semente regrava o episódio inteiro."""
    # Estica a voz depois de pronta e pode deixar som metálico. Prefira ``ritmo``.
    velocidade: float | None = Field(default=None, ge=0.9, le=1.15)
    semente: int = Field(default=75, ge=0, le=999_999)
    palavras_por_minuto: int = Field(default=PPM, ge=100, le=220, strict=True)
    ajustar_ppm: bool = Field(default=False, strict=True)
    atraso_inicial: float = Field(default=ATRASO, ge=0, le=.5, strict=True)
    pausas: Pausas = Field(default_factory=Pausas)

    # Escolhido na geração: grava várias tomadas e fica com a mais próxima, em letras por segundo.
    # No visual Scarlett, o padrão depende do idioma (RITMO_PADRAO).
    ritmo: Ritmo | None = None
    candidatas: int = Field(default=8, ge=1, le=16)
    # Controles do próprio Pocket TTS. Vazio: padrão do modelo (0,3 e 1 passo).
    temperatura: float | None = Field(default=None, ge=0.05, le=1.0)
    passos: int | None = Field(default=None, ge=1, le=16)
    # puro: só corta o silêncio das pontas e aplica um ganho fixo. nivelado: também aproxima fracos e fortes.
    tratamento: Literal["puro", "nivelado"] = "puro"

    def parametros(self):
        # Preserva a representação compacta do contrato de voz do MVP.
        velocidade = self.velocidade or VELOCIDADE
        return dict(self.model_dump(exclude_defaults=True), velocidade=velocidade, semente=self.semente)


class Ator(Contrato):
    tipo: Literal["gato", "cao", "crianca", "adulto", "bebe"]
    cor: Cor
    # Os campos abaixo só aparecem no visual "scarlett".
    cor2: Cor | None = None  # listras ou manchas do animal; roupa da pessoa
    pelagem: Literal["liso", "rajado", "bicolor", "malhado"] = "liso"
    sem_cauda: bool = False
    coleira: Cor | None = None
    corte: Literal["curto", "cachos", "coque", "longo"] = "curto"  # cabelo das pessoas
    cabelo: Cor | None = None
    acessorio: Literal["nenhum", "quepe", "oculos", "jaleco"] = "nenhum"


class Movimento(Contrato):
    ator: Id
    acao: Literal[
        "parar", "andar", "correr", "pular", "dormir", "acenar", "abraçar", "miar", "alcançar",
        "preso", "resgatar", "segurar", "iluminar", "entrar", "deitar",
    ] = "parar"
    emocao: Literal[
        "feliz", "curioso", "assustado", "triste", "preocupado", "bravo"
    ] = "curioso"
    de: float = Field(ge=0.15, le=0.85)
    ate: float = Field(ge=0.15, le=0.85)
    plano: Literal["frente", "fundo"] = "frente"


class Cena(Contrato):
    tom_pt: Literal["auto","pergunta","explicacao","natural"] = "auto"
    id: Id
    texto: Bilingue
    cenario: Literal["rua", "parque", "casa", "hospital", "estacao", "abrigo", "escola", "quartel"]
    clima: Literal["sol", "neve", "chuva", "noite"] = "sol"
    camera: Literal["fixa", "aproximar", "afastar", "seguir"] = "fixa"
    objeto: Literal[
        "caixa", "bola", "arvore", "banco", "ambulancia", "cama", "trem", "nenhum",
        "porta_fechada", "porta_aberta", "porta_abrindo", "balcao", "carta",
        "bueiro", "caminhao", "tigela", "bueiro_fechado", "caminhao_bueiro", "portao_abrindo",
    ] = "nenhum"
    posicao: float = Field(default=0.5, ge=0.15, le=0.85)
    elenco: list[Movimento] = Field(default_factory=list, max_length=5)  # vazio só no scarlett, com objeto
    pronuncia: Pronuncia | None = None
    # Tomada por idioma: aumentar regrava só a fala desta cena.
    tomada: dict[Idioma, Annotated[int, Field(ge=0, le=99)]] = Field(default_factory=dict)
    pausa_apos: dict[Idioma, TipoPausa | Intervalo] = Field(default_factory=dict)
    musica: Literal["normal", "calma"] = "normal"
    ritmo: Ritmo | None = None  # vale só para esta cena
    pausa_s: Annotated[float, Field(ge=0.1, le=0.75)] | None = None  # silêncio depois da fala
    # Título curto da cena no visual scarlett, com | entre as duas linhas. Vazio: usa o texto.
    chamada: Bilingue | None = None
    placa: Placa | None = None


class Convites(Contrato):
    """Sinais visuais para curtir e se inscrever. Desligue em histórias tristes."""
    curtir: bool = True
    inscrever: bool = True
    # Cena em que a patinha do like aparece. Vazio: perto de 65% do episódio.
    cena: Id | None = None
    duracao_s: float = Field(default=ENCERRAMENTO_S, ge=1.2, le=3.0)


class Episodio(Contrato):
    versao: Literal[2]
    id: Id
    titulo: Bilingue
    genero: Literal["real", "ficcao"]
    fontes: list[HttpUrl] = Field(default_factory=list, max_length=8)
    personagens: dict[Id, Ator] = Field(min_length=1, max_length=12)
    cenas: list[Cena] = Field(min_length=1, max_length=45)
    trilha: Literal["heroico", "divertido", "emocionante"] = "heroico"
    narracao: dict[Idioma, Voz] = Field(default_factory=dict)
    dicionario_pronuncia: dict[
        Idioma, Annotated[dict[Palavra, Palavra], Field(max_length=60)]
    ] = Field(default_factory=dict)

    # Som de nomes próprios, quando acento não basta (Talkeetna → Talquítna).
    nomes_foneticos: dict[
        Idioma, Annotated[dict[Palavra, Palavra], Field(max_length=20)]
    ] = Field(default_factory=dict)

    convites: Convites = Field(default_factory=Convites)
    visual: Literal["simples", "scarlett"] = "simples"
    legenda_na_tela: bool = True
    # Nome curto da fonte mostrado no fim (visual scarlett).
    credito: Annotated[str, Field(min_length=2, max_length=34)] | None = None
    publicacao: Publicacao = Field(default_factory=Publicacao)

    def cena_do_like(self):
        """ID da cena do like, a mesma nos dois idiomas. Evita cenas tristes ou calmas."""
        if not self.convites.curtir:
            return None
        if self.convites.cena:
            return self.convites.cena
        if len(self.cenas) < 3:
            return None

        def custo(i):
            c = self.cenas[i]
            pesada = c.musica == "calma" or any(m.emocao in EMOCOES_PESADAS for m in c.elenco)
            return abs((i + 0.5) / len(self.cenas) - 0.65) + 0.2 * pesada

        return self.cenas[min(range(1, len(self.cenas) - 1), key=custo)].id

    def voz(self):
        if self.visual != "scarlett":
            return dict(
                self.model_dump(mode="json", exclude={"narracao"}),
                idiomas={i: self.narracao[i].parametros() if i in self.narracao else {} for i in CANAIS},
                fps=30, duracao_max_s=60,
                encerramento_s=self.convites.duracao_s if self.convites.inscrever else 0,
            )
        return dict(
            self.model_dump(mode="json", exclude={"narracao"}),
            idiomas={
                i: {"velocidade": 1.0}
                | ({"ritmo": RITMO_PADRAO[i]} if i in RITMO_PADRAO else {})
                | self.narracao.get(i, Voz()).model_dump(exclude_none=True)
                for i in CANAIS
            },
            fps=60 if self.visual == "scarlett" else 30,
            duracao_max_s=60,
            encerramento_s=self.convites.duracao_s if self.convites.inscrever else 0,
        )

    def dominios(self):
        return {f.host.removeprefix("www.") for f in self.fontes}

    def avisos(self):
        """Problemas que não impedem o rascunho, mas devem ser vistos antes de produzir (F6)."""
        lista = []
        if self.genero == "real" and len(self.dominios()) < 2:
            lista.append(
                "História real precisa de fontes de dois domínios diferentes; "
                "sem isso só a prévia em modo teste é produzida."
            )
        from .catalogo import repetidas  # evita ciclo na importação

        lista += repetidas(self)
        for i, v in self.narracao.items():
            if self.visual == "scarlett" and v.velocidade not in (None, 1):
                lista.append(f"{i.upper()}: velocidade {v.velocidade} estica a voz depois de pronta. "
                             "Para não perder qualidade, use ritmo (lento, natural ou rapido).")
        for i, nomes in self.nomes_foneticos.items():
            for a, b in nomes.items():
                lista.append(f"Ouça o nome {a} em {i.upper()}: a voz vai dizer {b}.")
        for c in self.cenas:
            for i, a in enumerate(c.elenco):
                for b in c.elenco[i + 1:]:
                    if a.plano != b.plano or {"abraçar", "resgatar", "segurar"} & {a.acao, b.acao}:
                        continue
                    # Os dois usam a mesma interpolação, então a distância varia em
                    # linha reta: o mínimo está numa ponta, ou é zero se há cruzamento.
                    inicio, fim = a.de - b.de, a.ate - b.ate
                    if inicio * fim < 0:
                        problema = "se cruzam no meio da cena"
                    elif min(abs(inicio), abs(fim)) < DISTANCIA_MINIMA - 1e-9:
                        problema = "ficam um sobre o outro"
                    else:
                        continue
                    lista.append(
                        f"{c.id}: {a.ator} e {b.ator} {problema}; "
                        f"afaste {DISTANCIA_MINIMA} ou use plano fundo."
                    )
        return lista

    def _conferir_colo(self, c):
        """Resgate e colo precisam de quem carrega e de quem é carregado."""
        tipo = {m.ator: self.personagens[m.ator].tipo for m in c.elenco}
        for m in c.elenco:
            if m.acao in ("resgatar", "segurar", "iluminar") and tipo[m.ator] not in GENTE:
                raise ValueError(f"{c.id}: só adulto ou criança pode {m.acao}")
            if m.acao in ("preso", "deitar") and tipo[m.ator] not in ANIMAIS:
                raise ValueError(f"{c.id}: a ação {m.acao} é para gato ou cão")
        acoes = [m.acao for m in c.elenco]
        if {"preso", "resgatar"} & set(acoes) and c.objeto != "bueiro":
            raise ValueError(f"{c.id}: preso e resgatar pedem o objeto bueiro")
        if c.objeto == "portao_abrindo" and c.cenario != "quartel":
            raise ValueError(f"{c.id}: portao_abrindo pede o cenário quartel")
        if c.objeto in NO_CHAO_DE_FORA and c.cenario not in ("rua", "parque", "estacao"):
            raise ValueError(f"{c.id}: o bueiro fica na rua, no parque ou na estação")
        if acoes.count("preso") + acoes.count("resgatar") + acoes.count("segurar") > 1:
            raise ValueError(f"{c.id}: use um só preso, resgatar ou segurar por cena")
        bichos = [m for m in c.elenco if tipo[m.ator] in ANIMAIS]
        if "resgatar" in acoes and [m.acao for m in bichos] != ["pular"]:
            raise ValueError(f"{c.id}: resgatar pede um único animal, com a ação pular")
        if "segurar" in acoes and (len(bichos) != 1 or bichos[0].acao not in ("parar", "miar", "dormir")):
            raise ValueError(f"{c.id}: segurar pede um único animal, com parar, miar ou dormir")

    @model_validator(mode="after")
    def conferir(self):
        if self.id.split("_")[0] in {
            "aux",
            "nul",
            "con",
            "prn",
            *(f"{s}{i}" for s in ("com", "lpt") for i in range(1, 10)),
        }:
            raise ValueError("ID reservado pelo Windows")
        if self.cenas[-1].pausa_apos:
            raise ValueError("Na última cena use narracao por idioma e pausas.encerramento")
        for c in self.cenas:
            nomes = [m.ator for m in c.elenco]
            so_scarlett = {c.cenario, c.objeto, *(m.acao for m in c.elenco)} & SO_SCARLETT
            if not c.elenco and (self.visual != "scarlett" or c.objeto == "nenhum"):
                raise ValueError(f"{c.id}: a cena precisa de um personagem")
            if so_scarlett and self.visual != "scarlett":
                raise ValueError(f"{c.id}: {', '.join(sorted(so_scarlett))} exige \"visual\": \"scarlett\"")
            if len(nomes) != len(set(nomes)) or set(nomes) - self.personagens.keys():
                raise ValueError(f"{c.id}: ator repetido ou fora do catálogo")
            self._conferir_colo(c)
        if self.convites.cena and self.convites.cena not in {c.id for c in self.cenas}:
            raise ValueError(f"convites: a cena {self.convites.cena} não existe")
        ep = self.voz()
        for i in CANAIS:
            erros = validar_episodio(ep, i)
            if erros:
                raise ValueError("; ".join(erros))
        return self
