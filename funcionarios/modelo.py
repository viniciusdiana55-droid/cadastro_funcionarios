from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Funcionario:
    nome: str
    cpf: str
    cargo: str
    departamento: str
    salario: float
    data_admissao: date
    email: str = ""
    rg: str = ""
    id: Optional[int] = None

    def __post_init__(self) -> None:
        self.nome = self.nome.strip()
        self.cpf = "".join(c for c in self.cpf if c.isdigit())
        self.cargo = self.cargo.strip()
        self.departamento = self.departamento.strip()
        self.email = self.email.strip()
        self.rg = self.rg.strip().upper()
        self.validar()

    def validar(self) -> None:
        if not self.nome:
            raise ValueError("O nome é obrigatório.")
        if not cpf_valido(self.cpf):
            raise ValueError("CPF inválido.")
        if not self.cargo:
            raise ValueError("O cargo é obrigatório.")
        if not self.departamento:
            raise ValueError("O departamento é obrigatório.")
        if self.salario < 0:
            raise ValueError("O salário não pode ser negativo.")
        if self.email and ("@" not in self.email or "." not in self.email.split("@")[-1]):
            raise ValueError("E-mail inválido.")
        if self.rg and not any(c.isdigit() for c in self.rg):
            raise ValueError("RG inválido.")

    @property
    def cpf_formatado(self) -> str:
        c = self.cpf
        return f"{c[:3]}.{c[3:6]}.{c[6:9]}-{c[9:]}"


def cpf_valido(cpf: str) -> bool:
    cpf = "".join(c for c in cpf if c.isdigit())
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for i in (9, 10):
        soma = sum(int(cpf[j]) * (i + 1 - j) for j in range(i))
        digito = (soma * 10) % 11 % 10
        if digito != int(cpf[i]):
            return False
    return True
