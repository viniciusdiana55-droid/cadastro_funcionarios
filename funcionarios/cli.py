from datetime import date, datetime
from typing import List

from .modelo import Funcionario
from .repositorio import RepositorioFuncionarios


def ler_data(msg: str) -> date:
    while True:
        texto = input(msg).strip()
        if not texto:
            return date.today()
        try:
            return datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            print("  Data inválida. Use o formato DD/MM/AAAA.")


def ler_salario(msg: str) -> float:
    while True:
        texto = input(msg).strip().replace(".", "").replace(",", ".")
        try:
            return float(texto)
        except ValueError:
            print("  Valor inválido. Exemplo: 3500,00")


def formatar_moeda(valor: float) -> str:
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def exibir(funcionarios: List[Funcionario]) -> None:
    if not funcionarios:
        print("\nNenhum funcionário encontrado.")
        return
    print(f"\n{'ID':>4}  {'Nome':<28} {'CPF':<15} {'RG':<14} {'Cargo':<20} {'Departamento':<16} {'Salário':>14}  Admissão")
    print("-" * 130)
    for f in funcionarios:
        print(f"{f.id:>4}  {f.nome[:28]:<28} {f.cpf_formatado:<15} {f.rg[:14]:<14} {f.cargo[:20]:<20} "
              f"{f.departamento[:16]:<16} {formatar_moeda(f.salario):>14}  {f.data_admissao:%d/%m/%Y}")
    print(f"\nTotal: {len(funcionarios)} funcionário(s).")


def cadastrar(repo: RepositorioFuncionarios) -> None:
    print("\n--- Cadastro de funcionário ---")
    try:
        f = Funcionario(
            nome=input("Nome: "),
            cpf=input("CPF: "),
            rg=input("RG (opcional): "),
            cargo=input("Cargo: "),
            departamento=input("Departamento: "),
            salario=ler_salario("Salário (ex: 3500,00): "),
            data_admissao=ler_data("Data de admissão (DD/MM/AAAA, Enter = hoje): "),
            email=input("E-mail (opcional): "),
        )
        repo.cadastrar(f)
        print(f"\n✔ Funcionário cadastrado com ID {f.id}.")
    except ValueError as e:
        print(f"\n✘ Erro: {e}")


def buscar(repo: RepositorioFuncionarios) -> None:
    print("\n--- Busca de funcionários ---")
    print("1 - Por nome / cargo / departamento")
    print("2 - Por CPF")
    print("3 - Por ID")
    opcao = input("Opção: ").strip()

    if opcao == "1":
        print("(Deixe em branco os campos que não quiser filtrar)")
        exibir(repo.buscar(
            nome=input("Nome contém: "),
            cargo=input("Cargo contém: "),
            departamento=input("Departamento contém: "),
        ))
    elif opcao == "2":
        f = repo.buscar_por_cpf(input("CPF: "))
        exibir([f] if f else [])
    elif opcao == "3":
        try:
            f = repo.buscar_por_id(int(input("ID: ")))
        except ValueError:
            print("ID inválido.")
            return
        exibir([f] if f else [])
    else:
        print("Opção inválida.")


def main(caminho_db: str = "funcionarios.db") -> None:
    repo = RepositorioFuncionarios(caminho_db)
    acoes = {"1": cadastrar, "2": buscar, "3": lambda r: exibir(r.listar_todos())}
    try:
        while True:
            print("\n===== Cadastro de Funcionários =====")
            print("1 - Cadastrar funcionário")
            print("2 - Buscar funcionário")
            print("3 - Listar todos")
            print("0 - Sair")
            opcao = input("Escolha uma opção: ").strip()
            if opcao == "0":
                print("Até logo!")
                break
            acao = acoes.get(opcao)
            if acao:
                acao(repo)
            else:
                print("Opção inválida.")
    except (KeyboardInterrupt, EOFError):
        print("\nAté logo!")
    finally:
        repo.fechar()
