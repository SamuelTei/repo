# Financial Control API

Status: 

[![pytest](https://github.com/APIREST/repo/workflows/pytest/badge.svg)](https://github.com/APIREST/repo/actions)

Pequeno MVP de API financeira usando FastAPI + SQLAlchemy + SQLite.

Como usar localmente

- Criar e ativar virtualenv (ou usar `scripts/setup_env.sh`):
  - python3 -m venv .venv
  - source .venv/bin/activate
  - pip install -r requirements.txt

- Rodar a API:
  - uvicorn app.main:app --reload

- Rodar testes:
  - pytest -q

Observações

- A CI roda testes em pushes/PR para `main` usando Python 3.9 e 3.11.
- Substitua o badge no topo com o link do seu repositório (`<YOUR_REPO>`).
