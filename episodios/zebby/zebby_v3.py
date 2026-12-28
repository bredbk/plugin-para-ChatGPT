"""Zebby V3 no motor Scarlett, com voz do Rafael. Uso na raiz:
python episodios/zebby/zebby_v3.py voz PASTA | folha PASTA IMAGEM [ids] | video PASTA
"""
import json
import os
import subprocess
import sys
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault("ESTUDIO_MODELOS", str(Path("modelos").resolve()))
os.environ["ESTUDIO_MOTOR_PT"] = "pocket"

from estudio.episodio import Episodio
from zebby_arte import DiretorZebby, efeitos

ROTEIRO = Path("episodios/zebby/zebby-v3.json")


def ler():
    return Episodio.model_validate_json(ROTEIRO.read_bytes())


def ensaio():
    """Linha do tempo sem voz, para ver as cenas antes da narração."""
    cenas, q = [], 0
    for c in ler().cenas:
        n = 150
        cenas.append(dict(id=c.id, quadro_inicio=q, quadro_fim=q + n, inicio_s=q / 60, fim_s=(q + n) / 60, voz_inicio_s=q / 60 + .15,
                          voz_fim_s=(q + n) / 60 - .5, legenda=c.texto.pt))
        q += n
    return dict(idioma="pt", fps=60, quadros=q + 144, quadro_encerramento=q, cenas=cenas, boca=[0.0])


def tempo(pasta):
    p = Path(pasta) / "timeline.json"
    return json.loads(p.read_text(encoding="utf8")) if p.exists() else ensaio()


def iniciar(tl):
    global DIR
    DIR = DiretorZebby(ler(), tl, 1080, 2)


def quadro(q):
    return DIR.quadro(q).copy()


class DiretorParalelo(DiretorZebby):
    def quadros(self):
        with get_context("spawn").Pool(5, iniciar, (self.tl,)) as pool:
            yield from pool.imap(quadro, range(self.tl["quadros"]), chunksize=6)


def main():
    acao, pasta = sys.argv[1], Path(sys.argv[2])
    ep = ler()
    if acao == "voz":
        from estudio.narracao import narrador
        from estudio.voz import gerar_voz
        if (pasta / "voz.wav").exists():
            raise SystemExit(f"{pasta} já tem uma narração")
        gerar_voz(ep.voz(), "pt", narrador("local", "pt"), pasta, "saidas/motor/cache/pt")
    elif acao == "folha":
        from PIL import Image
        tl = tempo(pasta)
        iniciar(tl)
        ids, vistas = sys.argv[4:], []
        for c in tl["cenas"]:
            if ids and c["id"] not in ids:
                continue
            for p in ((.08, .25, .42, .58, .75, .95) if ids else (.35, .8)):
                vistas.append(quadro(c["quadro_inicio"] + int((c["quadro_fim"] - c["quadro_inicio"]) * p)))
        if not ids:
            vistas.append(quadro(tl["quadros"] - 40))
        n = 6 if ids else 8
        w, h = (270, 480) if ids else (225, 400)
        folha = Image.new("RGB", (n * w, -(-len(vistas) // n) * h))
        for k, v in enumerate(vistas):
            folha.paste(Image.fromarray(v).resize((w, h), Image.Resampling.LANCZOS), (k % n * w, k // n * h))
        folha.save(sys.argv[3])
    elif acao == "video":
        import estudio.producao as pr
        from estudio.voz.audio import gravar_wav
        from estudio.licencas import credito_da_voz
        from estudio.publicacao import metadados, texto_para_colar
        final, tl = pasta / "final.mp4", tempo(pasta)
        if final.exists():
            raise SystemExit(f"{final} já existe")
        DiretorParalelo(ep, tl, 1080, 2).exportar(pasta)
        (pasta / "trilha.json").write_text(json.dumps(pr.trilha(ep, tl)), encoding="utf8")
        gravar_wav(str(pasta / "efeitos.wav"), efeitos(tl), 48000)
        subprocess.run([sys.executable, "producao/mix_sync.py", "0", str(pasta / "silencioso.mp4"), str(pasta), str(final),
                        "--livre", "--trilha", str(pasta / "trilha.json"), "--efeitos", str(pasta / "efeitos.wav")], check=True)
        qc = pr.controle(final, tl, json.loads((pasta / "qc.json").read_text(encoding="utf8")))
        pub = metadados(ep, "pt", credito_da_voz(tl["motor"]))
        ficha = dict(canal="GatoDrama", titulo=ep.titulo.pt, fontes=list(map(str, ep.fontes)), motor=tl["motor"], publicacao=pub, qc=qc)
        (pasta / "ficha.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2), encoding="utf8")
        (pasta / "publicacao.txt").write_text(texto_para_colar(pub), encoding="utf8")
        (pasta / "silencioso.mp4").unlink()
        (pasta / "efeitos.wav").unlink()
        print(json.dumps(qc, ensure_ascii=False))


if __name__ == "__main__":
    main()
