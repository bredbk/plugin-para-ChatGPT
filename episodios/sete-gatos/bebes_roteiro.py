"""Sete gatos que salvaram bebês: roteiro do primeiro episódio longo, na horizontal, em português.

Cada fala é (quadro, texto). O ``quadro`` é o plano desenhado em bebes_arte.py; falas seguidas com o mesmo
nome continuam o mesmo plano. O id de cada fala vem do texto: trocar uma frase regrava só ela.
"""
import hashlib
import re

from estudio.voz.texto import _por_extenso

FONTES = {
    "gatubela": ["https://www.eltiempo.com/bogota/gata-salvo-a-nino-de-caerse-por-unas-escaleras-en-bogota-431724",
                 "https://www.foxnews.com/world/cat-credited-with-saving-baby-from-falling-down-the-stairs"],
    "masha": ["https://www.themoscowtimes.com/archive/russian-cat-protects-abandoned-baby-while-meowing-for-help",
              "https://www.csmonitor.com/The-Culture/2015/0117/Kitty-compassion-Stray-cat-saves-homeless-baby-s-life-video"],
    "colonia": ["https://www.nbcnews.com/news/amp/wbna12356587",
                "https://www.rmf24.pl/fakty/news-niemcy-kot-uratowal-noworodka,nId,83877"],
    "spuds": ["https://www.rte.ie/entertainment/2022/0526/1301262-heroic-newry-cat-spuds-up-for-national-cat-award-in-uk/",
              "https://itv.com/news/utv/2022-08-02/how-rescue-cat-saved-family-of-six-from-tragedy"],
    "mumbai": ["https://euroweeklynews.com/2021/11/29/newborn-baby-abandoned-in-a-drain-and-saved-by-stray-cats/",
               "https://abc17news.com/news/national-world/cnn-asia-pacific/2021/11/18/baby-girl-found-in-drain-in-mumbai-discharged-from-hospital/"],
    "midnight": ["https://news.amomama.com/101938-hero-cat-saves-babys-life-by-screeching.html"],
    "pixie": ["https://melkshamnews.com/pixie-the-hero-cat-saves-the-life-of-choking-toddler/",
              "https://www.midweekherald.co.uk/news/20367649.nominations-open-cats-protection-awards/",
              "https://moderncat.com/articles/hero-cats/"],
}

