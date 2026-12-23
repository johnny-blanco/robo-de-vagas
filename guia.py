"""Textos da aba "Como usar" da planilha.

Para mudar as instruções, edite este arquivo, e não a planilha:
o robô refaz a aba a cada execução.
"""

NOME_DA_ABA = "Como usar"

TITULO = "Como usar o robô de vagas"

# Cada seção tem um título e uma lista de linhas: (rótulo, explicação).
SECOES = [
    ("Como rodar o robô", [
        ("Passo 1", "Salve e feche esta planilha. Com ela aberta, o robô não consegue salvar."),
        ("Passo 2", "Abra a pasta do projeto, onde está o arquivo robo.py."),
        ("Passo 3", "Clique na barra de endereço no alto da janela, apague o texto, "
                    "digite powershell e aperte Enter. Uma janela de comandos vai abrir."),
        ("Passo 4", "Copie o comando abaixo, cole na janela e aperte Enter:"),
        ("Comando", r".\.venv\Scripts\python.exe robo.py"),
        ("Passo 5", "Espere cerca de 30 segundos, até aparecer o resumo com as vagas novas."),
        ("Passo 6", "Abra a planilha vagas.xlsx de novo."),
        ("Quando", "Uma vez por dia é suficiente. Não rode mais de uma vez por hora."),
    ]),
    ("Primeira vez neste computador", [
        ("Antes", "Instale o Python 3.12 ou mais novo (python.org). Depois, na mesma janela "
                  "de comandos, rode uma vez os dois comandos abaixo, um de cada vez:"),
        ("Comando 1", "python -m venv .venv"),
        ("Comando 2", r".\.venv\Scripts\python.exe -m pip install -r requirements.txt"),
    ]),
    ("O que tem em cada aba", [
        ("Aceita Brasil", "Vagas abertas para quem mora no Brasil. Comece por aqui."),
        ("Verificar", "O robô ficou em dúvida. Leia a vaga antes de decidir."),
        ("Não aceita", "Vagas só para outros países ou regiões."),
        ("Linhas verdes", "Meio período, freelance ou contrato. Ficam sempre no topo."),
    ]),
    ("O que você pode mudar", [
        ("Pode", "Criar colunas à direita, como Anotações. O texto continua lá."),
        ("Pode", "Trocar a classificação de uma vaga. Ela muda de aba na próxima execução."),
        ("Não apague", "Linhas de vagas. O robô traria a vaga de volta. "
                       "Troque a classificação para Não aceita."),
        ("Não mude", "O nome das abas e das 10 colunas originais."),
        ("Atenção", "Cores e formatos feitos à mão se perdem, e esta aba é refeita "
                    "a cada execução. Escreva suas anotações nas abas de vagas."),
    ]),
    ("Se algo der errado", [
        ("Feche o arquivo", "Se esta mensagem aparecer, feche o Excel e rode de novo."),
        ("Uma fonte falhou", "O robô continua com as outras. O motivo fica em erros.log."),
        ("Lembre-se", "A classificação pode errar. Leia a vaga antes de se candidatar."),
    ]),
]
