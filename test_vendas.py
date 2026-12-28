import unittest
from unittest.mock import patch
import pandas as pd
from agente import responder
from vendas import METRICAS, carregar, formatar


class TestVendas(unittest.TestCase):
    def test_calculos(self):
        df = pd.DataFrame(dict(status=["concluido"]*3+["cancelado", "pendente"],
                               receita=[50, 40, 30, 500, 600], cliente_id=list("aabcd")))
        for nome, valor in dict(receita=120, pedidos=3, ticket=40, clientes=2,
                                media_cliente=60, cancelamento=20).items():
            self.assertEqual(METRICAS[nome][0](df), valor)

    @patch("agente.requests.post")
    def test_ferramentas(self, post):
        df = carregar()
        for nome, (fn, _, _) in METRICAS.items():
            post.return_value.json.return_value = {"choices": [{"message": {
                "tool_calls": [{"function": {"name": nome, "arguments": "{}"}}]}}]}
            self.assertIn(formatar(nome, fn(df)), responder(df, "teste", "simulada"))

    def test_local(self):
        df = carregar()
        for _, grupo in df.groupby("categoria"):
            self.assertIn(formatar("media_cliente", METRICAS["media_cliente"][0](grupo)),
                          responder(grupo, "Qual a receita média por cliente?", ""))

    def test_base_2025(self):
        df = carregar()
        self.assertEqual(len(df), 500)
        self.assertEqual(df.pedido_id.nunique(), 500)
        self.assertEqual(df.categoria.nunique(), 5)
        for nome, esperado in {
            "receita": "R$ 653.416,96", "pedidos": "295", "clientes": "94",
            "ticket": "R$ 2.214,97", "media_cliente": "R$ 6.951,24",
            "cancelamento": "41,00%"
        }.items():
            self.assertEqual(formatar(nome, METRICAS[nome][0](df)), esperado)
