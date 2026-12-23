"""Descobre se a vaga é meio período, freelance ou contrato."""

import re

# No campo "tipo", qualquer uma destas palavras já basta.
NO_TIPO = re.compile(r"part[- ]?time|freelance|contract", re.IGNORECASE)

# No título, "contract" sozinho pode ser outra coisa ("Contract Manager").
# Por isso, só conta "contractor" ou "(contract)" entre parênteses.
NO_TITULO = re.compile(
    r"\bpart[- ]?time\b|\bfreelancer?\b|\bcontractor\b|\(contract\)", re.IGNORECASE
)


def completar_tipo(tipo, titulo):
    """Avisa quando o título diz algo que o campo "tipo" não diz.

    Exemplo: "Full-Time" vira "Full-Time (título: Freelance)".
    """
    achado = NO_TITULO.search(titulo)
    if achado and not NO_TIPO.search(tipo):
        return f"{tipo} (título: {achado.group(0).strip('()')})"
    return tipo


def tem_prioridade(tipo):
    """Responde True para meio período, freelance e contrato."""
    return bool(NO_TIPO.search(tipo or ""))
