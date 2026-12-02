import sqlite3
from datetime import date
from typing import List, Optional

from .modelo import Funcionario

SCHEMA = """
CREATE TABLE IF NOT EXISTS funcionarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          TEXT NOT NULL,
    cpf           TEXT NOT NULL UNIQUE,
    cargo         TEXT NOT NULL,
    departamento  TEXT NOT NULL,
    salario       REAL NOT NULL,
    data_admissao TEXT NOT NULL,
    email         TEXT,
    rg            TEXT
);
"""


class RepositorioFuncionarios:
    def __init__(self, caminho_db: str = "funcionarios.db") -> None:
        self.conn = sqlite3.connect(caminho_db)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(SCHEMA)
        self._migrar()
        self.conn.commit()

    def _migrar(self) -> None:
        """Adiciona colunas novas a bancos criados por versões anteriores."""
        colunas = {r["name"] for r in self.conn.execute("PRAGMA table_info(funcionarios)")}
        if "rg" not in colunas:
            self.conn.execute("ALTER TABLE funcionarios ADD COLUMN rg TEXT")

    def fechar(self) -> None:
        self.conn.close()

    # ---------- cadastro ----------
    def cadastrar(self, f: Funcionario) -> Funcionario:
        try:
            cur = self.conn.execute(
                """INSERT INTO funcionarios
                   (nome, cpf, cargo, departamento, salario, data_admissao, email, rg)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (f.nome, f.cpf, f.cargo, f.departamento, f.salario,
                 f.data_admissao.isoformat(), f.email, f.rg),
            )
        except sqlite3.IntegrityError:
            raise ValueError(f"Já existe um funcionário com o CPF {f.cpf_formatado}.")
        self.conn.commit()
        f.id = cur.lastrowid
        return f

    # ---------- busca ----------
    def buscar_por_id(self, id_: int) -> Optional[Funcionario]:
        row = self.conn.execute("SELECT * FROM funcionarios WHERE id = ?", (id_,)).fetchone()
        return self._para_funcionario(row) if row else None

    def buscar_por_cpf(self, cpf: str) -> Optional[Funcionario]:
        cpf = "".join(c for c in cpf if c.isdigit())
        row = self.conn.execute("SELECT * FROM funcionarios WHERE cpf = ?", (cpf,)).fetchone()
        return self._para_funcionario(row) if row else None

    def buscar(self, nome: str = "", cargo: str = "", departamento: str = "") -> List[Funcionario]:
        """Busca por trecho de nome, cargo e/ou departamento (sem diferenciar maiúsculas)."""
        filtros, params = [], []
        for coluna, valor in (("nome", nome), ("cargo", cargo), ("departamento", departamento)):
            if valor.strip():
                filtros.append(f"{coluna} LIKE ? COLLATE NOCASE")
                params.append(f"%{valor.strip()}%")
        sql = "SELECT * FROM funcionarios"
        if filtros:
            sql += " WHERE " + " AND ".join(filtros)
        sql += " ORDER BY nome"
        return [self._para_funcionario(r) for r in self.conn.execute(sql, params)]

    def listar_todos(self) -> List[Funcionario]:
        return self.buscar()

    @staticmethod
    def _para_funcionario(row: sqlite3.Row) -> Funcionario:
        return Funcionario(
            id=row["id"],
            nome=row["nome"],
            cpf=row["cpf"],
            cargo=row["cargo"],
            departamento=row["departamento"],
            salario=row["salario"],
            data_admissao=date.fromisoformat(row["data_admissao"]),
            email=row["email"] or "",
            rg=row["rg"] or "",
        )
