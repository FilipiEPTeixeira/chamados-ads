import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from flask.cli import with_appcontext

SCHEMA = Path(__file__).parent / "schema.sql"


# conectar ao banco de dados
def get_db():
    """Abre (uma vez por requisição) a conexão com o banco SQLite."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


# fechar o banco de dados
def close_db(_erro=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# executar as DDL
def init_db():
    """Executa o schema.sql. Usa CREATE TABLE IF NOT EXISTS, então não apaga
    os registros de um banco que já foi inicializado."""
    db = get_db()
    db.executescript(SCHEMA.read_text(encoding="utf-8"))
    db.commit()


@click.command("init-db")
@with_appcontext
def init_db_command():
    """Inicializa o banco de dados (flask --app app init-db)."""
    init_db()
    click.echo("Banco inicializado em " + current_app.config["DATABASE"])


def init_app(app):
    """Registra o fechamento da conexão e o comando init-db na aplicação."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
