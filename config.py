"""
Configurações do sistema.
A aplicação usa a variável de ambiente DATABASE_URL para se conectar ao banco
PostgreSQL. Se essa variável não existir (ex.: ao testar no seu computador),
o sistema usa um banco SQLite local (arquivo sementes.db) para facilitar os testes.
"""

import os
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "chave-secreta-projeto-sementes-2026")

    database_url = os.environ.get("DATABASE_URL", "")

    # O Render fornece a URL no formato "postgres://", mas o SQLAlchemy
    # exige o formato "postgresql://". Corrige automaticamente.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    if database_url:
        SQLALCHEMY_DATABASE_URI = database_url
    else:
        SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(basedir, "sementes.db")

    SQLALCHEMY_TRACK_MODIFICATIONS = False
