"""Capas, títulos, descrições e tags dos oito shorts dos heróis em inglês. Grava a ficha.json de cada um; painel_kitty.py lê daqui.

Uso na raiz, com PYTHONPATH=motor, LONGO=herois e SHORTS_IDIOMA=en: tts/Scripts/python.exe motor/herois_shorts_en_textos.py [capas]
"""
import json
import sys
from pathlib import Path

from herois_roteiro import FONTES

PRIMEIRO = 48
COMUNS = ["KittyDrama", "hero cat", "hero cats", "true cat story", "cat stories", "cats", "animated stories", "true story"]
FECHO = "A true story retold in animation. Some scenes are dramatized."
MOTOR = "pocket-4.0.1-english_2026-09_24l-2n-23305fad273b37be7ff3b17770b80ce2e0e0aa5edf153ecfd6cf5217de6dd489"  # o perfil da Alba
VOZ = "Narration: Pocket TTS 24L · Alba (Kyutai), CC BY 4.0."
CAPAS = {
    "Homer": ("WRONG HOUSE,", "BURGLAR!"), "Smudge": ("THE CAT", "BODYGUARD"), "Pwditat": ("A GUIDE", "CAT?"), "Billy": ("HE WOULDN'T", "LET HER SLEEP"),
    "Simon": ("THE SAILOR", "CAT"), "Tommy": ("DID HE CALL", "THE POLICE?"), "Thula": ("HER BEST", "FRIEND"), "Faith": ("A MOTHER'S", "COURAGE"),
}
# nome: título, texto, hashtags da história, tags da história
TEXTOS = {
    "Homer": ("The burglar picked the wrong house: a blind cat was home 🐾",
              "Late at night, Homer's owner woke up to her cat growling. And Homer never growled. 🐾\n\n"
              "Homer was blind, but he could hear very well. When the burglar spoke, Homer knew exactly where he was. And he jumped!\n\n"
              "Would you be afraid of a blind cat? Tell me in the comments.",
              "#HeroCat #BlindCat", ["Homer", "Homer the blind cat", "blind cat", "cat vs burglar", "brave cat"]),
    "Smudge": ("The calmest cat in the house became a bodyguard 😼",
               "A bigger boy pushed Ethan, who was five years old. But Smudge was under the car, and he saw everything. 😼\n\n"
               "The easygoing cat shot out like a rocket and stood up for his friend. Ever since, he sleeps at Ethan's bedroom door.\n\n"
               "Does your cat look after your family too? Tell me in the comments.",
               "#HeroCat #CatAndKid", ["Smudge", "cat protects boy", "cat stops bully", "cat and kid"]),
    "Pwditat": ("A guide cat? She became a blind dog's eyes 🐾",
                "Terfel lost his sight and spent all day in his basket. Then a stray cat showed up at the door. 🐾\n\n"
                "Pwditat got him out of his basket with her little paws and led him, step by step, to the garden. The two were always together.\n\n"
                "Have you ever seen a guide cat? Tell me in the comments.",
                "#CatAndDog #GuideCat", ["Pwditat", "Terfel", "blind dog", "guide cat", "cat and dog"]),
    "Billy": ("He wouldn't let his owner sleep. Thank goodness! 🐾",
              "In the middle of the night, Billy climbed onto Sam's chest and meowed right in her ear. And he didn't even like cuddles. 🐾\n\n"
              "Sam was having a heart attack. Doctors said she got to the hospital in time.\n\n"
              "Has your cat ever woken you up at night? Tell me in the comments.\n\n"
              "If you feel unwell, get medical help.",
              "#HeroCat #CatLove", ["Billy", "cat saves owner", "cat wakes owner", "cat saved her life"]),
    "Simon": ("The stray cat who won a hero's medal 🏅",
              "Simon was a skinny cat at the port of Hong Kong. A seventeen-year-old sailor hid him under his uniform and took him to the ship. ⚓\n\n"
              "In 1949, the ship was attacked and Simon was hurt. Even so, he went back to hunting rats and saved the crew's food. "
              "He is the only cat to ever receive the Dickin Medal.\n\n"
              "What rank would you give Simon? Tell me in the comments.",
              "#HeroCat #ShipsCat", ["Simon", "ship's cat", "Dickin Medal", "sailor cat", "HMS Amethyst"]),
    "Tommy": ("Did this cat call the police? 📞",
              "The police got a call, but nobody spoke. At the apartment, officers found Gary on the floor. And next to the phone, only Tommy. 📞\n\n"
              "Years earlier, Gary had tried to teach his cat to call for help. Nobody saw Tommy do it, but the officer couldn't find any other explanation.\n\n"
              "Would your cat call for help? Tell me in the comments.",
              "#HeroCat #SmartCat", ["Tommy", "cat calls police", "cat calls 911", "smart cat"]),
    "Thula": ("She barely spoke. Then a kitten arrived 💛",
              "Iris is an autistic girl who loves to paint. When she was little, she barely spoke. One day, Thula arrived. 💛\n\n"
              "The cat slept beside her, stayed by her side, and even jumped in the water at bath time. Little by little, the words came.\n\n"
              "Which four-legged friend changed your life? Tell me in the comments.",
              "#Autism #CatFriendship", ["Thula", "Iris", "cat and girl", "autism and cats", "cat friendship"]),
    "Faith": ("She sensed danger and never left her kitten 🐾",
              "London, 1940. Faith lived in a church. One day, she carried her kitten down to the basement. The priest brought him back up. She went down again. 🐾\n\n"
              "Days later, the bombs fell and the church caught fire. In a corner of the basement, Faith protected her kitten all night long. Neither of them had a scratch.\n\n"
              "What do you think she felt? Tell me in the comments.",
              "#HeroCat #MotherCat", ["Faith", "church cat", "cat protects kitten", "mother cat", "London 1940"]),
}


