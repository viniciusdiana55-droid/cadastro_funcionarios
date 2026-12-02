import os
import sqlite3
import tempfile
import unittest
from datetime import date

from funcionarios.modelo import Funcionario, cpf_valido
from funcionarios.repositorio import RepositorioFuncionarios


def novo(nome="Ana Souza", cpf="529.982.247-25", cargo="Analista", depto="TI", salario=5000.0):
    return Funcionario(nome=nome, cpf=cpf, cargo=cargo, departamento=depto,
                       salario=salario, data_admissao=date(2024, 3, 1), email="ana@empresa.com")


class TestModelo(unittest.TestCase):
    def test_cpf(self):
        self.assertTrue(cpf_valido("529.982.247-25"))
        self.assertFalse(cpf_valido("111.111.111-11"))
        self.assertFalse(cpf_valido("123.456.789-00"))

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            novo(nome="  ")
        with self.assertRaises(ValueError):
            novo(salario=-1)
        with self.assertRaises(ValueError):
            novo(cpf="123")

    def test_rg(self):
        f = Funcionario(nome="Ana", cpf="529.982.247-25", cargo="Analista", departamento="TI",
                        salario=1.0, data_admissao=date(2024, 3, 1), rg="  12.345.678-x ")
        self.assertEqual(f.rg, "12.345.678-X")
        self.assertEqual(novo().rg, "")
        with self.assertRaises(ValueError):
            Funcionario(nome="Ana", cpf="529.982.247-25", cargo="Analista", departamento="TI",
                        salario=1.0, data_admissao=date(2024, 3, 1), rg="abc")

    def test_cpf_formatado(self):
        self.assertEqual(novo().cpf_formatado, "529.982.247-25")


class TestRepositorio(unittest.TestCase):
    def setUp(self):
        self.repo = RepositorioFuncionarios(":memory:")
        self.repo.cadastrar(novo())
        self.repo.cadastrar(novo(nome="Bruno Lima", cpf="168.995.350-09", cargo="Gerente", depto="Vendas"))
        self.repo.cadastrar(novo(nome="Carla Ana Dias", cpf="390.533.447-05", cargo="Analista", depto="RH"))

    def tearDown(self):
        self.repo.fechar()

    def test_cadastro_gera_id(self):
        self.assertEqual(len(self.repo.listar_todos()), 3)
        self.assertIsNotNone(self.repo.buscar_por_id(1))

    def test_cpf_duplicado(self):
        with self.assertRaises(ValueError):
            self.repo.cadastrar(novo(nome="Outra"))

    def test_busca_por_cpf(self):
        f = self.repo.buscar_por_cpf("16899535009")
        self.assertEqual(f.nome, "Bruno Lima")
        self.assertIsNone(self.repo.buscar_por_cpf("000.000.000-00"))

    def test_busca_por_nome_case_insensitive(self):
        nomes = [f.nome for f in self.repo.buscar(nome="ana")]
        self.assertEqual(nomes, ["Ana Souza", "Carla Ana Dias"])

    def test_rg_persistido(self):
        f = novo(nome="Diego", cpf="111.444.777-35")
        f.rg = "MG-12.345.678"
        self.repo.cadastrar(f)
        self.assertEqual(self.repo.buscar_por_cpf("11144477735").rg, "MG-12.345.678")
        self.assertEqual(self.repo.buscar_por_id(1).rg, "")

    def test_busca_combinada(self):
        r = self.repo.buscar(cargo="analista", departamento="rh")
        self.assertEqual([f.nome for f in r], ["Carla Ana Dias"])


class TestMigracao(unittest.TestCase):
    def test_banco_antigo_ganha_coluna_rg(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "antigo.db")
            conn = sqlite3.connect(caminho)
            conn.execute("""CREATE TABLE funcionarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                cpf TEXT NOT NULL UNIQUE, cargo TEXT NOT NULL, departamento TEXT NOT NULL,
                salario REAL NOT NULL, data_admissao TEXT NOT NULL, email TEXT)""")
            conn.execute("INSERT INTO funcionarios (nome, cpf, cargo, departamento, salario, data_admissao, email) "
                         "VALUES ('Ana', '52998224725', 'Analista', 'TI', 5000, '2024-03-01', '')")
            conn.commit()
            conn.close()

            repo = RepositorioFuncionarios(caminho)
            try:
                self.assertEqual(repo.buscar_por_id(1).rg, "")
                f = novo(nome="Bruno", cpf="168.995.350-09")
                f.rg = "1234567"
                repo.cadastrar(f)
                self.assertEqual(repo.buscar_por_cpf("16899535009").rg, "1234567")
            finally:
                repo.fechar()


if __name__ == "__main__":
    unittest.main()
