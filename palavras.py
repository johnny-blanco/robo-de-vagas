"""Descobre quais palavras-chave aparecem em uma vaga."""

import re

# Palavras comuns: quase toda descrição tem "data" ou "AI".
# Por isso, só contam quando estão no TÍTULO da vaga.
# Cada regra aceita a palavra em inglês e em português.
# O \b marca o começo e o fim da palavra: "AI" não casa com "email".
NO_TITULO = {
    "automation": re.compile(r"\bautomations?\b|\bautomaç(?:ão|ões)\b", re.IGNORECASE),
    "AI": re.compile(r"\b(?:AI|IA)\b", re.IGNORECASE),
    "data": re.compile(r"\b(?:data|dados)\b", re.IGNORECASE),
    "operations": re.compile(r"\boperations?\b|\boperaç(?:ão|ões)\b", re.IGNORECASE),
}

# Palavras específicas: contam no título ou na descrição.
# "Make" também é um verbo em inglês. Só conta se for "Make.com" ou se
# estiver a até 60 letras de "Zapier" ou "n8n", com M maiúsculo.
EM_QUALQUER_LUGAR = {
    "n8n": re.compile(r"\bn8n\b", re.IGNORECASE),
    "Zapier": re.compile(r"\bzapier\b", re.IGNORECASE),
    "Make": re.compile(
        r"\b[Mm]ake\.com\b"
        r"|\bMake\b.{0,60}\b(?:[Zz]apier|[Nn]8[Nn])\b"
        r"|\b(?:[Zz]apier|[Nn]8[Nn])\b.{0,60}\bMake\b"
    ),
    "no-code": re.compile(r"\bno[- ]?code\b", re.IGNORECASE),
}


def encontrar_palavras(titulo, descricao):
    """Devolve a lista de palavras-chave encontradas na vaga."""
    texto_completo = f"{titulo} {descricao}"
    achadas = [nome for nome, regra in NO_TITULO.items() if regra.search(titulo)]
    achadas += [
        nome for nome, regra in EM_QUALQUER_LUGAR.items() if regra.search(texto_completo)
    ]
    return achadas
