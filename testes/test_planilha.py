"""Testes da planilha e da prioridade. Usam vagas inventadas e pasta provisória."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from openpyxl import Workbook, load_workbook

from classificacao import ACEITA, NAO_ACEITA, VERIFICAR
from guia import NOME_DA_ABA
from planilha import COLUNAS, ErroNaPlanilha, salvar_vagas
from prioridade import completar_tipo, tem_prioridade


def criar_vaga(numero, **mudancas):
    vaga = {
        "data": "2026-12-01", "titulo": f"Vaga {numero}", "empresa": "Empresa Teste",
        "local": "Brazil", "tipo": "Full-Time", "salario": "Não informado",
        "fonte": "Teste", "link": f"https://example.com/{numero}",
        "classificacao": ACEITA, "motivo": "Teste",
    }
    return {**vaga, **mudancas}


class TestePrioridade(unittest.TestCase):
    def test_tipos(self):
        for tipo in ("Part-Time", "Contract", "Freelance", "Contractor", "Full-Time, Contract"):
            self.assertTrue(tem_prioridade(tipo), tipo)
        self.assertFalse(tem_prioridade("Full-Time"))

    def test_titulo_completa_o_tipo(self):
        tipo = completar_tipo("Full-Time", "AI Trainer - Freelance Project")
        self.assertEqual(tipo, "Full-Time (título: Freelance)")
        self.assertTrue(tem_prioridade(tipo))
        self.assertEqual(completar_tipo("Full-Time", "Contract Manager"), "Full-Time")


class TestePlanilha(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = Path(pasta.name) / "vagas.xlsx"

    def titulos(self, aba=ACEITA):
        linhas = load_workbook(self.caminho)[aba].iter_rows(min_row=2, values_only=True)
        return [linha[1] for linha in linhas]

    def test_cria_abas_e_colunas(self):
        salvar_vagas(self.caminho, [
            criar_vaga(1), criar_vaga(2, classificacao=VERIFICAR),
            criar_vaga(3, classificacao=NAO_ACEITA),
        ])
        livro = load_workbook(self.caminho)
        self.assertEqual(livro.sheetnames, [NOME_DA_ABA, ACEITA, VERIFICAR, NAO_ACEITA])
        self.assertEqual(livro.active.title, ACEITA)
        self.assertEqual([celula.value for celula in livro[ACEITA][1]], list(COLUNAS))
        self.assertEqual(self.titulos(VERIFICAR), ["Vaga 2"])
        self.assertEqual(self.titulos(NAO_ACEITA), ["Vaga 3"])

    def test_guia_tem_o_comando_e_nao_se_repete(self):
        for _ in range(2):
            salvar_vagas(self.caminho, [criar_vaga(1)])
        livro = load_workbook(self.caminho)
        self.assertEqual(len(livro.sheetnames), 4)
        textos = [linha[1] for linha in livro[NOME_DA_ABA].iter_rows(values_only=True)]
        self.assertIn(r".\.venv\Scripts\python.exe robo.py", textos)

    def test_nao_repete_entre_execucoes(self):
        self.assertEqual(len(salvar_vagas(self.caminho, [criar_vaga(1), criar_vaga(1)])), 1)
        novas = salvar_vagas(self.caminho, [criar_vaga(1), criar_vaga(2)])
        self.assertEqual([vaga["titulo"] for vaga in novas], ["Vaga 2"])
        self.assertEqual(sorted(self.titulos()), ["Vaga 1", "Vaga 2"])

    def test_nao_repete_entre_fontes(self):
        salvar_vagas(self.caminho, [criar_vaga(1, titulo="Data Analyst", empresa="Acme, Inc.")])
        novas = salvar_vagas(self.caminho, [
            criar_vaga(2, titulo="Data  analyst", empresa="ACME", fonte="Outra"),
            criar_vaga(3, titulo="Data Analyst", empresa="Outra Empresa", fonte="Outra"),
        ])
        self.assertEqual([vaga["link"] for vaga in novas], ["https://example.com/3"])

    def test_mesma_fonte_com_links_diferentes_fica(self):
        novas = salvar_vagas(self.caminho, [
            criar_vaga(1, titulo="Data Analyst"), criar_vaga(2, titulo="Data Analyst"),
        ])
        self.assertEqual(len(novas), 2)

    def test_ordem(self):
        salvar_vagas(self.caminho, [
            criar_vaga(1, data="2026-12-01"), criar_vaga(2, data="2026-12-20"),
        ])
        salvar_vagas(self.caminho, [criar_vaga(3, data="2026-11-01", tipo="Contract")])
        self.assertEqual(self.titulos(), ["Vaga 3", "Vaga 2", "Vaga 1"])

    def test_guarda_anotacoes_e_mudanca_de_classificacao(self):
        salvar_vagas(self.caminho, [criar_vaga(1), criar_vaga(2)])
        livro = load_workbook(self.caminho)
        aba = livro[ACEITA]
        aba["K1"] = "Anotações"
        aba["K2"] = "Gostei"
        aba["I2"] = NAO_ACEITA
        titulo = aba["B2"].value
        livro.save(self.caminho)

        salvar_vagas(self.caminho, [criar_vaga(3)])
        self.assertEqual(self.titulos(NAO_ACEITA), [titulo])
        self.assertEqual(load_workbook(self.caminho)[NAO_ACEITA]["K2"].value, "Gostei")

    def test_texto_da_internet_nao_vira_formula(self):
        for _ in range(2):  # a segunda vez lê e grava de novo
            salvar_vagas(self.caminho, [criar_vaga(1, titulo="=1+1")])
            self.assertEqual(load_workbook(self.caminho)[ACEITA]["B2"].data_type, "s")

    def test_arquivo_aberto_no_excel(self):
        salvar_vagas(self.caminho, [criar_vaga(1)])
        with patch("planilha.os.replace", side_effect=PermissionError):
            with self.assertRaises(ErroNaPlanilha):
                salvar_vagas(self.caminho, [criar_vaga(2)])
        self.assertEqual(self.titulos(), ["Vaga 1"])
        self.assertEqual(len(list(self.caminho.parent.iterdir())), 1)

    def test_coluna_apagada_nao_estraga_o_arquivo(self):
        livro = Workbook()
        livro.active.title = ACEITA
        livro.active.append(["Data", "Título"])
        livro.save(self.caminho)
        antes = self.caminho.read_bytes()
        with self.assertRaises(ErroNaPlanilha):
            salvar_vagas(self.caminho, [criar_vaga(1)])
        self.assertEqual(self.caminho.read_bytes(), antes)


if __name__ == "__main__":
    unittest.main()
