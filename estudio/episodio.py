"""Contrato v2. Modelos e credenciais são decisões do operador local."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from .voz.ritmo import ATRASO, PADRAO, PPM, VELOCIDADE
from .voz.timeline import validar_episodio

Id = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")]
Texto = Annotated[str, Field(min_length=1, max_length=85, pattern=r"^[^\x00-\x1f]+$")]
CANAIS = {"pt": "GatoDrama", "en": "KittyDrama"}
DISTANCIA_MINIMA = 0.15  # fração da largura entre dois atores no mesmo plano
EMOCOES_PESADAS = {"triste", "assustado", "preocupado", "bravo"}
ENCERRAMENTO_S = 2.4  # convite de inscrição, depois da última fala
Idioma = Literal["pt", "en"]
Palavra = Annotated[str, Field(min_length=1, max_length=40, pattern=r"^[^\x00-\x1f]+$")]


class Contrato(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )


class Bilingue(Contrato):
    pt: Texto
    en: Texto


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


class Voz(Contrato):
    """Ajuste da narração por canal. Mudar a semente regrava o episódio inteiro."""
    velocidade: float = Field(default=VELOCIDADE, ge=0.9, le=1.15)
    semente: int = Field(default=75, ge=0, le=999_999)
    palavras_por_minuto: int = Field(default=PPM, ge=100, le=220, strict=True)
    ajustar_ppm: bool = Field(default=False, strict=True)
    atraso_inicial: float = Field(default=ATRASO, ge=0, le=.5, strict=True)
    pausas: Pausas = Field(default_factory=Pausas)

    def parametros(self):
        # Preserva a representação compacta do contrato de voz do MVP.
        return dict(self.model_dump(exclude_defaults=True), velocidade=self.velocidade, semente=self.semente)


class Ator(Contrato):
    tipo: Literal["gato", "cao", "crianca", "adulto", "bebe"]
    cor: Annotated[str, Field(pattern="^#[0-9a-fA-F]{6}$")]


class Movimento(Contrato):
    ator: Id
    acao: Literal[
        "parar", "andar", "correr", "pular", "dormir", "acenar", "abraçar", "miar"
    ] = "parar"
    emocao: Literal[
        "feliz", "curioso", "assustado", "triste", "preocupado", "bravo"
    ] = "curioso"
    de: float = Field(ge=0.15, le=0.85)
    ate: float = Field(ge=0.15, le=0.85)
    plano: Literal["frente", "fundo"] = "frente"


class Cena(Contrato):
    id: Id
    texto: Bilingue
    cenario: Literal["rua", "parque", "casa", "hospital", "estacao"]
    clima: Literal["sol", "neve", "chuva", "noite"] = "sol"
    camera: Literal["fixa", "aproximar", "afastar", "seguir"] = "fixa"
    objeto: Literal[
        "caixa", "bola", "arvore", "banco", "ambulancia", "cama", "trem", "nenhum"
    ] = "nenhum"
    posicao: float = Field(default=0.5, ge=0.15, le=0.85)
    elenco: list[Movimento] = Field(min_length=1, max_length=5)
    pronuncia: Pronuncia | None = None
    # Tomada por idioma: aumentar regrava só a fala desta cena.
    tomada: dict[Idioma, Annotated[int, Field(ge=0, le=99)]] = Field(default_factory=dict)
    pausa_apos: dict[Idioma, TipoPausa | Intervalo] = Field(default_factory=dict)
    musica: Literal["normal", "calma"] = "normal"


class Convites(Contrato):
    """Sinais visuais para curtir e se inscrever. Desligue em histórias tristes."""
    curtir: bool = True
    inscrever: bool = True
    # Cena em que a patinha do like aparece. Vazio: perto de 65% do episódio.
    cena: Id | None = None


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
        return dict(
            self.model_dump(mode="json", exclude={"narracao"}),
            idiomas={
                i: (self.narracao[i].parametros() if i in self.narracao else {})
                for i in CANAIS
            },
            fps=30,
            duracao_max_s=60,
            encerramento_s=ENCERRAMENTO_S if self.convites.inscrever else 0,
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
        for i, nomes in self.nomes_foneticos.items():
            for a, b in nomes.items():
                lista.append(f"Ouça o nome {a} em {i.upper()}: a voz vai dizer {b}.")
        for c in self.cenas:
            for i, a in enumerate(c.elenco):
                for b in c.elenco[i + 1:]:
                    if a.plano != b.plano or "abraçar" in (a.acao, b.acao):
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
            if len(nomes) != len(set(nomes)) or set(nomes) - self.personagens.keys():
                raise ValueError(f"{c.id}: ator repetido ou fora do catálogo")
        if self.convites.cena and self.convites.cena not in {c.id for c in self.cenas}:
            raise ValueError(f"convites: a cena {self.convites.cena} não existe")
        ep = self.voz()
        for i in CANAIS:
            erros = validar_episodio(ep, i)
            if erros:
                raise ValueError("; ".join(erros))
        return self
