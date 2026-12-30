"""Os oito shorts dos heróis em inglês, para o Kitty Drama TV. Aqui muda só o texto: uma fala em inglês para cada fala em português.
Usado por herois_shorts.py quando SHORTS_IDIOMA=en."""
from bebes_roteiro import montar

IDIOMA, ID, DURACAO_MAX = "en", "hero-cats", 900
TOM, ALVO = 119, 13.9  # Alba 24L, medidas da versão em inglês dos gatos e bebês
CAPITULOS = []  # herois_shorts.py coloca aqui o short da vez
FALAS = {
    "homer": ("The burglar picked the wrong house", [
        "A burglar broke into|the wrong house.", "The one at home|was a blind cat.", "His name is Homer.",
        "Homer learned his whole home|by sound and by smell.", "One night, a noise|woke up his owner.", "It was Homer,|and he was growling.",
        "But Homer|never growled.", "She turned on the light.", "And a man was standing|at the foot of her bed.", "She picked up the phone.",
        "And the man said:|don't do that.", "That was his mistake.", "Because Homer couldn't see,|but he could hear very well.",
        "From the voice, he knew|exactly where the burglar was.", "And he jumped right at him!", "The man ran away.|And the cat went after him.",
        "So, who's afraid|of a blind cat now?"]),
    "smudge": ("The cat who became a security guard", [
        "This cat became|a little boy's security guard.", "Smudge was a very|easygoing cat.", "He lived with Ethan,|who was five years old.",
        "One day, Ethan was playing ball|in front of the house.", "And Smudge was resting|under the car.", "Then some bigger boys|showed up.",
        "And one of them pushed Ethan|to the ground.", "Guess who saw everything?", "That's right. Smudge.",
        "He shot out from under the car|like a rocket.", "And he jumped right|on the bully's chest.", "The boy got a huge scare,|and he ran off crying.",
        "The others ran after him.", "Ever since that day, Smudge sleeps|at Ethan's bedroom door.", "Nobody gets past him.",
        "With a brother like that,|who needs a bodyguard?"]),
    "pwditat": ("The cat who became a blind dog's guide", [
        "A blind dog|got his own guide cat.", "Terfel was eight years old,|and he had lost his sight.", "When he tried to walk around,|he bumped into everything.",
        "So Terfel gave up.", "He spent all day in his basket.|He didn't want to get out.", "Until a stray cat|showed up at the door.",
        "Would they get along?", "The cat went straight|to his basket.", "It was like she knew|that he couldn't see.",
        "With her little paws,|she got Terfel out of his basket.", "And she led him, step by step,|all the way to the garden.", "Her name is Pwditat.",
        "And from then on,|she was his eyes.", "The two were always together.|They even slept side by side.", "Not every hero|fights a burglar.",
        "Some heroes|show you the way."]),
    "billy": ("The cat who wouldn't let his owner sleep", [
        "This cat wouldn't let his owner|go back to sleep.", "Billy was seven years old,|and very independent.", "Cuddles?|That was not his thing.",
        "One night, his owner, Sam,|went to bed feeling fine.", "Late at night, she woke up|with a weight on her chest.", "It was Billy.",
        "He was meowing loudly,|right in her ear.", "Sam was sweating a lot,|and she could barely move.", "What was going on?", "It was a heart attack.",
        "Doctors said she got|to the hospital in time.", "Three days later,|Sam came back home.", "And Billy?|He kept his distance for hours.",
        "He only cares about one thing:|dinner time."]),
    "simon": ("The stray cat who won a medal", [
        "This stray cat won|a hero's medal.", "In 1948, he was a skinny cat|at the port of Hong Kong.", "A seventeen-year-old sailor|felt sorry for him.",
        "So he hid the cat|under his uniform.", "And that's how Simon moved|onto a navy ship.", "Soon, he even had a job:|catching rats.",
        "But in April of 1949,|the ship was attacked.", "Simon was badly hurt.", "The ship was trapped on the river,|and food was running low.",
        "Even worse,|the rats were eating it all.", "Even with his injuries,|Simon hunted every day.", "And he saved|the crew's food.",
        "To this day, he's the only cat|to ever receive that honor.", "A little stray cat,|with a sailor's honors."]),
    "tommy": ("Did this cat call the police?", [
        "One night in December,|the police got a call.", "But on the other end, silence.", "So the officers went|to the apartment.",
        "There, they found Gary|on his bedroom floor.", "He used a wheelchair,|and he couldn't get up.", "So who made the call?",
        "Next to the phone,|there was only a cat.", "It was Tommy,|looking completely innocent.", "Then Gary told them a secret.",
        "Years earlier, he had tried|to teach the cat to call for help.", "But he never knew|if Tommy had learned it.", "The officer admitted|that it sounded strange.",
        "But he couldn't find|any other explanation.", "What about your cat?|Would they call for help?"]),
    "thula": ("The cat who helped a little girl speak", [
        "When she was little,|she barely spoke.", "Iris is an autistic girl|who loves to paint.", "Then one day,|a little box arrived.",
        "It was Thula,|a very fluffy kitten.", "The kitten climbed out|and went straight to Iris's lap.", "And they slept side by side|from the very first night.",
        "But there was one problem:|bath time.", "Iris didn't like it|at all.", "So Thula jumped in the water!", "Little by little,|Iris stopped being afraid.",
        "One day, on the couch,|the girl looked at the cat.", "And she told the cat to sit.", "And Thula sat.", "After those words,|many more came.",
        "Thula never faced any danger.|But she changed Iris's life."]),
    "faith": ("The cat who stayed by his side", [
        "This cat sensed|something was wrong.", "Her name was Faith,|and she lived in a church.", "But in September of 1940,|Faith became restless.",
        "She picked up her kitten|and took him to the basement.", "The priest brought him back up.", "But the cat didn't give up.",
        "In the end, the priest took|their basket downstairs.", "Days later,|bombs fell on the city.", "And the church caught fire.",
        "A firefighter said|no one had survived.", "But the priest went in|to look for the cat.", "And he heard a meow,|a very faint one.",
        "In a corner of the basement,|there was Faith.", "She had protected her kitten|all night long.", "And neither of them|had a single scratch.",
        "Years later, Faith received|a silver medal.", "For the courage|to stay by his side."]),
}
CHAMADAS = {
    "homer": ["THE WRONG|HOUSE", "A BLIND|CAT", "THIS IS|HOMER", "BY SOUND|AND SMELL", "A STRANGE|NOISE", "HE WAS|GROWLING", "SOMETHING|WAS WRONG", "SHE TURNED ON|THE LIGHT",
              "A STRANGER|IN THE ROOM!", "TIME TO|CALL FOR HELP", "DON'T|DO THAT!", "THE BURGLAR'S|MISTAKE", "SUPERHERO|EARS", "JUST FROM|THE VOICE", "HOMER'S|BIG JUMP!",
              "RUN,|BURGLAR!", "WHO'S|AFRAID NOW?"],
    "smudge": ["THE SECURITY|CAT", "THIS IS|SMUDGE", "AND THIS|IS ETHAN", "PLAYING BALL|OUTSIDE", "A CAT|NAP", "THE BIG KIDS|SHOWED UP", "A BIG|PUSH", "WHO|SAW IT?", "THERE|HE IS!",
               "LIKE A|ROCKET!", "SMUDGE'S|BIG JUMP!", "WHAT A|SCARE!", "THEY ALL|RAN AWAY", "ON GUARD|AT THE DOOR", "NOBODY|GETS PAST", "MY BROTHER,|MY HERO"],
    "pwditat": ["A GUIDE|CAT!", "THIS IS|TERFEL", "HE BUMPED INTO|EVERYTHING", "HE|GAVE UP", "ALL DAY|IN HIS BASKET", "A VISITOR|AT THE DOOR", "WILL IT|WORK?", "STRAIGHT TO|THE BASKET",
                "DID SHE|KNOW?", "COME|WITH ME!", "STEP|BY STEP", "THIS IS|PWDITAT", "SHE WAS|HIS EYES", "ALWAYS|TOGETHER", "ANOTHER KIND|OF HERO", "SHE LEADS|THE WAY"],
    "billy": ["NO SLEEP|TONIGHT!", "THIS IS|BILLY", "CUDDLES?|NO WAY", "JUST A|NORMAL NIGHT", "A WEIGHT|ON HER CHEST", "IT WAS|BILLY!", "WAKE UP,|SAM!", "SOMETHING|WAS WRONG", "WHAT|WAS IT?",
              "IT WAS|HER HEART", "JUST|IN TIME", "BACK|HOME", "AND|BILLY?", "DINNER|TIME!"],
    "simon": ["A HERO'S|MEDAL", "HONG KONG,|1948", "A NEW|FRIEND", "A HIDDEN|CAT", "SIMON,|THE SAILOR", "THE RAT|CATCHER", "THE SHIP|WAS ATTACKED", "SIMON|WAS HURT", "TRAPPED ON|THE RIVER",
              "THE RATS|ATE IT ALL", "BACK|TO WORK", "FOOD|SAVED!", "THE ONLY|CAT", "A SAILOR'S|HONORS"],
    "tommy": ["DID A CAT CALL|THE POLICE?", "JUST|SILENCE", "THE POLICE|ARRIVED", "GARY|FELL", "HE NEEDED|HELP", "WHO|CALLED?", "JUST|A CAT", "THIS IS|TOMMY", "A|SECRET", "PHONE|LESSONS",
              "DID HE|LEARN IT?", "HOW|STRANGE", "IT HAD|TO BE HIM", "AND|YOUR CAT?"],
    "thula": ["SHE BARELY|SPOKE", "THIS IS|IRIS", "A|SURPRISE", "THIS IS|THULA", "STRAIGHT TO|HER LAP", "FRIENDS FROM|DAY ONE", "IT'S|BATH TIME", "A BATH?|NO!", "SPLASH!|SPLASH!", "NOT AFRAID|ANYMORE",
              "ONE DAY,|ON THE COUCH", "SIT,|CAT!", "SHE|SAT!", "MORE AND|MORE WORDS", "A FRIENDSHIP THAT|CHANGED IT ALL"],
    "faith": ["SOMETHING|WAS WRONG", "FAITH,|THE CHURCH CAT", "LONDON,|1940", "DOWN TO|THE BASEMENT", "BACK UP|AGAIN", "SHE DIDN'T|GIVE UP", "THE BASKET|WENT DOWN", "THE BOMBS|FELL", "THE CHURCH|CAUGHT FIRE",
              "NO|SURVIVORS?", "HE WENT|LOOKING", "A FAINT|MEOW", "HE FOUND|FAITH!", "ALL NIGHT|LONG", "NOT A|SCRATCH!", "A SILVER|MEDAL", "A MOTHER'S|COURAGE"],
}
# Escrita na tela -> escrita em inglês. Quem não está aqui aparece igual nos dois idiomas.
LETREIROS = {
    "CEGO": "BLIND", "Não faz isso!": "Don't do that!", "Ei, Ethan!": "Hey, Ethan!", "SEGURANÇA": "SECURITY", "GATO HERÓI": "HERO CAT", "8 ANOS": "AGE 8", "TUM!": "BUMP!",
    "GATA-GUIA!": "GUIDE CAT!", "MIAU!": "MEOW!", "PSIU!": "SHHH!", "ARROZ": "RICE", "CHÁ": "TEA", "PÃO": "BREAD", "FARINHA": "FLOUR", "COMIDA SALVA!": "FOOD SAVED!",
    "O ÚNICO GATO": "THE ONLY CAT", "Alô?": "Hello?", "Ninguém atende...": "No answer...", "POLÍCIA": "POLICE", "Não!": "No!", "Senta, gata.": "Sit, cat.", "FAITH = FÉ": "FAITH",
    "miau...": "meow...", "Quero suco!": "I want juice!", "Vamos brincar?": "Wanna play?", "CORAGEM": "COURAGE", "@GatoDramaTV": "@KittyDramaTV", "HISTÓRIA REAL": "TRUE STORY", "Inscreva-se no": "Subscribe to", "GatoDramaTV": "Kitty Drama TV",
}
NOMES = {"Pwditat": "Puddytat", "Thula": "Toola", "Terfel": "Tervel"}
DITAS = {
    "In 1948, he was a skinny cat|at the port of Hong Kong.": "In nineteen forty-eight, he was a skinny cat at the port of Hong Kong.",
    "But in April of 1949,|the ship was attacked.": "But in April of nineteen forty-nine, the ship was attacked.",
    "But in September of 1940,|Faith became restless.": "But in September of nineteen forty, Faith became restless.",
}
LEITURAS = {}


def cenas():
    return montar(CAPITULOS, DITAS, "en")
