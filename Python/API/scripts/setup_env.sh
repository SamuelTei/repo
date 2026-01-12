#!/usr/bin/env bash
set -e

# Cria virtualenv local em .venv e instala dependências do requirements.txt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Ambiente configurado. Para ativar: source .venv/bin/activate"
