"""Zebby em 4K, com as cenas próprias e o mesmo áudio do vídeo aprovado. Uso na raiz, com PYTHONPATH=".;episodios/zebby":
python episodios/zebby/zebby_4k.py PASTA_APROVADA PASTA_NOVA
"""
import json
import sys
from multiprocessing import get_context
from pathlib import Path

import estudio.producao as pr
import zebby_v4 as v4
from zebby_arte import DiretorZebby


def iniciar(ep, tl, largura, fator):
    global DIR
    DIR = DiretorZebby(v4.base.Episodio.model_validate_json(ep), tl, largura, fator)


def quadro(q):
    return DIR.quadro(q).copy()


class Diretor4K(DiretorZebby):
    def __init__(self, ep, tl, largura, fator):
        super().__init__(ep, tl, largura, fator)
        self.args4k = ep.model_dump_json(), tl, largura, fator

    def quadros(self):
        n, lote = self.tl["quadros"], 30  # em lotes: os quadros prontos não se acumulam na memória
        with get_context("spawn").Pool(5, iniciar, self.args4k) as pool:
            for i in range(0, n, lote):
                yield from pool.imap(quadro, range(i, min(n, i + lote)), chunksize=1)
                if i % 600 == 0:
                    print(f"{i} de {n}", flush=True)


if __name__ == "__main__":
    pr.DiretorScarlett = Diretor4K
    print(json.dumps(pr.refazer_em_4k(v4.base.ler(), Path(sys.argv[1]), Path(sys.argv[2]))["qc"], ensure_ascii=False))
