"""Busca vagas na API pública do Remote OK (não precisa de senha).

Endereço: https://remoteok.com/api (os termos vêm no primeiro item da lista)
Regras: citar o Remote OK como fonte, manter o link direto da vaga
e não usar o logo deles.
"""

from fontes.comum import limpar_texto, montar_salario, pedir_json

NOME = "Remote OK"
ENDERECO = "https://remoteok.com/api"

# O Remote OK não tem um campo "tipo". Às vezes ele aparece nas etiquetas (tags).
TIPOS = {
    "full time": "Full-Time",
    "part time": "Part-Time",
    "contract": "Contract",
    "freelance": "Freelance",
}


def consertar_letras(texto):
    """Conserta letras trocadas: 'SÃ£o Paulo' vira 'São Paulo'.

    Alguns textos chegam com esse defeito. Se o conserto não der certo,
    o texto já estava bom e fica como veio.
    """
    try:
        return (texto or "").encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return texto


def padronizar(vaga):
    """Converte a vaga para o formato que todas as fontes usam."""
    tipos = [TIPOS[etiqueta] for etiqueta in vaga.get("tags") or [] if etiqueta in TIPOS]
    salario = montar_salario(
        vaga.get("salary_min"), vaga.get("salary_max"), "(moeda não informada)", ""
    )
    return {
        "data": (vaga.get("date") or "")[:10],
        "titulo": limpar_texto(consertar_letras(vaga.get("position"))),
        "empresa": limpar_texto(consertar_letras(vaga.get("company"))),
        "local": limpar_texto(consertar_letras(vaga.get("location"))) or "Não informado",
        "tipo": ", ".join(tipos) or "Não informado",
        "salario": salario,
        "fonte": NOME,
        "link": vaga["url"],
        "descricao": limpar_texto(consertar_letras(vaga.get("description"))),
    }


def buscar():
    """Devolve as vagas mais recentes, de todos os países.

    A API não tem filtro de país. Quem separa é o classificacao.py.
    """
    itens = pedir_json(ENDERECO, {})
    # O primeiro item é o aviso com os termos de uso, não uma vaga.
    return [padronizar(item) for item in itens if "position" in item]