def pasta(nome):
    return Path("saidas/Shorts-Herois") / f"{list(TEXTOS).index(nome) + 1}-{nome}/EN-V1/en"


def capas():
    import herois_en_arte  # noqa: F401  troca o que está escrito no desenho
    import herois_shorts_capa as c
    for nome, (a, b) in CAPAS.items():
        alvo = pasta(nome) / f"{nome}-Scarlett.png"
        alvo.parent.mkdir(parents=True, exist_ok=True)
        c.CAPAS[nome.lower()] = (a, b, *c.CAPAS[nome.lower()][2:])
        c.capa(nome.lower()).save(alvo)


def fichas():
    for nome, (titulo, texto, hashtags, tags) in TEXTOS.items():
        p, fontes = pasta(nome), FONTES[nome.lower()]
        controle = json.loads((p / "controle.json").read_text(encoding="utf8"))
        if not controle["aprovado"]:
            raise SystemExit(f"{nome}: o controle do vídeo não passou")
        descricao = "\n\n".join([texto, FECHO, "Sources\n" + "\n".join(fontes), VOZ, f"#KittyDrama #TrueStory {hashtags} #Shorts"])
        assert len(titulo) <= 100 and len(descricao) <= 5000 and len(", ".join(tags + COMUNS)) <= 480, nome
        ficha = dict(canal="KittyDrama", titulo=titulo, fontes=fontes, motor=MOTOR, publicacao=dict(titulo=titulo, descricao=descricao, tags=tags + COMUNS),
                     qc=dict(aprovado=True, duracoes=[round(controle["duracao_video"], 2)]))
        (p / "ficha.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        (p / "post-EN.txt").write_text(f"{titulo}\n\n{descricao}\n\nTags\n{', '.join(tags + COMUNS)}\n", encoding="utf8")


if __name__ == "__main__":
    capas() if "capas" in sys.argv[1:] else fichas()
