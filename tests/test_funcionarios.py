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

    def test_busca_combinada(self):
        r = self.repo.buscar(cargo="analista", departamento="rh")
        self.assertEqual([f.nome for f in r], ["Carla Ana Dias"])


if __name__ == "__main__":
    unittest.main()
