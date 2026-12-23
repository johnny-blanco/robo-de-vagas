"""Decide se uma vaga aceita quem mora no Brasil e explica o motivo.

A regra mais importante: na dúvida, a resposta é "Verificar".
"""

import re
import unicodedata

ACEITA = "Aceita Brasil"
NAO_ACEITA = "Não aceita"
VERIFICAR = "Verificar"

# Os nomes abaixo estão sem acento e em minúsculas (veja "simplificar").
LUGARES_ACEITOS = {
    "brazil", "brasil",
    "latam", "latin america", "america latina",
    "south america", "america do sul",
    "worldwide", "world wide", "anywhere", "anywhere in the world", "global",
    "mundo todo",
}

OUTRAS_REGIOES = {
    "europe", "european union", "eu", "eea", "european economic area", "emea",
    "apac", "asia", "asia pacific", "africa", "oceania", "middle east", "mena",
    "north america", "central america", "caribbean", "scandinavia", "nordics",
    "dach", "benelux", "anz",
}

OUTROS_PAISES = {
    "us", "usa", "u.s.", "u.s.a.", "united states", "united states of america",
    "uk", "u.k.", "united kingdom", "great britain", "england", "scotland", "wales",
    "northern ireland", "uae", "united arab emirates", "afghanistan", "albania",
    "algeria", "andorra", "angola", "argentina", "armenia", "australia", "austria",
    "azerbaijan", "bahamas", "bahrain", "bangladesh", "barbados", "belarus",
    "belgium", "belize", "benin", "bhutan", "bolivia", "bosnia and herzegovina",
    "botswana", "bulgaria", "burkina faso", "burundi", "cambodia", "cameroon",
    "canada", "cape verde", "chad", "chile", "china", "colombia", "costa rica",
    "croatia", "cuba", "cyprus", "czechia", "czech republic", "denmark",
    "dominican republic", "ecuador", "egypt", "el salvador", "estonia", "ethiopia",
    "fiji", "finland", "france", "gabon", "gambia", "georgia", "germany", "ghana",
    "greece", "guatemala", "guyana", "haiti", "honduras", "hong kong", "hungary",
    "iceland", "india", "indonesia", "iran", "iraq", "ireland", "israel", "italy",
    "ivory coast", "jamaica", "japan", "jordan", "kazakhstan", "kenya", "kosovo",
    "kuwait", "kyrgyzstan", "laos", "latvia", "lebanon", "liberia", "libya",
    "liechtenstein", "lithuania", "luxembourg", "madagascar", "malawi", "malaysia",
    "maldives", "mali", "malta", "mauritius", "mexico", "moldova", "monaco",
    "mongolia", "montenegro", "morocco", "mozambique", "myanmar", "namibia", "nepal",
    "netherlands", "new zealand", "nicaragua", "niger", "nigeria", "north macedonia",
    "norway", "oman", "pakistan", "panama", "paraguay", "peru", "philippines",
    "poland", "portugal", "puerto rico", "qatar", "romania", "russia", "rwanda",
    "saudi arabia", "senegal", "serbia", "singapore", "slovakia", "slovenia",
    "somalia", "south africa", "south korea", "spain", "sri lanka", "sudan",
    "suriname", "sweden", "switzerland", "syria", "taiwan", "tajikistan", "tanzania",
    "thailand", "togo", "trinidad and tobago", "tunisia", "turkey", "turkiye",
    "uganda", "ukraine", "uruguay", "uzbekistan", "venezuela", "vietnam", "yemen",
    "zambia", "zimbabwe",
}

OUTROS_LUGARES = OUTRAS_REGIOES | OUTROS_PAISES

BRASIL_E_REGIAO = {
    "brazil", "brasil", "latam", "latin america", "america latina",
    "south america", "america do sul",
}

# Siglas que só valem em maiúsculas dentro de um texto ("us" também é "nós").
SIGLAS = {"us", "eu", "uk", "anz", "dach", "mena", "br"}


def criar_regra(nomes):
    """Monta uma busca por qualquer um dos nomes, como palavra inteira."""
    partes = []
    for nome in sorted(nomes, key=len, reverse=True):  # nomes longos primeiro
        if nome in SIGLAS:
            partes.append(re.escape(nome.upper()))
        else:
            partes.append(f"(?i:{re.escape(nome)})")
    return re.compile(r"(?<!\w)(?:" + "|".join(partes) + r")(?!\w)")


CITA_LUGAR_ACEITO = criar_regra(LUGARES_ACEITOS)
CITA_OUTRO_LUGAR = criar_regra(OUTROS_LUGARES)
CITA_BRASIL_OU_REGIAO = criar_regra(BRASIL_E_REGIAO | {"br"})
# "Americas" inclui o Brasil, assim como "South, North or Central America".
CITA_AMERICAS = re.compile(r"\bAmericas\b|\bSouth\b[^.]{0,30}\bAmerica\b", re.IGNORECASE)

