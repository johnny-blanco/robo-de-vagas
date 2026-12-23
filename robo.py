"""Robô de vagas remotas: busca, classifica e salva vagas em uma planilha."""

import logging
import sys
from pathlib import Path

from classificacao import classificar, encurtar_local
from fontes import himalayas, jobicy, remoteok
from palavras import encontrar_palavras
from planilha import ABAS, ErroNaPlanilha, salvar_vagas
from prioridade import completar_tipo, tem_prioridade

ARQUIVO = Path(__file__).with_name("vagas.xlsx")
ARQUIVO_DE_ERROS = Path(__file__).with_name("erros.log")
FONTES = [jobicy, himalayas, remoteok]
registro = logging.getLogger("robo")


def preparar_registro():
    """Faz cada erro virar uma linha, com data e hora, no arquivo erros.log."""
    # delay=True: o arquivo só é criado quando acontece o primeiro erro.
    arquivo = logging.FileHandler(ARQUIVO_DE_ERROS, encoding="utf-8", delay=True)
    arquivo.setFormatter(logging.Formatter("%(asctime)s | %(message)s", "%d/%m/%Y %H:%M:%S"))
    registro.addHandler(arquivo)
    registro.propagate = False  # não repete o erro na tela


def buscar_em_todas():
    """Busca em cada fonte. Se uma falhar, continua com as outras."""
    vagas = []
    falhas = 0
    for fonte in FONTES:
        print(f"Buscando vagas na {fonte.NOME}...")
        try:
            da_fonte = fonte.buscar()
        except Exception as erro:  # qualquer erro: uma fonte não pode parar as outras
            print(f"   Falhou. O motivo está em {ARQUIVO_DE_ERROS.name}")
            registro.error("%s | %s: %s", fonte.NOME, type(erro).__name__, erro)
            falhas += 1
            continue
        print(f"   Recebidas: {len(da_fonte)}")
        vagas.extend(da_fonte)
    return vagas, falhas


def preparar(vagas):
    """Fica só com as vagas que têm palavras-chave e classifica cada uma."""
    escolhidas = []
    for vaga in vagas:
        if not encontrar_palavras(vaga["titulo"], vaga["descricao"]):
            continue
        vaga["tipo"] = completar_tipo(vaga["tipo"], vaga["titulo"])
        vaga["classificacao"], vaga["motivo"] = classificar(
            vaga["local"], vaga["titulo"], vaga["descricao"]
        )
        vaga["local"] = encurtar_local(vaga["local"])
        escolhidas.append(vaga)
    return escolhidas


def main():
    # Evita erro se um título tiver um símbolo que o terminal não conhece.
    sys.stdout.reconfigure(errors="replace")

    preparar_registro()

    vagas, falhas = buscar_em_todas()
    if falhas == len(FONTES):
        print("Nenhuma fonte respondeu. A planilha não foi alterada.")
        return 1

    escolhidas = preparar(vagas)
    try:
        novas = salvar_vagas(ARQUIVO, escolhidas)
    except ErroNaPlanilha as erro:
        print(erro)
        registro.error("Planilha | %s", erro)
        return 1

    if falhas:
        print(f"\nAtenção: {falhas} de {len(FONTES)} fontes falharam.")
    print(f"\nVagas recebidas: {len(vagas)}")
    print(f"Com as suas palavras-chave: {len(escolhidas)}")
    print(f"Já salvas ou repetidas: {len(escolhidas) - len(novas)}")
    print(f"Novas: {len(novas)}")
    for classe in ABAS:
        print(f"   {classe}: {sum(vaga['classificacao'] == classe for vaga in novas)}")
    print(f"Novas com prioridade: {sum(tem_prioridade(vaga['tipo']) for vaga in novas)}")
    print(f"\nPlanilha: {ARQUIVO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
