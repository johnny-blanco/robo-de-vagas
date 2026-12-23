"""Testes da classificação. Não usam a internet."""

import unittest

from classificacao import ACEITA, NAO_ACEITA, VERIFICAR, classificar, encurtar_local


class TesteClassificacao(unittest.TestCase):
    def conferir(self, esperado, local, titulo="", descricao=""):
        with self.subTest(local=local, titulo=titulo, descricao=descricao):
            classe, motivo = classificar(local, titulo, descricao)
            self.assertEqual(classe, esperado)
            self.assertTrue(motivo)  # sempre precisa existir um motivo

    def test_aceita_brasil(self):
        for local in (
            "Brazil", "Brasil", "LATAM", "Latin America", "América Latina",
            "South America", "Worldwide", "Anywhere", "Argentina,  Brazil",
            "LATAM,  Canada,  USA", "Remote - Brazil",
        ):
            self.conferir(ACEITA, local)

    def test_nao_aceita(self):
        for local in (
            "USA", "UK Only", "US Only", "Canada,  USA", "Europe", "EMEA",
            "Mexico", "Türkiye", "North America", "Germany or France",
        ):
            self.conferir(NAO_ACEITA, local)

    def test_na_duvida_verificar(self):
        for local in (
            "", "Não informado", "Remote", "Americas", "UTC-3 to UTC+1",
            "San Francisco, CA", "Anywhere in the US", "Worldwide except Brazil",
            "USA, Springfield",
        ):
            self.conferir(VERIFICAR, local)

    def test_descricao_que_contradiz_o_local(self):
        for frase in (
            "Location: This role is based in the EMEA region",
            "Candidates must be located in the United States.",
            "You must be authorized to work in the US.",
            "This role is only open to candidates in Canada.",
        ):
            self.conferir(VERIFICAR, "Anywhere", descricao=frase)

    def test_descricao_que_nao_contradiz(self):
        for frase in (
            "This role is only open to candidates in Brazil.",
            "Open to candidates located in the United States or Brazil.",
            "Applicants must be based in South, North or Central America",
            "This role is home-based in EMEA or the Americas",
            "Our headquarters are based in Denver, USA.",
            "You must be happy to work with us in a team.",
        ):
            self.conferir(ACEITA, "LATAM", descricao=frase)

    def test_encurta_lista_longa_de_paises(self):
        paises = "Argentina, Bolivia, Brazil, Chile, Colombia, Peru"
        self.assertEqual(encurtar_local(paises), "Brazil e mais 5 lugares")
        self.assertEqual(encurtar_local("Brazil, Mexico"), "Brazil, Mexico")
        self.conferir(ACEITA, paises)

    def test_titulo_cita_brasil_mas_local_nao(self):
        self.conferir(VERIFICAR, "USA", titulo="Sales Manager, Brazil")

    def test_titulo_cita_outro_lugar(self):
        self.conferir(VERIFICAR, "Worldwide", titulo="Operations - Southeast Asia")
        self.conferir(VERIFICAR, "Latin America", titulo="Consultant in Argentina")
        self.conferir(ACEITA, "Brazil, Spain", titulo="Data Engineer [from EU or BR]")
        self.conferir(ACEITA, "Brazil", titulo="Account Manager, US clients")
        self.conferir(ACEITA, "Worldwide", titulo="Join us as a Data Analyst")


if __name__ == "__main__":
    unittest.main()