# "Brazil" pode aparecer justamente para dizer que não vale.
EXCLUSAO = re.compile(r"\b(?:except|excluding|excludes?|exceto|not)\b", re.IGNORECASE)

# Frases da descrição que limitam onde a pessoa pode morar.
# O último grupo guarda até 100 letras seguintes, onde está o lugar.
FRASE_DE_RESTRICAO = re.compile(
    r"(?:"
    r"(?:role|position|job) is (?:\w+[- ]){0,3}(?:based|located) in"
    r"|must (?:currently )?(?:be (?:\w+ ){0,2}(?:based|located|residing)|reside|live) in"
    r"|only (?:open|available) to (?:\w+ ){0,4}in"
    r"|open (?:only )?to (?:candidates|applicants) (?:\w+ ){0,3}in"
    r"|(?:authorized|eligible) to work (?:\w+ ){0,2}in"
    r")([^.!?]{1,100})",
    re.IGNORECASE,
)


def tirar_acentos(texto):
    """Troca 'América' por 'America'."""
    separado = unicodedata.normalize("NFKD", texto)
    return "".join(letra for letra in separado if not unicodedata.combining(letra))


def simplificar(lugar):
    """Deixa o nome pronto para comparar: 'UK Only' vira 'uk'."""
    texto = tirar_acentos(lugar).lower()
    texto = re.sub(r"\b(?:remote|only|the)\b", " ", texto)
    return " ".join(texto.split()).strip(" -()")


def separar_lugares(local):
    """'Canada,  USA' vira ['canada', 'usa']."""
    partes = re.split(r"[,;/|]|\bor\b", local)
    return [lugar for lugar in map(simplificar, partes) if lugar]


def encurtar_local(local, maximo=5):
    """Resume listas longas: 'Brazil e mais 44 lugares'."""
    lugares = [lugar.strip() for lugar in local.split(",")]
    if len(lugares) <= maximo:
        return local
    aceitos = [lugar for lugar in lugares if simplificar(lugar) in LUGARES_ACEITOS]
    principais = aceitos or lugares[:maximo]
    return f"{', '.join(principais)} e mais {len(lugares) - len(principais)} lugares"


def procurar_contradicao(descricao):
    """Devolve a frase que limita a vaga a outro lugar, se existir."""
    descricao = tirar_acentos(descricao)
    for frase in FRASE_DE_RESTRICAO.finditer(descricao):
        trecho = frase.group(1)
        if CITA_LUGAR_ACEITO.search(trecho) or CITA_AMERICAS.search(trecho):
            continue
        if CITA_OUTRO_LUGAR.search(trecho):
            return frase.group(0).strip()
    return None


def titulo_cita_so_outro_lugar(titulo):
    """True para 'Operations - Southeast Asia', False para 'Asia or Brazil'."""
    titulo = tirar_acentos(titulo)
    cita_aceito = (
        CITA_LUGAR_ACEITO.search(titulo)
        or CITA_BRASIL_OU_REGIAO.search(titulo)
        or CITA_AMERICAS.search(titulo)
    )
    return bool(CITA_OUTRO_LUGAR.search(titulo)) and not cita_aceito


def classificar(local, titulo="", descricao=""):
    """Devolve dois textos: a classificação e o motivo."""
    lugares = separar_lugares(local)
    resumo = encurtar_local(local)

    if not lugares or simplificar(local) == "nao informado":
        return VERIFICAR, "A vaga não informa o local aceito"

    if EXCLUSAO.search(local):
        return VERIFICAR, f'O local tem uma exceção: "{resumo}"'

    aceitos = [lugar for lugar in lugares if lugar in LUGARES_ACEITOS]
    if aceitos:
        contradicao = procurar_contradicao(descricao)
        if contradicao:
            return VERIFICAR, f'O local diz "{resumo}", mas a descrição diz: "{contradicao}"'
        # Se o local é só "Brazil", não há dúvida, mesmo que o título cite outro lugar.
        so_brasil = set(lugares) <= {"brazil", "brasil"}
        if not so_brasil and titulo_cita_so_outro_lugar(titulo):
            return VERIFICAR, f'O local diz "{resumo}", mas o título cita outro lugar'
        return ACEITA, f"O local inclui: {', '.join(aceitos)}"

    if all(lugar in OUTROS_LUGARES for lugar in lugares):
        if CITA_BRASIL_OU_REGIAO.search(titulo):
            return VERIFICAR, f'O local diz "{resumo}", mas o título cita Brasil ou região'
        return NAO_ACEITA, f"O local é restrito a: {resumo}"

    return VERIFICAR, f'Não tenho certeza sobre o local: "{resumo}"'