CAPITULOS = [
    dict(id="abre", nome="", lugar="", humor="heroico", falas=[
        ("g_escada0", "Um bebê engatinha|em direção à escada."),
        ("g_escada0", "Não tem nenhum adulto por perto."),
        ("g_olho", "Por perto, só uma gata."),
        ("g_olho", "E ela resolve agir."),
        ("turma", "Hoje, você vai conhecer|sete histórias reais."),
        ("turma", "Todas de gatos|que salvaram bebês."),
        ("previa", "Tem gata no frio da Rússia,|tem gato no meio da fumaça."),
        ("previa", "E tem até um miado|na babá eletrônica."),
        ("turma", "Fica comigo até o fim,|que a última é de arrepiar."),
        ("segue", "Já segue a gente e deixe seu like|para ajudar o canal."),
    ]),
    dict(id="gatubela", nome="Gatúbela", lugar="Bogotá, Colômbia · 2019", humor="divertido", falas=[
        ("cartao", "História número um:|a Gatúbela, de Bogotá."),
        ("g_familia", "Ela foi adotada ainda filhote|por uma família da Colômbia."),
        ("g_familia", "Desde o começo,|era muito carinhosa."),
        ("g_berco", "Quando o Samuel nasceu,|a gata grudou nele."),
        ("g_berco", "Ela vigiava o sono do bebê."),
        ("g_berco", "E, às vezes, entrava no berço.|Os dois dormiam juntinhos."),
        ("g_festa", "Em outubro de 2019,|o Samuel fez um ano."),
        ("g_festa", "E ganhou de presente|um boneco gigante."),
        ("g_deposito", "Dez dias depois, às quatro da manhã,|os pais já estavam trabalhando."),
        ("g_deposito", "Eles tinham um depósito,|e o bebê foi junto."),
        ("g_cercado", "O Samuel dormia no cercadinho.|Só que ele acordou."),
        ("g_cercado", "E adivinha o que ele usou|como escada para fugir?"),
        ("g_foge", "O boneco gigante!"),
        ("g_foge", "Ele desceu até o chão|e saiu engatinhando."),
        ("g_olho", "No sofá, a Gatúbela|acompanhava tudo."),
        ("g_escada", "E o bebê foi direto|para a porta da escada."),
        ("g_escada", "Eram uns doze degraus."),
        ("g_escada", "Para um bebê,|é uma queda muito perigosa."),
        ("g_salto", "Foi aí que a gata pulou."),
        ("g_salto", "Primeiro, ela segurou o menino.|Depois, entrou na frente dele."),
        ("g_empurra", "E foi empurrando o bebê,|até ele ficar longe da escada."),
        ("g_empurra", "Tudo isso em poucos segundos."),
        ("g_camera", "A câmera de segurança|gravou tudo."),
        ("g_camera", "A mãe contou que, sem a gata,|o filho teria caído."),
        ("g_fim", "O vídeo correu o mundo.|E a Gatúbela virou heroína."),
        ("g_fim", "E o Samuel não se machucou."),
    ]),
    dict(id="masha", nome="Masha", lugar="Obninsk, Rússia · 2015", humor="emocionante", falas=[
        ("cartao", "História número dois:|a Masha, da Rússia."),
        ("m_predio", "A Masha não tinha dono.|Ela morava na entrada de um prédio."),
        ("m_predio", "Mas era querida|por todo mundo ali."),
        ("m_vizinhos", "Os moradores cuidavam dela|e sempre davam comida."),
        ("m_noite", "Em janeiro de 2015,|chegou uma noite muito fria."),
        ("m_noite", "Lá fora, a temperatura|ficou abaixo de zero."),
        ("m_noite", "Para um bebê,|esse frio é um grande perigo."),
        ("m_caixa", "E alguém deixou uma caixa|de papelão na entrada."),
        ("m_caixa", "A Masha foi olhar."),
        ("m_dentro", "Dentro da caixa,|tinha um bebê."),
        ("m_dentro", "Ele tinha poucos meses.|Do lado, fraldas e comida."),
        ("m_pensa", "O que uma gata de rua faz|numa hora dessas?"),
        ("m_abraco", "A Masha entrou na caixa."),
        ("m_abraco", "Deitou do lado do bebê|e esquentou ele com o corpo."),
        ("m_abraco", "Ela lambia o rostinho dele|e miava sem parar."),
        ("m_abraco", "E não saiu mais de perto."),
        ("m_vizinha", "Uma vizinha desceu|com o saco de lixo."),
        ("m_vizinha", "Ela conhecia bem a Masha|e estranhou aquele miado."),
        ("m_acha", "Chegou perto, olhou na caixa|e levou um susto."),
        ("m_acha", "A gata estava deitada|com um bebê."),
        ("m_ambulancia", "A ambulância chegou.|E levou o menino para o hospital."),
        ("m_ambulancia", "E a Masha foi atrás,|como quem quer se despedir."),
        ("m_medico", "Os médicos disseram|que o bebê estava saudável."),
        ("m_medico", "Teve gente querendo adotar o menino|e até a Masha."),
        ("m_fim", "E a Masha ganhou dos vizinhos|os petiscos preferidos dela."),
        ("m_fim", "Ela não tinha casa.|Mas tinha um coração enorme."),
    ]),
    dict(id="colonia", nome="O gato da porta", lugar="Colônia, Alemanha · 2006", humor="heroico", falas=[
        ("cartao", "História número três:|um gato da Alemanha."),
        ("c_nome", "O nome dele|nem saiu no jornal."),
        ("c_nome", "Mas a história dele|merece ser contada."),
        ("c_rua", "Foi na cidade de Colônia,|em abril de 2006."),
        ("c_rua", "No meio da noite, um recém-nascido|foi deixado na porta de uma casa."),
        ("c_porta", "Fazia quase zero grau."),
        ("c_dorme", "Lá dentro, todo mundo dormia."),
        ("c_dorme", "Ninguém ouviu nada."),
        ("c_porta", "E o bebê estava sozinho.|Quer dizer, quase sozinho."),
        ("c_mia", "Um gato apareceu|e começou a miar."),
        ("c_mia", "Miou alto. Miou mais alto.|E não parou."),
        ("c_dorme2", "E você? Levantaria da cama|por causa de um miado?"),
        ("c_dorme2", "O dono da casa levantou."),
        ("c_abre", "Ele abriu a porta para ver|que barulho era aquele."),
        ("c_abre", "E encontrou o bebê."),
        ("c_hospital", "Às cinco da manhã,|o menino já estava no hospital."),
        ("c_hospital", "Ele tinha passado frio,|mas nada de grave."),
        ("c_hospital", "Mais um pouco lá fora,|e o final seria outro."),
        ("c_fim", "E a polícia falou bem claro:|esse gato é um herói."),
        ("c_fim", "Um herói sem nome."),
    ]),
    dict(id="spuds", nome="Spuds", lugar="Newry, Irlanda do Norte · 2019", humor="divertido", falas=[
        ("cartao", "História número quatro:|o Spuds, da Irlanda do Norte."),
        ("s_rua", "O Spuds era um gato de rua|que ganhou uma família."),
        ("s_natal", "Na véspera de Natal de 2019,|a casa estava cheia."),
        ("s_natal", "Seis pessoas na casa,|com um bebê de uma semana."),
        ("s_forno", "O peru ficou no forno,|assando a noite inteira."),
        ("s_casa", "E todo mundo foi dormir."),
        ("s_casa", "As luzes se apagaram,|uma por uma."),
        ("s_fumaca", "Só que a gordura do peru|começou a pingar."),
        ("s_fumaca", "E a cozinha foi enchendo|de fumaça."),
        ("s_fumaca", "Quem está dormindo|nem sente o cheiro."),
        ("s_percebe", "Ninguém percebeu nada."),
        ("s_percebe", "Quer dizer, ninguém,|menos o Spuds."),
        ("s_corre", "Ele correu até o quarto|do Brendan, o dono dele."),
        ("s_pula", "Subiu na cama|e pulou no peito dele."),
        ("s_pula", "Pulou uma vez. Pulou outra.|E mais outra."),
        ("s_pula", "O que esse gato queria,|no meio da noite?"),
        ("s_ve", "O Brendan levantou|e viu a cozinha cheia de fumaça."),
        ("s_ve", "Aí ele entendeu tudo."),
        ("s_fora", "Todo mundo saiu de casa|a tempo."),
        ("s_fora", "Até o bebezinho."),
        ("s_fora", "Naquela noite,|o alarme foi um gato."),
        ("s_premio", "O Spuds foi finalista|de um prêmio nacional de gatos."),
        ("s_fim", "E, naquele Natal,|o melhor presente foi ele."),
    ]),
    dict(id="mumbai", nome="A turma de Mumbai", lugar="Mumbai, Índia · 2021", humor="emocionante", falas=[
        ("cartao", "História número cinco:|os gatos de Mumbai, na Índia."),
        ("u_turma", "Aqui não foi um gato só.|Foi uma turma inteira."),
        ("u_rua", "Era um domingo|de novembro de 2021."),
        ("u_rua", "Vários gatos de rua|se juntaram no mesmo lugar."),
        ("u_bueiro", "Eles olhavam para um bueiro|e miavam sem parar."),
        ("u_bueiro", "E nenhum deles ia embora."),
        ("u_gente", "Os moradores estranharam."),
        ("u_gente", "E você sabe o que tinha ali?"),
        ("u_choro", "E aí veio um choro|lá de dentro."),
        ("u_choro", "Era uma menina|recém-nascida."),
        ("u_policia", "Os vizinhos chamaram a polícia."),
        ("u_policia", "Quem veio foi uma equipe|comandada por mulheres."),
        ("u_resgate", "Com todo o cuidado,|elas tiraram a menina dali."),
        ("u_resgate", "Ela estava molhada e gelada."),
        ("u_resgate", "Mas estava viva."),
        ("u_hospital", "De lá, foi para o hospital."),
        ("u_hospital", "Dias depois, a menina teve alta|e foi para um lugar seguro."),
        ("u_fim", "A história correu o mundo.|Saiu em vários jornais."),
        ("u_fim", "E tudo começou|com o miado de uma turma de rua."),
    ]),
    dict(id="midnight", nome="Midnight", lugar="Kansas City, Estados Unidos", humor="heroico", falas=[
        ("cartao", "História número seis:|o Midnight, dos Estados Unidos."),
        ("n_rua", "Ele era um gato preto de rua."),
        ("n_rua", "Muita gente diz|que gato preto dá azar."),
        ("n_adota", "Um casal de Kansas City|levou ele para casa."),
        ("n_adota", "Os dois sonhavam|em ter um bebê."),
        ("n_bebe", "Depois que o gato chegou,|nasceu a Stacey."),
        ("n_bebe", "Para a mãe, o Midnight|era um amuleto da sorte."),
        ("n_sala", "Um dia, os avós|vieram visitar."),
        ("n_quarto", "A Stacey tinha seis semanas.|Ela dormia no quarto."),
        ("n_quarto", "Estava tudo calmo na casa."),
        ("n_chama", "E o Midnight começou|a chamar a mãe na sala."),
        ("n_chama", "Ela achou que era manha|e não deu bola."),
        ("n_corre", "Aí ele correu|para perto do berço."),
        ("n_corre", "Ele não ia desistir tão fácil."),
        ("n_baba", "E miou com toda a força|na babá eletrônica."),
        ("n_som", "Na sala, saiu um som|muito estranho."),
        ("n_som", "O aparelho tinha quebrado?"),
        ("n_ve", "A mãe foi lá ver."),
        ("n_ve", "A bebê mal conseguia|respirar."),
        ("n_hospital", "Eles correram para o hospital.|E chegaram a tempo."),
        ("n_hospital", "E a Stacey ficou bem."),
        ("n_tv", "A mãe contou essa história|num programa famoso de TV."),
        ("n_fim", "E você aí, ainda acha|que gato preto dá azar?"),
    ]),
    dict(id="pixie", nome="Pixie", lugar="Melksham, Inglaterra · 2016", humor="emocionante", falas=[
        ("cartao", "História número sete:|a Pixie, da Inglaterra."),
        ("p_amigas", "A Pixie e a April|eram melhores amigas."),
        ("p_amigas", "Uma não desgrudava da outra."),
        ("p_choro", "Se a menina chorava,|lá vinha a gata correndo."),
        ("p_choro", "E se esfregava nela|até o choro passar."),
        ("p_noite", "Numa noite de novembro,|a casa inteira dormia."),
        ("p_noite", "A April tinha um ano|e três meses."),
        ("p_corre", "De repente, a Pixie começou|a correr pelo corredor."),
        ("p_corre", "Ia e voltava.|Ia e voltava."),
        ("p_corre", "Ela não parava quieta."),
        ("p_cama", "A mãe tentou acalmar a gata,|para não acordar a menina."),
        ("p_cama", "Mas a Pixie subia na cama|e corria de volta para o quarto."),
        ("p_cama", "A gata queria mostrar|alguma coisa?"),
        ("p_segue", "A mãe foi atrás dela."),
        ("p_ve", "E a April estava engasgada,|sem conseguir respirar."),
        ("p_ve", "A mãe gritou pelo pai."),
        ("p_pai", "Ele bateu nas costas da menina,|várias vezes."),
        ("p_pai", "E saiu o que estava preso:|pedacinhos de uva."),
        ("p_alivio", "A April voltou a respirar."),
        ("p_alivio", "Só aí a Pixie sossegou."),
        ("p_vigia", "Os pais ficaram do lado da filha|por mais uma hora."),
        ("p_vigia", "Ninguém acreditava|no que tinha acontecido."),
        ("p_vigia", "Sem a insistência da gata,|o final podia ser outro."),
        ("p_premio", "Depois, ela ganhou um prêmio|de gata heroína."),
        ("p_fim", "E, em casa, é tratada|como uma rainha."),
    ]),
    dict(id="fecha", nome="", lugar="", humor="heroico", falas=[
        ("mapa", "Sete histórias,|sete lugares diferentes."),
        ("mapa", "E uma coisa em comum."),
        ("mapa", "Em cada uma delas,|um gato prestou atenção."),
        ("turma2", "Eles perceberam o perigo|antes de todo mundo."),
        ("turma2", "E não desistiram|até alguém aparecer."),
        ("recado", "Então, se o seu gato agir|muito diferente do normal,"),
        ("recado", "vale a pena|dar uma olhada."),
        ("recado", "Pode não ser nada.|Mas pode ser importante."),
        ("turma3", "E você?|Qual foi a sua favorita?"),
        ("turma3", "Conta aqui nos comentários."),
        ("turma3", "E se inscreve no canal.|Tem mais história chegando."),
        ("curte", "Deixe um like se quer mais|histórias como essa."),
    ]),
]
NOMES = {"Masha": "Mácha", "Spuds": "Spâds", "Midnight": "Midnáit", "Pixie": "Píxi", "Stacey": "Stêici",
         "April": "Êipril", "Brendan": "Brêndan", "Mumbai": "Mumbái"}
