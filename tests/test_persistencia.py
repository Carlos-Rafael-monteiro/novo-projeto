import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from estacionamento import Estacionamento, criar_estacionamento


class PersistenciaTests(unittest.TestCase):
    def test_json_persiste_e_recupera_clientes(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            caminho = Path(tmp_dir) / "estacionamento.json"
            estacionamento = Estacionamento(storage_type="json", storage_path=str(caminho))
            estacionamento.cadastrar_cliente(
                tipo="mensalista",
                nome="Maria Silva",
                placa="MSS9A99",
                telefone="11912345678",
                valor_mensal=300.0,
            )
            estacionamento.salvar()

            novo_estacionamento = Estacionamento(storage_type="json", storage_path=str(caminho))
            novo_estacionamento.carregar()

            self.assertEqual(len(novo_estacionamento.clientes), 1)
            self.assertEqual(novo_estacionamento.clientes[0]["nome"], "Maria Silva")
            self.assertEqual(novo_estacionamento.clientes[0]["placa"], "MSS9A99")

            with caminho.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
            self.assertEqual(dados["clientes"][0]["nome"], "Maria Silva")

    def test_carregar_rejeita_json_invalido(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            caminho = Path(tmp_dir) / "estacionamento.json"
            caminho.write_text("{ inválido", encoding="utf-8")

            estacionamento = Estacionamento(storage_path=str(caminho))

            with self.assertRaisesRegex(ValueError, "JSON inválido"):
                estacionamento.carregar()

    def test_json_persiste_usuarios(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            caminho = Path(tmp_dir) / "estacionamento.json"
            estacionamento = Estacionamento(storage_path=str(caminho))
            estacionamento.cadastrar_usuario("caixa", "senha-caixa", "operador")
            estacionamento.salvar()

            novo_estacionamento = Estacionamento(storage_path=str(caminho))
            novo_estacionamento.carregar()

            self.assertTrue(novo_estacionamento.autenticar_usuario("caixa", "senha-caixa"))
            self.assertEqual(novo_estacionamento.obter_perfil_usuario("caixa"), "operador")

    def test_criar_estacionamento_compartilha_configuracao_e_dados(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            caminho = Path(tmp_dir) / "estacionamento.json"
            original = Estacionamento(storage_path=str(caminho))
            original.cadastrar_cliente("avulso", "Ana", "ABC1234", "11999990000")
            original.salvar()

            with mock.patch.dict(
                "os.environ",
                {
                    "ESTACIONAMENTO_STORAGE_TYPE": "json",
                    "ESTACIONAMENTO_JSON_PATH": str(caminho),
                },
            ):
                compartilhado = criar_estacionamento()

            self.assertEqual(compartilhado.storage_type, "json")
            self.assertEqual(compartilhado.listar_clientes()[0]["nome"], "Ana")
            self.assertEqual(compartilhado.obter_tarifa("carro"), 15.0)
            self.assertEqual(compartilhado.obter_tarifa("moto"), 8.0)


if __name__ == "__main__":
    unittest.main()
