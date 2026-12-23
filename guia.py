"""Textos da aba "Como usar" da planilha.

Para mudar as instruções, edite este arquivo, e não a planilha:
o robô refaz a aba a cada execução.
"""

NOME_DA_ABA = "Como usar"

TITULO = "Como usar o robô de vagas"

# Cada seção tem um título e uma lista de linhas: (rótulo, explicação).
SECOES = [
    ("Para que serve", [
        ("Objetivo", "Encontrar vagas remotas que aceitam quem mora no Brasil, "
                     "sem precisar abrir vaga por vaga em vários sites."),
        ("O que ele faz", "Busca vagas em três sites, separa as que aceitam o Brasil, explica "
                          "o motivo e junta tudo nesta planilha, sem repetir."),
        ("O que não faz", "Não se candidata por você. A escolha e a candidatura são suas."),
    ]),
    ("Como rodar o robô", [
        ("Passo 1", "Salve e feche esta planilha. Com ela aberta, o robô não consegue salvar."),
        ("Passo 2", "Abra a pasta do projeto e dê dois cliques no arquivo rodar.bat."),
        ("Passo 3", "Uma janela preta vai abrir. Espere cerca de 30 segundos, "
                    "até aparecer a palavra Pronto!"),
        ("Passo 4", "Aperte qualquer tecla para fechar a janela e abra a planilha de novo."),
        ("Quando", "Uma vez por dia é suficiente. Não rode mais de uma vez por hora."),
    ]),
    ("Primeira vez em outro computador", [
        ("Antes", "Instale o Python 3.12 ou mais novo (python.org) e marque a opção "
                  "Add python.exe to PATH."),
        ("Depois", "Dê dois cliques no rodar.bat. Ele instala o resto sozinho."),
    ]),
    ("Outra forma, pelo PowerShell", [
        ("Como abrir", "Na pasta do projeto, clique na barra de endereço, digite powershell "
                       "e aperte Enter. Depois, cole o comando:"),
        ("Comando", r".\.venv\Scripts\python.exe robo.py"),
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
