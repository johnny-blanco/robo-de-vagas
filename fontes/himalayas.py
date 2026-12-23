"""Busca vagas na API pública da Himalayas (não precisa de senha).

Documentação: https://himalayas.app/docs/remote-jobs-api
Regras: mostrar o link da Himalayas como fonte, não alterar o link da vaga
e não repassar as vagas a outros sites de vagas.
"""

import time
from datetime import datetime, timezone

from fontes.comum import limpar_texto, montar_salario, pedir_json

NOME = "Himalayas"
ENDERECO = "https://himalayas.app/jobs/api/search"
PALAVRAS = ["automation", "n8n", "Zapier", "Make", "AI", "no-code", "data", "operations"]
PAUSA = 1  # segundos entre os pedidos, porque o limite é dividido com todos


def padronizar(vaga):
    """Converte a vaga para o formato que todas as fontes usam."""
    publicada = datetime.fromtimestamp(vaga["pubDate"], timezone.utc)
    periodo = vaga.get("salaryPeriod")
    return {
        "data": publicada.date().isoformat(),
        "titulo": limpar_texto(vaga.get("title")),
        "empresa": limpar_texto(vaga.get("companyName")),
        # Na Himalayas, lista de países vazia quer dizer mundo todo.
        "local": ", ".join(vaga["locationRestrictions"]) or "Worldwide",
        "tipo": vaga.get("employmentType") or "Não informado",
        "salario": montar_salario(
            vaga.get("minSalary"), vaga.get("maxSalary"), vaga.get("currency"),
            "yearly" if periodo == "annual" else periodo,
        ),
        "fonte": NOME,
        "link": vaga["applicationLink"],
        "descricao": limpar_texto(vaga.get("description")),
    }


def buscar():
    """Devolve as vagas mais recentes abertas para o Brasil.

    Para cada palavra faz dois pedidos de até 20 vagas: um com todos os tipos
    e outro só com meio período e contrato, que são a prioridade.
    """
    buscas = [{"q": palavra} for palavra in PALAVRAS]
    buscas += [
        {"q": palavra, "employment_type": "Part Time,Contractor"} for palavra in PALAVRAS
    ]
    agora = time.time()
    vagas = {}  # a chave é o link, então a mesma vaga não entra duas vezes

    for numero, busca in enumerate(buscas):
        if numero:
            time.sleep(PAUSA)
        dados = pedir_json(ENDERECO, {**busca, "country": "BR", "sort": "recent"})
        for vaga in dados["jobs"]:
            if vaga.get("expiryDate") and vaga["expiryDate"] < agora:
                continue  # já encerrou
            vagas[vaga["applicationLink"]] = padronizar(vaga)

    return list(vagas.values())
