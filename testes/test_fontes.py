"""Testes das fontes. As respostas dos sites são inventadas (sem internet)."""

import contextlib
import io
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import robo
from fontes import himalayas, remoteok
from fontes.comum import montar_salario, pedir_json


def vaga_himalayas(**mudancas):
    vaga = {
        "title": "AI &amp; Data Analyst", "companyName": "Empresa Teste",
        "employmentType": "Contractor", "minSalary": 12.5, "maxSalary": 20,
        "salaryPeriod": "hourly", "currency": "USD", "locationRestrictions": [],
        "description": "<p>Texto</p>", "pubDate": 1766448000,
        "expiryDate": time.time() + 1000, "applicationLink": "https://example.com/1",
    }
    return {**vaga, **mudancas}


class TesteHimalayas(unittest.TestCase):
    def test_padronizar(self):
        vaga = himalayas.padronizar(vaga_himalayas())
        self.assertEqual(vaga["data"], "2025-12-23")
        self.assertEqual(vaga["titulo"], "AI & Data Analyst")
        self.assertEqual(vaga["local"], "Worldwide")
        self.assertEqual(vaga["salario"], "12.50 - 20 USD hourly")

    def test_tira_repetidas_e_encerradas(self):
        resposta = {"jobs": [
            vaga_himalayas(),
            vaga_himalayas(applicationLink="https://example.com/2", expiryDate=1),
        ]}
        with patch("fontes.himalayas.pedir_json", return_value=resposta), \
                patch("fontes.himalayas.time.sleep"):
            vagas = himalayas.buscar()
        self.assertEqual([vaga["link"] for vaga in vagas], ["https://example.com/1"])


class TesteRemoteOK(unittest.TestCase):
    def test_pula_o_aviso_e_padroniza(self):
        resposta = [
            {"legal": "termos de uso"},
            {
                "position": "Analista em SÃ£o Paulo", "company": "Empresa Teste",
                "location": "", "tags": ["design", "contract"], "date": "2026-12-22T10:00:00",
                "salary_min": 0, "salary_max": 0, "url": "https://example.com/1",
                "description": "",
            },
        ]
        with patch("fontes.remoteok.pedir_json", return_value=resposta):
            (vaga,) = remoteok.buscar()
        self.assertEqual(vaga["titulo"], "Analista em São Paulo")
        self.assertEqual(vaga["local"], "Não informado")
        self.assertEqual(vaga["tipo"], "Contract")
        self.assertEqual(vaga["salario"], "Não informado")

    def test_texto_bom_nao_muda(self):
        for texto in ("São Paulo", "Data Analyst", "Lead – AI", ""):
            self.assertEqual(remoteok.consertar_letras(texto), texto)


class TesteComum(unittest.TestCase):
    def test_salario(self):
        self.assertEqual(montar_salario(None, None, "USD", "yearly"), "Não informado")
        self.assertEqual(montar_salario(5000, 5000, "USD", "yearly"), "5,000 USD yearly")

    def test_espera_quando_ha_muitos_pedidos(self):
        cheio = SimpleNamespace(status_code=429, headers={"Retry-After": "7"})
        certo = SimpleNamespace(
            status_code=200, raise_for_status=lambda: None, json=lambda: {"ok": 1}
        )
        with patch("fontes.comum.requests.get", side_effect=[cheio, certo]), \
                patch("fontes.comum.time.sleep") as esperar:
            self.assertEqual(pedir_json("https://example.com", {}), {"ok": 1})
        esperar.assert_called_once_with(7)


class TesteFalhaDeFonte(unittest.TestCase):
    def test_continua_com_as_outras(self):
        def falhar():
            raise RuntimeError("fora do ar")

        fontes = [
            SimpleNamespace(NOME="Ruim", buscar=falhar),
            SimpleNamespace(NOME="Boa", buscar=lambda: ["vaga"]),
        ]
        with patch("robo.FONTES", fontes), contextlib.redirect_stdout(io.StringIO()), \
                self.assertLogs("robo", "ERROR") as registrado:
            self.assertEqual(robo.buscar_em_todas(), (["vaga"], 1))
        self.assertIn("Ruim | RuntimeError: fora do ar", registrado.output[0])


if __name__ == "__main__":
    unittest.main()
