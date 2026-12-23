"""Lê e salva as vagas no Excel, com uma aba para cada classificação."""

import os
import re
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from classificacao import ACEITA, NAO_ACEITA, VERIFICAR, tirar_acentos
from guia import NOME_DA_ABA, SECOES, TITULO
from prioridade import tem_prioridade

ABAS = [ACEITA, VERIFICAR, NAO_ACEITA]

# Nome da coluna no Excel -> (nome do campo na vaga, largura da coluna)
COLUNAS = {
    "Data": ("data", 12),
    "Título": ("titulo", 45),
    "Empresa": ("empresa", 24),
    "Local aceito": ("local", 26),
    "Tipo": ("tipo", 20),
    "Salário": ("salario", 28),
    "Fonte": ("fonte", 12),
    "Link": ("link", 45),
    "Classificação": ("classificacao", 16),
    "Motivo da classificação": ("motivo", 50),
}

COR_DO_CABECALHO = PatternFill("solid", fgColor="1F4E78")
COR_DA_PRIORIDADE = PatternFill("solid", fgColor="E2F0D9")
COR_DO_COMANDO = PatternFill("solid", fgColor="F2F2F2")


class ErroNaPlanilha(Exception):
    """Problema com o arquivo do Excel, com uma mensagem fácil de entender."""


def ler_aba(aba):
    """Transforma cada linha da aba em um dicionário {coluna: valor}."""
    linhas = aba.iter_rows(values_only=True)
    cabecalho = [
        str(nome) if nome is not None else f"Coluna {numero}"
        for numero, nome in enumerate(next(linhas, ()), start=1)
    ]
    faltando = [nome for nome in COLUNAS if nome not in cabecalho]
    if faltando:
        raise ErroNaPlanilha(
            f'A aba "{aba.title}" está sem estas colunas: {", ".join(faltando)}. '
            "Nada foi alterado."
        )
    return [
        dict(zip(cabecalho, valores))
        for valores in linhas
        if any(valor is not None for valor in valores)
    ]


def abrir(caminho):
    """Abre a planilha (ou cria uma nova) e devolve também as linhas salvas."""
    if not caminho.exists():
        livro = Workbook()
        livro.remove(livro.active)  # tira a aba vazia que vem por padrão
        return livro, []
    try:
        livro = load_workbook(caminho)
    except PermissionError as erro:
        raise ErroNaPlanilha(f"Feche o arquivo {caminho.name} e rode de novo.") from erro
    except Exception as erro:
        raise ErroNaPlanilha(f"Não consegui abrir {caminho.name}: {erro}") from erro

    linhas = []
    for nome in ABAS:
        if nome in livro.sheetnames:
            linhas.extend(ler_aba(livro[nome]))
    return livro, linhas


