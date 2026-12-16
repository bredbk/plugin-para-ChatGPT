# GatoDrama TV • Masha em português

## Transferência
Extraia este ZIP em uma pasta nova no Windows x64 com Python 3.12. Copie do PC de origem C:\workspace\Vozes-RX580\s3 para a pasta s3 ao lado de voz.py. Basta copiar onnx inteiro e voice_styles\M1.json, cerca de 398 MB. Os pesos não estão no ZIP. O arquivo pesos.sha256 identifica as sete entradas esperadas. Não copie ambientes virtuais.

## PowerShell na pasta extraída
Execute uma linha por vez. Pare se alguma falhar. A instalação requer acesso aos pacotes. As versões são as observadas nos dois ambientes locais. Se alguma não estiver disponível, instale versões compatíveis e valide o resultado.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe verificar.py
    .\.venv\Scripts\python.exe voz.py
    .\.venv\Scripts\python.exe mix.py

Após a instalação, teste com a rede desligada. A saída é Masha-GatoDrama-M1-Trilha.mp4. Cada execução sobrescreve as saídas da pasta. O áudio anterior da base é descartado.

## Funcionamento
O MP4 de entrada contém a animação pronta de 60 s. voz.py lê 18 linhas de falas.txt em ordem. Supertonic gera fala em português usando ONNX Runtime CPU, estilo M1, semente 75 e oito iterações do estimador. O preditor define a duração, o codificador representa o texto, o estimador gera a representação acústica e o vocoder produz amostras. Cada frase começa em uma janela de 100 quadros. Se aparecer aviso de corte, encurte a frase e rode novamente. O limite é 3,085 s por frase. FFmpeg via imageio-ffmpeg normaliza a voz e copia a imagem. mix.py cria a trilha com NumPy e baixa o volume em 7 dB durante a fala. PyAV grava AAC mono a 48 kHz e copia H.264. Confira a indicação True de igualdade de vídeo, 1800 quadros e 60 segundos. Ouça o começo e o fim das frases.

## Renderização opcional
Para redesenhar a partir do código, faça uma cópia da pasta e nela execute antes de voz.py

    .\.venv\Scripts\python.exe gatos.py 1

O índice 1 escolhe Masha e sobrescreve Masha-Final.mp4 nessa cópia. Requer C:\Windows\Fonts\seguibl.ttf. Pillow desenha personagens, movimento e legendas. PyAV usa libx264. Esta renderização pode diferir da base arquivada. O SHA-256 dos pacotes H.264 da base arquivada é 232623885a78aa15e12f1af2aa85ee0f971d590d1332c2cbdd822ccfe4f54209.

## Outro episódio
Edite as falas, os textos visíveis e a programação de cenas em gatos.py, mantendo 18 blocos de 100 quadros a 30 fps ou adapte também os tempos em voz.py e mix.py. Trocar falas.txt sozinho mantém as imagens e legendas antigas. Para reutilizar a montagem com outra animação pronta, forneça um MP4 H.264 vertical de 60 s com o nome de entrada previsto. Pesquisa, roteiro, revisão e publicação ficam fora deste kit.
