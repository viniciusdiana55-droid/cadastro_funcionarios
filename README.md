# Cadastro de Funcionários

Aplicação de linha de comando em Python para **cadastrar**, **buscar** e **listar** funcionários.
Os dados ficam num banco SQLite local (`funcionarios.db`), criado automaticamente na primeira execução.

Usa apenas a biblioteca padrão do Python, então não há dependências para instalar.

## Requisitos

- Python 3.8 ou superior (testado com Python 3.13)

## Como executar

```bash
git clone https://github.com/viniciusdiana55-droid/cadastro_funcionarios.git
cd cadastro_funcionarios
python3 main.py
```

Menu principal:

```
===== Cadastro de Funcionários =====
1 - Cadastrar funcionário
2 - Buscar funcionário
3 - Listar todos
0 - Sair
```

## Funcionalidades

### Cadastro

Campos pedidos:

| Campo            | Obrigatório | Regras                                                        |
|------------------|:-----------:|---------------------------------------------------------------|
| Nome             | sim         | não pode ficar vazio                                          |
| CPF              | sim         | dígitos verificadores validados; aceita com ou sem pontuação |
| RG               | não         | formato livre (varia por estado); precisa conter números     |
| Cargo            | sim         | não pode ficar vazio                                          |
| Departamento     | sim         | não pode ficar vazio                                          |
| Salário          | sim         | formato brasileiro (ex.: `3.500,00`); não pode ser negativo   |
| Data de admissão | sim         | `DD/MM/AAAA`; Enter em branco usa a data de hoje              |
| E-mail           | não         | quando informado, precisa ter `@` e domínio com ponto         |

Um CPF que já está cadastrado é recusado.

### Busca

1. **Por nome / cargo / departamento**: busca por trecho do texto, sem diferenciar maiúsculas e minúsculas. Os filtros podem ser combinados; os campos deixados em branco são ignorados.
2. **Por CPF**: com ou sem pontuação.
3. **Por ID**.

### Listagem

Mostra todos os funcionários em ordem alfabética, com salário em reais (`R$ 3.500,00`), CPF formatado (`000.000.000-00`) e RG.

Bancos criados por versões anteriores ganham a coluna `rg` automaticamente ao abrir o programa.

## Estrutura do projeto

```
cadastro_funcionarios/
├── main.py                  # ponto de entrada
├── funcionarios/
│   ├── modelo.py            # classe Funcionario e validações (incluindo CPF)
│   ├── repositorio.py       # acesso ao banco SQLite (cadastro e busca)
│   └── cli.py               # menu interativo e formatação da saída
└── tests/
    └── test_funcionarios.py # testes automatizados
```

## Uso como biblioteca

```python
from datetime import date
from funcionarios.modelo import Funcionario
from funcionarios.repositorio import RepositorioFuncionarios

repo = RepositorioFuncionarios("funcionarios.db")
repo.cadastrar(Funcionario(
    nome="Maria Silva",
    cpf="529.982.247-25",
    rg="12.345.678-9",
    cargo="Analista",
    departamento="TI",
    salario=5000.0,
    data_admissao=date(2024, 3, 1),
    email="maria@empresa.com",
))

print(repo.buscar(departamento="ti"))
repo.fechar()
```

## Testes

```bash
python3 -m unittest -v
```

Os testes cobrem a validação de CPF e dos demais campos, a formatação do CPF, o cadastro, a recusa de CPF duplicado e as buscas. Eles usam um banco em memória, então não alteram o `funcionarios.db`.
