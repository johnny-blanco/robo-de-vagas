"""Busca vagas na API pública da Jobicy (não precisa de senha).

Documentação: https://jobicy.com/jobs-rss-feed
Regras: citar a Jobicy como fonte, manter o link original e
não fazer consultas automáticas mais de uma vez por hora.
"""

from fontes.comum import limpar_texto, montar_salario, pedir_json

NOME = "Jobicy"
ENDERECO = "https://jobicy.com/api/jobs"
MAXIMO_DE_PAGINAS = 5  # trava de segurança: a busca nunca fica presa num laço


def padronizar(vaga):
    """Converte a vaga para o formato que todas as fontes usam."""
    return {
        "data": (vaga.get("pubDate") or "")[:10],
        "titulo": limpar_texto(vaga.get("jobTitle")),
        "empresa": limpar_texto(vaga.get("companyName")),
        "local": limpar_texto(vaga.get("jobGeo")) or "Não informado",
        "tipo": ", ".join(vaga.get("jobType") or []) or "Não informado",
        "salario": montar_salario(
            vaga.get("salaryMin"), vaga.get("salaryMax"),
            vaga.get("salaryCurrency"), vaga.get("salaryPeriod"),
        ),
        "fonte": NOME,
        "link": vaga.get("url") or "",
        "descricao": limpar_texto(vaga.get("jobDescription")),
    }


def buscar():
    """Devolve as vagas que a Jobicy considera abertas para o Brasil.

    O filtro geo=brazil também traz vagas de "LATAM" e "Anywhere".
    """
    parametros = {"count": 100, "geo": "brazil"}
    vagas = []

    for _ in range(MAXIMO_DE_PAGINAS):
        dados = pedir_json(ENDERECO, parametros)
        vagas.extend(padronizar(vaga) for vaga in dados["jobs"])

        if not dados.get("hasMore") or not dados.get("nextCursor"):
            break
        parametros["cursor"] = dados["nextCursor"]

    return vagas
