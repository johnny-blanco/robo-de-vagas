# Robô de vagas remotas

**Português** | [English](#remote-job-bot)

Um robô em Python que busca vagas remotas em três sites, separa as que aceitam quem mora no Brasil e salva tudo em uma planilha do Excel.

## Objetivo

Ajudar quem mora no Brasil a encontrar trabalho remoto com menos tempo de busca. O robô reúne as vagas em um só lugar e mostra quais aceitam o Brasil. A pessoa só precisa ler as melhores e decidir onde se candidatar.

Ele não se candidata a nenhuma vaga: a escolha continua sendo da pessoa.

Também é um projeto de estudo, criado para aprender automação com Python na prática.

## O problema

Muitas vagas "remotas" só aceitam pessoas de certos países. Descobrir isso abrindo vaga por vaga, em vários sites, é lento e repetitivo.

## A solução

O robô faz esta parte do trabalho:

1. **Busca** vagas em APIs públicas. Não faz raspagem de páginas.
2. **Filtra** por palavras-chave: automation, n8n, Zapier, Make, AI, no-code, data e operations. Quatro delas também valem em português: automação, IA, dados e operações.
3. **Classifica** cada vaga e escreve o motivo:
   - **Aceita Brasil:** Brasil, América Latina, América do Sul ou mundo todo.
   - **Não aceita:** só outros países ou regiões.
   - **Verificar:** qualquer dúvida, como local vazio ou descrição que contradiz o local.
4. **Salva** no Excel, com uma aba para cada classificação. Meio período, freelance e contrato ficam no topo.
5. **Não repete** vagas já salvas, nem a mesma vaga vinda de fontes diferentes.
6. **Continua** se uma fonte falhar e registra o erro em `erros.log`.

Exemplo da planilha, com vagas fictícias e só algumas das 10 colunas:

| Título | Local aceito | Tipo | Classificação | Motivo |
|---|---|---|---|---|
| Automation Specialist | LATAM | Contract | Aceita Brasil | O local inclui: latam |
| Data Analyst | US Only | Full-Time | Não aceita | O local é restrito a: US Only |
| AI Assistant | Não informado | Part-Time | Verificar | A vaga não informa o local aceito |

## Resultado

Números medidos em uma execução real, em 23/12/2026:

| Fonte | Recebidas | Com palavras-chave | Aceita Brasil | Verificar | Não aceita |
|---|---|---|---|---|---|
| Jobicy | 95 | 14 | 14 | 0 | 0 |
| Himalayas | 181 | 98 | 97 | 1 | 0 |
| Remote OK | 100 | 17 | 0 | 0 | 17 |
| **Total** | **376** | **129** | **111** | **1** | **17** |

- A execução levou **25 segundos**.
- **54** das 129 vagas são de meio período, freelance ou contrato.
- Ao rodar de novo em seguida, **nenhuma** vaga se repetiu.
- **34** testes automáticos passam.

Jobicy e Himalayas já são consultadas com filtro de Brasil. O Remote OK não tem esse filtro na API, por isso as vagas "Não aceita" vieram dele.

## Ferramentas

- **Python 3.12**
- **requests:** acessa as APIs
- **openpyxl:** lê e cria a planilha
- **unittest:** testes automáticos, já vem com o Python
- **Claude Code:** assistente de IA usado para escrever o código e os testes

## Como usar (Windows)

1. Instale o [Python](https://www.python.org/downloads/) 3.12 ou mais novo e marque a opção **Add python.exe to PATH**.
2. Baixe este projeto: botão **Code → Download ZIP**. Depois, extraia a pasta.
3. Dê dois cliques em **`rodar.bat`**. Na primeira vez, ele também instala o que falta.

O resultado fica em `vagas.xlsx`. Feche o Excel antes de rodar de novo.

A planilha tem uma aba **"Como usar"** com o passo a passo e o que você pode mudar nela.

Se preferir usar o PowerShell, dentro da pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe robo.py
```

Os dois primeiros comandos são só para a primeira vez.

Para rodar os testes:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s testes -t .
```

## Arquivos

| Arquivo | O que faz |
|---|---|
| `rodar.bat` | Roda o robô com dois cliques. |
| `robo.py` | Junta todas as partes. É o programa principal. |
| `fontes/` | Um arquivo para cada site, mais as funções em comum. |
| `palavras.py` | Procura as palavras-chave. |
| `classificacao.py` | Decide se a vaga aceita o Brasil e explica o motivo. |
| `prioridade.py` | Encontra meio período, freelance e contrato. |
| `planilha.py` | Lê, ordena e salva o Excel. |
| `guia.py` | Textos da aba "Como usar". |
| `testes/` | Testes que não usam a internet. |

## Fontes e limites

- As vagas são da [Jobicy](https://jobicy.com), da [Himalayas](https://himalayas.app) e do [Remote OK](https://remoteok.com). Cada linha guarda o nome da fonte e o link original.
- O uso é pessoal. A planilha com as vagas não faz parte deste repositório.
- A Jobicy pede no máximo uma consulta automática por hora.
- O Dynamite Jobs ficou de fora: não encontrei API pública nem RSS.
- O robô não traz todas as vagas de cada site, só as recentes que as buscas devolvem.
- A classificação usa regras de texto e pode errar. Leia a vaga antes de se candidatar.
- Vagas já salvas continuam na planilha mesmo depois de encerradas.

---

# Remote job bot

[Português](#robô-de-vagas-remotas) | **English**

A Python bot that searches three websites for remote jobs, finds the ones open to people living in Brazil, and saves everything to an Excel spreadsheet.

## Goal

Help people living in Brazil find remote work with less time spent searching. The bot gathers jobs in one place and shows which ones accept Brazil. The person only has to read the best ones and decide where to apply.

It does not apply to any job: the choice stays with the person.

It is also a study project, created to learn automation with Python in practice.

## The problem

Many "remote" jobs only accept people from certain countries. Finding that out by opening jobs one by one, on several websites, is slow and repetitive.

## The solution

The bot handles this part of the work:

1. **Searches** public APIs. It does not scrape web pages.
2. **Filters** by keyword: automation, n8n, Zapier, Make, AI, no-code, data and operations. Four of them also match in Portuguese.
3. **Classifies** each job and writes down the reason:
   - **Aceita Brasil** (accepts Brazil): Brazil, Latin America, South America or worldwide.
   - **Não aceita** (does not accept): only other countries or regions.
   - **Verificar** (check): any doubt, such as an empty location or a description that contradicts it.
4. **Saves** to Excel, with one sheet per classification. Part-time, freelance and contract jobs go to the top.
5. **Skips** jobs that were already saved, and the same job coming from different sources.
6. **Keeps going** if a source fails, and logs the error to `erros.log`.

Spreadsheet example, with made-up jobs and only some of the 10 columns:

| Title | Accepted location | Type | Classification | Reason |
|---|---|---|---|---|
| Automation Specialist | LATAM | Contract | Accepts Brazil | Location includes: latam |
| Data Analyst | US Only | Full-Time | Does not accept | Location restricted to: US Only |
| AI Assistant | Not provided | Part-Time | Check | The job does not state a location |

The real spreadsheet is in Portuguese.

## Results

Numbers measured in a real run on December 23, 2026:

| Source | Received | Matching keywords | Accepts Brazil | Check | Does not accept |
|---|---|---|---|---|---|
| Jobicy | 95 | 14 | 14 | 0 | 0 |
| Himalayas | 181 | 98 | 97 | 1 | 0 |
| Remote OK | 100 | 17 | 0 | 0 | 17 |
| **Total** | **376** | **129** | **111** | **1** | **17** |

- The run took **25 seconds**.
- **54** of the 129 jobs are part-time, freelance or contract.
- Running it again right after added **no** repeated jobs.
- **34** automated tests pass.

Jobicy and Himalayas are already queried with a Brazil filter. The Remote OK API has no such filter, which is why the "does not accept" jobs came from there.

## Tools

- **Python 3.12**
- **requests:** calls the APIs
- **openpyxl:** reads and writes the spreadsheet
- **unittest:** automated tests, included with Python
- **Claude Code:** AI assistant used to write the code and the tests

## How to use (Windows)

1. Install [Python](https://www.python.org/downloads/) 3.12 or newer and check **Add python.exe to PATH**.
2. Download this project: **Code → Download ZIP**. Then extract the folder.
3. Double-click **`rodar.bat`**. The first time, it also installs what is missing.

The result is saved to `vagas.xlsx`. Close Excel before running again.

The spreadsheet has a **"Como usar"** (how to use) sheet with step-by-step instructions, in Portuguese.

If you prefer PowerShell, inside the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe robo.py
```

The first two commands are only needed once.

To run the tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s testes -t .
```

## Files

| File | What it does |
|---|---|
| `rodar.bat` | Runs the bot with a double-click. |
| `robo.py` | Connects all the parts. This is the main program. |
| `fontes/` | One file per website, plus shared functions. |
| `palavras.py` | Looks for the keywords. |
| `classificacao.py` | Decides whether the job accepts Brazil and explains why. |
| `prioridade.py` | Finds part-time, freelance and contract jobs. |
| `planilha.py` | Reads, sorts and saves the Excel file. |
| `guia.py` | Text for the "Como usar" sheet. |
| `testes/` | Tests that do not use the internet. |

## Sources and limits

- Jobs come from [Jobicy](https://jobicy.com), [Himalayas](https://himalayas.app) and [Remote OK](https://remoteok.com). Each row keeps the source name and the original link.
- It is for personal use. The spreadsheet with the jobs is not part of this repository.
- Jobicy asks for at most one automated query per hour.
- Dynamite Jobs was left out: I found no public API or RSS feed.
- The bot does not fetch every job on each website, only the recent ones returned by its searches.
- Classification uses text rules and can be wrong. Read the job post before applying.
- Saved jobs stay in the spreadsheet even after they close.
