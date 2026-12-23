"""Funções que todas as fontes usam."""

import html
import re
import time

import requests

ESPERA_MAXIMA = 60  # segundos


def pedir_json(endereco, parametros):
    """Faz o pedido ao site e devolve a resposta como dicionário ou lista.

    Se o site disser "muitos pedidos" (erro 429), espera e tenta mais uma vez.
    """
    resposta = requests.get(endereco, params=parametros, timeout=30)
    if resposta.status_code == 429:
        espera = resposta.headers.get("Retry-After", "")
        segundos = int(espera) if espera.isdigit() else ESPERA_MAXIMA
        time.sleep(min(segundos, ESPERA_MAXIMA))
        resposta = requests.get(endereco, params=parametros, timeout=30)
    resposta.raise_for_status()  # vira erro se o site responder com falha
    return resposta.json()


def limpar_texto(texto):
    """Tira as marcas de HTML (<p>, &amp; etc.) e os espaços repetidos."""
    sem_tags = re.sub(r"<[^>]+>", " ", texto or "")
    return " ".join(html.unescape(sem_tags).split())


def formatar_numero(valor):
    """50000 vira '50,000' e 12.5 vira '12.50'."""
    numero = float(valor)
    return f"{numero:,.0f}" if numero.is_integer() else f"{numero:,.2f}"


def montar_salario(minimo, maximo, moeda, periodo):
    """Junta mínimo, máximo, moeda e período em um texto só."""
    numeros = [formatar_numero(valor) for valor in (minimo, maximo) if valor]
    if not numeros:
        return "Não informado"
    faixa = " - ".join(dict.fromkeys(numeros))  # não repete se min == max
    return f"{faixa} {moeda or ''} {periodo or ''}".strip()