# Jeito de ditar, quando a leitura direta sai corrida. A legenda continua com o texto do roteiro.
DITAS = {"Deixe um like se quer mais|histórias como essa.": "Deixe um like, se quer mais histórias... como essa."}
LEITURAS = {"like": "láique"}  # sem isto o Rafael diz "li-que"


# Falas com o nome fixo: a leitura aprovada pela autora depende dele.
IDS = {"E você? Levantaria da cama|por causa de um miado?": "colonia-duvida"}


TITULO = "7 gatos que salvaram bebês | Histórias reais"
ID, DURACAO_MAX = "sete-gatos", 720
RESUMO = "Sete histórias reais de gatos que perceberam o perigo antes de todo mundo. Qual mexeu mais com você? Conta nos comentários."
NOTA = ("As cenas são ilustrações. A aparência do gato de Colônia e da turma de Mumbai foi imaginada.\nAs fotos da capa são ilustrativas e mostram gatos "
        "parecidos, não os das histórias. Fotos: Brunno Tozzo, Ana G Mendivil, Dana Bailey e Erdem Aydin, na Unsplash.")


def montar(capitulos, ditas, idioma="pt"):
    """Lista única de falas, no formato que o motor de voz lê. Vale para todos os episódios longos."""
    saida = []
    for cap in capitulos:
        for quadro, texto in cap["falas"]:
            c = dict(id=IDS.get(texto) or f"{cap['id']}-{hashlib.sha256(texto.encode()).hexdigest()[:6]}", capitulo=cap["id"], quadro=quadro,
                     texto={idioma: texto})
            if idioma == "pt" and re.search(r"\d{3,}", texto):
                c["pronuncia"] = {"pt": re.sub(r"\d{3,}", lambda m: min(_por_extenso(int(m[0]), "pt"), key=lambda x: ("entas" in x, x)), texto)}  # ano é masculino: "mil novecentos"
            if texto in ditas:
                c["pronuncia"] = {idioma: ditas[texto]}
            saida.append(c)
    return saida


def cenas():
    return montar(CAPITULOS, DITAS)
