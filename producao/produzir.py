"""Produz um episodio de ponta a ponta: voz -> video -> mixagem final.

Uso (na pasta do pacote):
  python produzir.py episodios\\masha.json pt
  python produzir.py episodios\\masha.json --idioma pt --amostra   (so a folha de quadros, rapido)

Saida em saida\\<id>\\<idioma>\\: voz.wav, timeline.json, legendas.srt, qc.json,
<Nome>-Video.mp4, <Nome>-Quadros.jpg e <Nome>-GatoDrama-<IDIOMA>.mp4 (o final).
"""
import argparse
import json
import os
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
NOMES = ['Tara', 'Masha', 'Piran', 'Lilly']


def rodar(passo, cmd, cwd=None):
    print(f"\n== {passo} ==", flush=True)
    t = time.time()
    r = subprocess.run([sys.executable, *cmd], cwd=cwd)
    if r.returncode:
        sys.exit(f"Parou no passo '{passo}' (codigo {r.returncode}).")
    print(f"   ({time.time() - t:.0f} s)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument('episodio')
    p.add_argument('idioma_pos', nargs='?', metavar='idioma', help='pt ou en (o mesmo que --idioma)')
    p.add_argument('--idioma', default='pt')
    p.add_argument('--modelos', default=AQUI, help='pasta que contem s3\\ (padrao: esta pasta)')
    p.add_argument('--motor', help='ex.: sintetico, para testar sem os pesos')
    p.add_argument('--amostra', action='store_true', help='gera so a folha de quadros, sem o video')
    p.add_argument('--forcar', action='store_true', help='segue mesmo com frase reprovada no QC')
    a = p.parse_args()
    if a.idioma_pos:
        a.idioma = a.idioma_pos

    ep_path = os.path.abspath(a.episodio)
    ep = json.load(open(ep_path, encoding='utf8'))
    n = int(ep['kit_visual'])
    saida = os.path.join(AQUI, 'saida', ep['id'], a.idioma)
    os.makedirs(saida, exist_ok=True)

    cmd = ['-m', 'estudio.voz', ep_path, '--idioma', a.idioma, '--modelos', os.path.abspath(a.modelos), '--saida', saida]
    if a.motor:
        cmd += ['--motor', a.motor]
    rodar('1/3 voz', cmd, cwd=AQUI)

    qc = json.load(open(os.path.join(saida, 'qc.json'), encoding='utf8'))
    if not qc['aprovado']:
        print('\nQC encontrou problemas:')
        for c in qc['cenas_com_problema']:
            print('  ', c['id'], '; '.join(c['problemas']))
        if not a.forcar:
            sys.exit('Ouca essas frases em voz.wav. Se estiverem boas, rode de novo com --forcar; '
                     'se nao, reescreva a frase no episodio.')

    tl = os.path.join(saida, 'timeline.json')
    rodar('2/3 video', [os.path.join(AQUI, 'gatos_sync.py'), str(n), tl] + (['--amostra'] if a.amostra else []), cwd=saida)
    if a.amostra:
        print('\nAmostra pronta:', os.path.join(saida, NOMES[n] + '-Quadros.jpg'))
        return
    rodar('3/3 mixagem', [os.path.join(AQUI, 'mix_sync.py'), str(n), NOMES[n] + '-Video.mp4', saida,
                          f"{NOMES[n]}-GatoDrama-{a.idioma.upper()}.mp4"], cwd=saida)
    print('\nPronto. Confira em', saida)


if __name__ == '__main__':
    main()
