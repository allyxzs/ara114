import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from banco_essencial.core import (
    CONSULTA_DEMO, consultar, contagem_por_categoria, descrever_tabelas,
    gerar_sql, grafico_svg, texto_demo, validar_consulta,
)
from banco_essencial.server import criar_servidor


class TestConsulta(unittest.TestCase):
    def test_demo_papelaria_em_estoque(self):
        r = consultar(CONSULTA_DEMO)
        self.assertEqual(r["mostradas"], 3)
        self.assertEqual([l["nome"] for l in r["linhas"]],
                         ["Borracha branca macia", "Caneta esferográfica azul",
                          "Caderno pautado 200 folhas"])

    def test_sql_usa_parametros_nunca_valores_colados(self):
        r = consultar(CONSULTA_DEMO)
        self.assertIn("categoria = ?", r["sql"])
        self.assertNotIn("papelaria", r["sql"])
        self.assertEqual(r["parametros"], ["papelaria", 0])

    def test_contem_vira_like_com_parametro(self):
        r = consultar({"filtros": [{"coluna": "nome", "operador": "contem", "valor": "caneta"}]})
        self.assertEqual(r["mostradas"], 1)
        self.assertIn("LIKE ?", r["sql"])
        self.assertEqual(r["parametros"], ["%caneta%"])

    def test_ordenar_desc_e_limite(self):
        r = consultar({"ordenar": {"coluna": "preco", "direcao": "desc"}, "limite": 2})
        self.assertEqual([l["preco"] for l in r["linhas"]], [54.90, 46.00])
        self.assertEqual(r["total_filtrado"], 12)

    def test_colunas_selecionadas(self):
        r = consultar({"tabela": "clientes", "colunas": ["nome", "cidade"],
                       "filtros": [{"coluna": "cidade", "operador": "=", "valor": "Curitiba"}]})
        self.assertEqual(r["mostradas"], 2)
        self.assertEqual(set(r["linhas"][0]), {"nome", "cidade"})

    def test_sem_filtro_traz_tudo(self):
        self.assertEqual(consultar({})["mostradas"], 12)

    def test_passos_explicam_cada_etapa(self):
        r = consultar(CONSULTA_DEMO)
        self.assertTrue(any(p.startswith("WHERE") for p in r["passos"]))
        self.assertTrue(any(p.startswith("SELECT") for p in r["passos"]))

    def test_validacao_explica_erros(self):
        for bruto, trecho in [
            ({"tabela": "pedidos"}, "tabela desconhecida"),
            ({"colunas": ["cor"]}, "coluna desconhecida"),
            ({"filtros": [{"coluna": "preco", "operador": "~", "valor": 1}]}, "operador desconhecido"),
            ({"limite": 0}, "limite"),
            ({"ordenar": {"coluna": "preco", "direcao": "de lado"}}, "direcao"),
        ]:
            with self.assertRaises(ValueError) as ctx:
                validar_consulta(bruto)
            self.assertIn(trecho, str(ctx.exception))

    def test_gerar_sql_completo(self):
        sql, params = gerar_sql(validar_consulta(
            {"colunas": ["nome"], "filtros": [{"coluna": "preco", "operador": ">", "valor": 10}],
             "ordenar": {"coluna": "nome", "direcao": "asc"}, "limite": 3}))
        self.assertEqual(sql, "SELECT nome FROM produtos WHERE preco > ? ORDER BY nome ASC LIMIT ?;")
        self.assertEqual(params, [10, 3])


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_deterministica_com_placar(self):
        self.assertEqual(texto_demo(), texto_demo())
        self.assertIn("Resultado: 3 linha(s) de 12", texto_demo())
        self.assertIn("Modelagem em 5 ideias", texto_demo())

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertTrue(grafico_svg().startswith("<svg "))

    def test_contagem_por_categoria(self):
        self.assertEqual(contagem_por_categoria(),
                         {"papelaria": 4, "escritório": 4, "arte": 4})

    def test_descricao_das_tabelas(self):
        tabelas = descrever_tabelas()
        self.assertEqual([t["nome"] for t in tabelas], ["produtos", "clientes"])
        self.assertEqual(tabelas[0]["chave_primaria"], "id")


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo), {"ok": True, "agente": "ara114", "porta": 1140})

    def test_demo(self):
        _, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(dados["consulta_demo"]["mostradas"], 3)
        self.assertEqual(len(dados["tabelas"]), 2)

    def test_pagina_tem_tabela_e_pilulas(self):
        _, html = self._get("/")
        self.assertIn("Banco de Dados Essencial", html)
        self.assertIn("pil-categoria", html)
        self.assertIn("<table>", html)

    def test_post_consultar(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/consultar",
            data=json.dumps({"filtros": [{"coluna": "estoque", "operador": "=", "valor": 0}]}).encode(),
            headers={"content-type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido) as r:
            dados = json.loads(r.read())
        self.assertEqual(dados["mostradas"], 2)

    def test_post_invalido_400(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/consultar",
            data=json.dumps({"tabela": "nada"}).encode(),
            headers={"content-type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(pedido)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
