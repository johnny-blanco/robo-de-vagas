"""Testes do filtro de palavras. Não usam a internet."""

import unittest

from palavras import encontrar_palavras


class TestePalavras(unittest.TestCase):
    def test_acha_palavras_no_titulo(self):
        self.assertEqual(
            encontrar_palavras("AI Automation Specialist", ""), ["automation", "AI"]
        )

    def test_acha_palavras_em_portugues(self):
        self.assertEqual(
            encontrar_palavras("Analista de Automação, Dados e IA", ""),
            ["automation", "AI", "data"],
        )
        self.assertEqual(encontrar_palavras("Analista de Operações", ""), ["operations"])

    def test_nao_acha_ai_dentro_de_outra_palavra(self):
        self.assertEqual(encontrar_palavras("Email Campaign Maintainer", ""), [])

    def test_palavra_comum_so_na_descricao_nao_conta(self):
        self.assertEqual(encontrar_palavras("Designer", "We use data and AI"), [])

    def test_make_como_verbo_nao_conta(self):
        self.assertEqual(encontrar_palavras("Writer", "Make an impact with us"), [])

    def test_make_como_ferramenta_conta(self):
        self.assertEqual(
            encontrar_palavras("Assistant", "Tools: Zapier, Make, Notion"),
            ["Zapier", "Make"],
        )
        self.assertEqual(encontrar_palavras("Assistant", "We use make.com"), ["Make"])

    def test_variacoes_de_no_code(self):
        for texto in ("no-code", "No Code", "nocode"):
            self.assertEqual(encontrar_palavras("Builder", texto), ["no-code"])


if __name__ == "__main__":
    unittest.main()
