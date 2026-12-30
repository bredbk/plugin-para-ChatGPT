"""Título, descrição, hashtags e tags dos oito shorts dos gatos heróis. Grava a ficha.json de cada um e inclui no painel em português.

Uso na raiz, com PYTHONPATH=motor e LONGO=herois: tts/Scripts/python.exe motor/herois_shorts_textos.py
"""
import json
from pathlib import Path

from herois_roteiro import FONTES

RAIZ, PRIMEIRO = Path("saidas"), 13
COMUNS = ["GatoDramaTV", "gato herói", "gatos heróis", "história real de gato", "histórias de gatos", "gatos", "gato", "animação"]
FECHO = "Uma história real contada em animação pelo GatoDramaTV, com cenas dramatizadas."
# nome: título, texto, hashtags da história, tags da história
TEXTOS = {
    "Homer": ("O ladrão entrou na casa errada: tinha um gato cego 🐾",
              "De madrugada, a dona do Homer acordou com o gato rosnando. E ele nunca rosnava. 🐾\n\n"
              "O Homer era cego, mas ouvia muito bem. Quando o ladrão falou, ele soube onde o homem estava. E pulou!\n\n"
              "E você, teria medo de um gato cego? Conta nos comentários.",
              "#GatoHeroi #GatoCego", ["Homer", "gato cego", "gato enfrenta ladrão", "gato corajoso"]),
    "Smudge": ("O gato mais calmo da casa virou segurança 😼",
               "Um menino maior empurrou o Ethan, de cinco anos. Só que o Smudge estava debaixo do carro e viu tudo. 😼\n\n"
               "O gato mais tranquilo da casa saiu feito um foguete e defendeu o amigo. Desde esse dia, ele dorme na porta do quarto do Ethan.\n\n"
               "O seu gato também cuida da família? Conta nos comentários.",
               "#GatoHeroi #GatoECrianca", ["Smudge", "gato protege criança", "gato defende menino", "gato e criança"]),
    "Pwditat": ("Uma gata-guia? Ela virou os olhos de um cachorro cego 🐾",
                "O Terfel perdeu a visão e passava o dia no cesto, sem vontade de sair. Até que uma gata de rua apareceu na porta. 🐾\n\n"
                "A Pwditat tirou o cachorro do cesto com as patinhas e levou ele, passo a passo, até o jardim. Os dois não se largavam mais.\n\n"
                "Você já tinha visto uma gata-guia? Conta nos comentários.",
                "#GatoECachorro #GataGuia", ["Pwditat", "Terfel", "cachorro cego", "gata guia", "gato e cachorro"]),
    "Billy": ("Ele não deixou a dona dormir. E ainda bem! 🐾",
              "De madrugada, o Billy subiu no peito da Sam e miou bem no ouvido dela. Logo ele, que nem gostava de colo. 🐾\n\n"
              "A Sam estava tendo um ataque do coração. Segundo os médicos, ela chegou ao hospital a tempo.\n\n"
              "O seu gato já acordou você no meio da noite? Conta nos comentários.\n\n"
              "Em caso de mal-estar, procure atendimento médico.",
              "#GatoHeroi #AmorDeGato", ["Billy", "gato salva dona", "gato acorda dona", "gato salvou vida"]),
    "Simon": ("O gato de rua que ganhou uma medalha de herói 🏅",
              "O Simon era um gatinho magrinho no porto de Hong Kong. Um marinheiro de 17 anos escondeu ele debaixo do uniforme e levou para o navio. ⚓\n\n"
              "Em 1949, o navio foi atacado e o Simon ficou ferido. Mesmo assim, ele voltou a caçar os ratos e salvou a comida da tripulação. "
              "É o único gato que recebeu a medalha Dickin.\n\n"
              "Que patente você daria para o Simon? Conta nos comentários.",
              "#GatoHeroi #GatoMarinheiro", ["Simon", "gato marinheiro", "medalha Dickin", "gato de navio", "HMS Amethyst"]),
    "Tommy": ("Esse gato ligou para a polícia? 📞",
              "O telefone da polícia tocou, mas ninguém falou nada. No apartamento, os policiais acharam o Gary caído no chão. E, do lado do telefone, só o Tommy. 📞\n\n"
              "Anos antes, o Gary tinha tentado ensinar o gato a pedir ajuda. Ninguém viu o Tommy ligar, mas o policial não achou outra explicação.\n\n"
              "E o seu gato, saberia pedir ajuda? Conta nos comentários.",
              "#GatoHeroi #GatoInteligente", ["Tommy", "gato liga para a polícia", "gato inteligente", "gato pede ajuda"]),
    "Thula": ("Ela quase não falava. Até chegar uma gatinha 💛",
              "A Iris é uma menina autista que ama pintar. Quando era pequena, ela quase não falava. Um dia, chegou a Thula. 💛\n\n"
              "A gata dormia com ela, ficava do lado dela e até pulou na água na hora do banho. Aos poucos, vieram as palavras.\n\n"
              "Qual amigo de quatro patas mudou a sua vida? Conta nos comentários.",
              "#Autismo #AmizadeDeGato", ["Thula", "Iris", "gata e menina", "autismo e gatos", "amizade com gato"]),
    "Faith": ("A gata sentiu o perigo e não saiu de perto do filhote 🐾",
              "Londres, 1940. A Faith morava numa igreja e, de repente, levou o filhote para o porão. O padre trouxe de volta. Ela desceu de novo. 🐾\n\n"
              "Dias depois, as bombas caíram e a igreja pegou fogo. No cantinho do porão, a Faith protegeu o filhote a noite inteira. Os dois saíram sem nenhum arranhão.\n\n"
              "O que será que ela sentiu? Conta nos comentários.",
              "#GatoHeroi #MaeGata", ["Faith", "gata da igreja", "gata protege filhote", "mãe gata", "Londres 1940"]),
}


def main():
    indice = RAIZ / "Publicacao-PT/episodios.json"
    itens = json.loads(indice.read_text(encoding="utf8"))
    for n, (nome, (titulo, texto, hashtags, tags)) in enumerate(TEXTOS.items(), 1):
        rel = f"Shorts-Herois/{n}-{nome}/V1/pt"
        pasta, fontes = RAIZ / rel, FONTES[nome.lower()]
        controle = json.loads((pasta / "controle.json").read_text(encoding="utf8"))
        if not controle["aprovado"]:
            raise SystemExit(f"{nome}: o controle do vídeo não passou")
        descricao = "\n\n".join([texto, FECHO, "Conheça a história\n" + "\n".join(fontes), f"#GatoDramaTV #HistoriaReal {hashtags} #Shorts"])
        ficha = dict(canal="GatoDrama", titulo=titulo, fontes=fontes, publicacao=dict(titulo=titulo, descricao=descricao, tags=tags + COMUNS),
                     qc=dict(duracoes=[round(controle["duracao_video"], 2)]))
        (pasta / "ficha.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        numero = PRIMEIRO + n - 1
        item = dict(numero=numero, nome=nome, pasta=rel, video="video.mp4", capa=f"{rel}/{numero}-{nome}-Scarlett.png")
        antes = next((i for i in itens if i["numero"] == numero), None)
        if antes and antes["pasta"] != rel:
            raise SystemExit(f"o número {numero} já é de {antes['nome']}")
        itens = [i for i in itens if i["numero"] != numero] + [item]
        print(numero, nome, len(titulo), "letras no título;", len(", ".join(tags + COMUNS)), "nas tags;", len(descricao), "na descrição")
    itens.sort(key=lambda i: i["numero"])
    indice.write_text(json.dumps(itens, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
