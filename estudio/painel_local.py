"""Catálogo local de publicação em PT. Apenas referências aos arquivos de produção."""
import argparse
import json
import os
import re
from pathlib import Path
from urllib.parse import quote

SAIDAS = Path(__file__).resolve().parents[1] / 'saidas'
PASTA = 'Publicacao-PT'
INDICE = 'episodios.json'


def ler(p):
    return p.read_text(encoding='utf-8-sig')


def salvar(p, texto):
    if p.exists() and ler(p) == texto:
        return
    provisoria = p.with_suffix(p.suffix + '.tmp')
    provisoria.write_text(texto, encoding='utf8')
    provisoria.replace(p)


def arquivo(raiz, nome):
    p = (raiz / nome).resolve()
    if not p.is_relative_to(raiz) or not p.is_file():
        raise ValueError(f'Arquivo ausente ou fora de saidas: {p}')
    return p


def dados(raiz, item):
    base = Path(item['pasta'])
    video = arquivo(raiz, base / item.get('video', 'final.mp4'))
    ficha = json.loads(ler(arquivo(raiz, base / 'ficha.json')))
    pub = ficha['publicacao']
    titulo, descricao = pub['titulo'], pub['descricao']
    tags = ', '.join(pub.get('tags', []))
    if item.get('texto'):
        md = ler(arquivo(raiz, item['texto']))
        def secao(nome, padrao):
            m = re.search(r'^## ' + nome + r'[^\n]*\n(.*?)(?=^## |\Z)', md, re.M | re.S)
            return m[1].strip() if m else padrao
        titulo = secao('Título', titulo)
        descricao = secao('Descrição', descricao)
        tags = secao('Tags opcionais', tags)
    def link(p):
        return quote(os.path.relpath(p, raiz / PASTA).replace(os.sep, '/'), safe='/')
    def recurso(caminho):
        return link(arquivo(raiz, caminho)) if (raiz / caminho).is_file() else ''
    capa = item.get('capa') or next((p for p in sorted((raiz/base).glob('*-Scarlett.png'))),base/'capa.png')
    qc = ficha.get('qc', {})
    return dict(numero=item['numero'], nome=item['nome'], versao=base.parent.name, horizontal=bool(item.get('horizontal')),
                video=link(video), capa=recurso(capa), legenda=recurso(base/'legendas.srt'),
                mb=round(video.stat().st_size/1_000_000, 1),
                segundos=round((qc.get('duracoes') or [0])[0],2),
                titulo=titulo, descricao=descricao, tags=tags,
                hashtags=' '.join(re.findall(r'(?<!\w)#\w+', descricao)),
                fontes=[u for u in ficha.get('fontes', []) if u.startswith(('https://','http://'))])


def atualizar(novo=None, raiz=SAIDAS):
    raiz = raiz.resolve()
    pasta = raiz / PASTA
    indice = pasta / INDICE
    pasta.mkdir(parents=True, exist_ok=True)
    itens = json.loads(ler(indice)) if indice.is_file() else []
    if novo is not None:
        pt = novo.resolve()
        rel = pt.relative_to(raiz)
        if len(rel.parts)!=3 or rel.name!='pt' or not re.fullmatch(r'V\d+(?:\.\d+)*',rel.parent.name):
            raise ValueError('Use saidas/Nome/V1/pt ou outra pasta de versão numerada.')
        nome, versao, _ = rel.parts
        existente = next((i for i in itens if Path(i['pasta']).parts[0].casefold()==nome.casefold()),None)
        if existente is None:
            itens.append(dict(numero=max((i['numero'] for i in itens), default=0)+1,
                              nome=nome, pasta=rel.as_posix()))
        elif Path(existente['pasta']) != rel:
            def chave(v):
                return tuple(map(int,v[1:].split('.')))
            if chave(versao) <= chave(Path(existente['pasta']).parent.name):
                raise ValueError('A versão já listada é mais recente ou equivalente.')
            # Os textos e a capa da versão antiga podem estar desatualizados.
            existente.update(pasta=rel.as_posix())
            for campo in ('texto','capa','video','horizontal'):
                existente.pop(campo, None)
    if not itens:
        raise ValueError('Informe a pasta do primeiro vídeo com a versão e o idioma pt.')
    itens.sort(key=lambda i:i['numero'])
    if len({i['numero'] for i in itens})!=len(itens):
        raise ValueError('Há números de episódio repetidos.')
    lista = [dados(raiz,i) for i in itens]
    payload = json.dumps(lista,ensure_ascii=False).replace('<',r'\u003c')
    html = ler(Path(__file__).with_name('painel_local.html')).replace('/*EPISODIOS*/[]', payload)
    pagina = pasta/'00-Painel.html'
    if novo is not None:
        salvar(indice,json.dumps(itens, ensure_ascii=False, indent=2)+'\n')
    salvar(pagina,html)
    return pagina


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pasta_pt', type=Path, nargs='?')
    print(atualizar(parser.parse_args().pasta_pt))