def converter_data(valor):
    """Transforma o texto '2026-12-23' em uma data de verdade."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor)[:10])
    except ValueError:
        return None


def chave(titulo, empresa):
    """Cria uma "impressão digital" da vaga para comparar fontes diferentes.

    Ignora acentos, maiúsculas, pontuação e finais como "Inc." e "LLC".
    """
    def limpar(texto):
        texto = tirar_acentos(str(texto or "")).lower()
        return " ".join(re.findall(r"[a-z0-9]+", texto))

    nome_da_empresa = re.sub(r" (?:inc|llc|ltd|ltda|corp|gmbh)$", "", limpar(empresa))
    return limpar(titulo), nome_da_empresa


def vaga_para_linha(vaga):
    linha = {coluna: vaga[campo] for coluna, (campo, _) in COLUNAS.items()}
    linha["Data"] = converter_data(linha["Data"])
    return linha


def ordenar(linhas):
    """Prioridade primeiro. Dentro de cada grupo, as mais recentes primeiro."""
    return sorted(
        linhas,
        key=lambda linha: (
            tem_prioridade(str(linha["Tipo"] or "")),
            converter_data(linha["Data"]) or date.min,
        ),
        reverse=True,
    )


def escrever_guia(livro):
    """Cria a aba "Como usar", com os textos do arquivo guia.py."""
    if NOME_DA_ABA in livro.sheetnames:
        livro.remove(livro[NOME_DA_ABA])
    aba = livro.create_sheet(NOME_DA_ABA, 0)
    aba.sheet_view.showGridLines = False
    aba.column_dimensions["A"].width = 20
    aba.column_dimensions["B"].width = 90

    aba["A1"] = TITULO
    aba["A1"].font = Font(bold=True, size=16)
    numero = 3
    for titulo, linhas in SECOES:
        celula = aba.cell(numero, 1, titulo)
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = aba.cell(numero, 2).fill = COR_DO_CABECALHO
        numero += 1
        for rotulo, explicacao in linhas:
            aba.cell(numero, 1, rotulo).font = Font(bold=True)
            celula = aba.cell(numero, 2, explicacao)
            if rotulo.startswith("Comando"):
                celula.font = Font(name="Consolas")
                celula.fill = COR_DO_COMANDO
            for coluna in (1, 2):
                aba.cell(numero, coluna).alignment = Alignment(vertical="top", wrap_text=True)
            if len(explicacao) > 95:  # texto longo precisa de duas linhas
                aba.row_dimensions[numero].height = 32
            numero += 1
        numero += 1  # linha vazia entre as seções


def escrever_aba(livro, nome, posicao, linhas, colunas):
    if nome in livro.sheetnames:
        livro.remove(livro[nome])
    aba = livro.create_sheet(nome, posicao)

    for numero, coluna in enumerate(colunas, start=1):
        celula = aba.cell(1, numero, coluna)
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = COR_DO_CABECALHO
        largura = COLUNAS.get(coluna, ("", 25))[1]
        aba.column_dimensions[get_column_letter(numero)].width = largura

    for numero_linha, linha in enumerate(ordenar(linhas), start=2):
        prioridade = tem_prioridade(str(linha["Tipo"] or ""))
        for numero, coluna in enumerate(colunas, start=1):
            valor = linha.get(coluna)
            if isinstance(valor, str):
                valor = ILLEGAL_CHARACTERS_RE.sub("", valor)
            celula = aba.cell(numero_linha, numero, valor)
            celula.alignment = Alignment(vertical="top", wrap_text=True)
            if prioridade:
                celula.fill = COR_DA_PRIORIDADE
            if coluna in COLUNAS and isinstance(valor, str):
                celula.data_type = "s"  # texto da internet nunca vira fórmula
            if coluna == "Data":
                celula.number_format = "dd/mm/yyyy"
            if coluna == "Link" and str(valor or "").startswith("https://"):
                celula.hyperlink = valor
                celula.font = Font(color="0563C1", underline="single")

    aba.freeze_panes = "A2"  # o cabeçalho fica parado ao rolar a tela
    aba.auto_filter.ref = aba.dimensions


def salvar_vagas(caminho, vagas):
    """Junta as vagas novas às antigas e salva. Devolve só as novas.

    Uma vaga é repetida quando:
    - o link dela já está na planilha; ou
    - OUTRA fonte já trouxe uma vaga com o mesmo título e a mesma empresa.
      (Na mesma fonte pode ser outra vaga, por exemplo para outro país.)
    """
    caminho = Path(caminho)
    livro, linhas = abrir(caminho)
    links_salvos = {linha["Link"] for linha in linhas}
    fontes_da_chave = {}  # chave da vaga -> fontes que já trouxeram essa vaga
    for linha in linhas:
        chave_salva = chave(linha["Título"], linha["Empresa"])
        fontes_da_chave.setdefault(chave_salva, set()).add(linha["Fonte"])

    novas = []
    for vaga in vagas:
        if vaga["link"] in links_salvos:
            continue
        fontes = fontes_da_chave.setdefault(chave(vaga["titulo"], vaga["empresa"]), set())
        if fontes - {vaga["fonte"]}:
            continue
        fontes.add(vaga["fonte"])
        links_salvos.add(vaga["link"])
        novas.append(vaga)
        linhas.append(vaga_para_linha(vaga))

    # Mantém também as colunas que você criar, como "Minhas anotações".
    colunas = list(COLUNAS)
    for linha in linhas:
        colunas.extend(nome for nome in linha if nome not in colunas)

    escrever_guia(livro)
    for posicao, nome in enumerate(ABAS, start=1):
        da_aba = [
            linha
            for linha in linhas
            if (linha["Classificação"] if linha["Classificação"] in ABAS else VERIFICAR)
            == nome
        ]
        escrever_aba(livro, nome, posicao, da_aba, colunas)
    # Abre sempre em "Aceita Brasil", com só essa aba selecionada.
    livro.active = livro[ACEITA]
    for aba in livro.worksheets:
        aba.sheet_view.tabSelected = aba.title == ACEITA

    # Salva em um arquivo provisório e só depois troca pelo verdadeiro.
    # Se algo der errado no meio, a planilha antiga continua inteira.
    provisorio = caminho.with_name(f"{caminho.stem}.tmp.xlsx")
    try:
        livro.save(provisorio)
        os.replace(provisorio, caminho)
    except PermissionError as erro:
        provisorio.unlink(missing_ok=True)
        raise ErroNaPlanilha(
            f"Não consegui salvar. Feche o arquivo {caminho.name} no Excel e rode de novo."
        ) from erro
    return novas
