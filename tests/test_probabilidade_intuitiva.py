import json
import os
import subprocess
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(RAIZ, "src"))

from probabilidade_intuitiva import core  # noqa: E402
from probabilidade_intuitiva.grafico import gerar_grafico  # noqa: E402
from probabilidade_intuitiva.server import fazer_handler  # noqa: E402
from probabilidade_intuitiva.web import pagina_html  # noqa: E402


class TestGerador(unittest.TestCase):
    def test_deterministico(self):
        a = [core.Gerador(122).proximo() for _ in range(1)]
        g1, g2 = core.Gerador(122), core.Gerador(122)
        self.assertEqual([g1.proximo() for _ in range(50)],
                         [g2.proximo() for _ in range(50)])
        self.assertTrue(0 <= a[0] < 1)

    def test_sementes_diferentes_divergem(self):
        self.assertNotEqual(core.Gerador(1).proximo(), core.Gerador(2).proximo())


class TestMoedaEDado(unittest.TestCase):
    def test_moeda_converge(self):
        r = core.simular_moeda(10000)
        self.assertEqual(r["caras"] + r["coroas"], 10000)
        self.assertAlmostEqual(r["frequencia_caras"], 0.5, delta=0.02)
        self.assertEqual(r["marcos"][-1]["lancamentos"], 10000)

    def test_moeda_deterministica(self):
        self.assertEqual(core.simular_moeda(500), core.simular_moeda(500))

    def test_dado_faces_somam_total(self):
        r = core.simular_dado(6000)
        self.assertEqual(sum(r["contagens"].values()), 6000)
        for qtd in r["contagens"].values():
            self.assertAlmostEqual(qtd, 1000, delta=120)

    def test_entradas_invalidas(self):
        with self.assertRaises(core.ErroProbabilidade):
            core.simular_moeda(0)
        with self.assertRaises(core.ErroProbabilidade):
            core.simular_dado(100, lados=1)
        with self.assertRaises(core.ErroProbabilidade):
            core.simular_moeda("mil")


class TestTeoria(unittest.TestCase):
    def test_soma_sete(self):
        r = core.probabilidade_soma_dados(7)
        self.assertEqual((r["maneiras"], r["total"]), (6, 36))
        self.assertEqual(r["fracao"], "1/6")
        self.assertAlmostEqual(sum(r["distribuicao"].values()), 1.0, delta=0.01)

    def test_soma_impossivel(self):
        self.assertEqual(core.probabilidade_soma_dados(13)["probabilidade"], 0)

    def test_combinacao_sena(self):
        self.assertEqual(core.combinacao(60, 6), 50063860)

    def test_binomial(self):
        r = core.probabilidade_binomial(0, 4, 1 / 6)
        self.assertAlmostEqual(r["probabilidade_exata"], (5 / 6) ** 4, places=5)
        self.assertAlmostEqual(r["probabilidade_pelo_menos_um"],
                               1 - (5 / 6) ** 4, places=5)

    def test_traduzir_risco(self):
        r = core.traduzir_risco(0.001)
        self.assertEqual(r["um_em"], 1000.0)
        self.assertIn("1 em cada 1.000", r["leitura"])
        self.assertIsNone(core.traduzir_risco(0)["um_em"])
        with self.assertRaises(core.ErroProbabilidade):
            core.traduzir_risco(1.5)


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.demo()["data_referencia"], "2026-12-16")

    def test_relatorio(self):
        texto = core.relatorio_demo()
        self.assertIn("Convergência", texto)
        self.assertIn("Falácia do jogador", texto)
        self.assertIn("sena", texto)

    def test_grafico_bate_com_assets(self):
        svg = gerar_grafico()
        self.assertEqual(svg, gerar_grafico())
        with open(os.path.join(RAIZ, "assets", "grafico.svg"), encoding="utf-8") as arq:
            self.assertEqual(svg, arq.read())

    def test_pagina_tem_interacao(self):
        html = pagina_html()
        self.assertIn("Probabilidade", html)
        self.assertIn('id="simular"', html)
        self.assertIn('id="dado"', html)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(self.base + caminho, timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual((dados["ok"], dados["agente"], dados["porta"]),
                         (True, "ara122", 1220))

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertTrue(json.loads(corpo)["ok"])
        _, html = self._get("/")
        self.assertIn("Intuitiva", html)

    def test_post_simular(self):
        pedido = urllib.request.Request(
            self.base + "/api/simular",
            data=json.dumps({"experimento": "moeda", "lancamentos": 1000}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido, timeout=5) as r:
            dados = json.loads(r.read())
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["resultado"]["lancamentos"], 1000)

    def test_post_invalido_400(self):
        pedido = urllib.request.Request(
            self.base + "/api/simular",
            data=json.dumps({"experimento": "roleta"}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(pedido, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


class TestCli(unittest.TestCase):
    def _rodar(self, *args):
        return subprocess.run([os.path.join(RAIZ, "bin", "ara122"), *args],
                              cwd=RAIZ, capture_output=True, text=True, timeout=30)

    def test_version_e_demo(self):
        self.assertIn("ara122 1.0.0", self._rodar("--version").stdout)
        self.assertIn("Probabilidade Intuitiva", self._rodar("demo").stdout)

    def test_simular_exemplo(self):
        r = self._rodar("simular", "exemplo/cenario.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("moeda", r.stdout)

    def test_risco_e_soma(self):
        self.assertIn("1.000", self._rodar("risco", "0.001").stdout)
        self.assertIn("1/6", self._rodar("soma", "7").stdout)

    def test_comando_desconhecido(self):
        self.assertNotEqual(self._rodar("explodir").returncode, 0)


if __name__ == "__main__":
    unittest.main()
