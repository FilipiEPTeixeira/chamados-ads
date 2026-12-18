import os

from flasgger import Swagger
from flask import Flask, request

import db
from db import get_db

app = Flask(__name__, instance_relative_config=True)
os.makedirs(app.instance_path, exist_ok=True)
# O banco fica em instance/chamados.db (pasta ignorada pelo Git)
app.config.setdefault("DATABASE", os.path.join(app.instance_path, "chamados.db"))
db.init_app(app)

# Cria a tabela ao iniciar (não apaga registros de um banco já inicializado)
with app.app_context():
    db.init_db()

CAMPOS = ("titulo", "descricao", "solicitante", "status", "prioridade")
CAMPOS_CADASTRO = ("titulo", "descricao", "solicitante", "prioridade")

# Informações gerais e modelos reutilizados pela documentação (Swagger 2.0)
modelo_swagger = {
    "swagger": "2.0",
    "info": {
        "title": "API de Chamados de TI",
        "description": "CRUD de chamados com persistência em SQLite.",
        "version": "1.0.0",
    },
    "definitions": {
        "ChamadoNovo": {
            "type": "object",
            "required": ["titulo", "descricao", "solicitante", "prioridade"],
            "properties": {
                "titulo": {"type": "string", "example": "Impressora sem conexão"},
                "descricao": {
                    "type": "string",
                    "example": "A impressora do laboratório não aparece na rede.",
                },
                "solicitante": {"type": "string", "example": "Ana"},
                "prioridade": {"type": "string", "example": "media"},
            },
        },
        "ChamadoAtualizacao": {
            "type": "object",
            "required": [
                "titulo",
                "descricao",
                "solicitante",
                "status",
                "prioridade",
            ],
            "properties": {
                "titulo": {"type": "string", "example": "Impressora sem conexão"},
                "descricao": {
                    "type": "string",
                    "example": "Cabo de rede substituído, aguardando teste.",
                },
                "solicitante": {"type": "string", "example": "Ana"},
                "status": {"type": "string", "example": "em andamento"},
                "prioridade": {"type": "string", "example": "alta"},
            },
        },
        "Chamado": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "titulo": {"type": "string", "example": "Impressora sem conexão"},
                "descricao": {
                    "type": "string",
                    "example": "A impressora do laboratório não aparece na rede.",
                },
                "solicitante": {"type": "string", "example": "Ana"},
                "status": {"type": "string", "example": "aberto"},
                "prioridade": {"type": "string", "example": "media"},
            },
        },
        "Erro": {
            "type": "object",
            "properties": {
                "mensagem": {"type": "string", "example": "Chamado não encontrado"},
            },
        },
    },
}

swagger = Swagger(app, template=modelo_swagger)

def buscar_chamado(chamado_id):
    """Retorna o chamado com o id informado (dict) ou None se não existir."""
    linha = get_db().execute(
        "SELECT id, titulo, descricao, solicitante, status, prioridade "
        "FROM chamados WHERE id = ?",
        (chamado_id,),
    ).fetchone()
    return dict(linha) if linha else None


def nao_encontrado():
    return {"mensagem": "Chamado não encontrado"}, 404


def validar(dados, obrigatorios):
    """Retorna uma mensagem de erro se o corpo for inválido, senão None."""
    if not isinstance(dados, dict):
        return "O corpo da requisição deve ser um objeto JSON"
    faltando = [
        c
        for c in obrigatorios
        if not isinstance(dados.get(c), str) or not dados[c].strip()
    ]
    if faltando:
        return "Campos obrigatórios ausentes ou inválidos (texto não vazio): " + ", ".join(faltando)
    return None


@app.get("/")
def inicio():
    """Rota inicial da API
    Verifica se a API está funcionando.
    ---
    tags:
      - Início
    responses:
      200:
        description: API em funcionamento.
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: API funcionando
    """
    return {"mensagem": "API funcionando"}


@app.post("/chamados")
def criar_chamado():
    """Cadastra um novo chamado
    Cria um chamado, gravado no SQLite, com id gerado pelo banco e status inicial "aberto".
    ---
    tags:
      - Chamados
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        description: Dados do novo chamado.
        schema:
          $ref: '#/definitions/ChamadoNovo'
    responses:
      201:
        description: Chamado criado.
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: JSON inválido ou campos obrigatórios ausentes.
        schema:
          $ref: '#/definitions/Erro'
    """
    dados = request.get_json(silent=True)
    erro = validar(dados, CAMPOS_CADASTRO)
    if erro:
        return {"mensagem": erro}, 400

    conexao = get_db()
    cursor = conexao.execute(
        "INSERT INTO chamados (titulo, descricao, solicitante, status, prioridade) "
        "VALUES (?, ?, ?, 'aberto', ?)",
        (dados["titulo"], dados["descricao"], dados["solicitante"], dados["prioridade"]),
    )
    conexao.commit()
    return buscar_chamado(cursor.lastrowid), 201


@app.get("/chamados")
def listar_chamados():
    """Lista todos os chamados
    Retorna um array com todos os chamados, ou um array vazio.
    ---
    tags:
      - Chamados
    responses:
      200:
        description: Lista de chamados (pode ser vazia).
        schema:
          type: array
          items:
            $ref: '#/definitions/Chamado'
    """
    linhas = get_db().execute(
        "SELECT id, titulo, descricao, solicitante, status, prioridade "
        "FROM chamados ORDER BY id"
    ).fetchall()
    return [dict(l) for l in linhas], 200


@app.get("/chamados/<int:chamado_id>")
def consultar_chamado(chamado_id):
    """Consulta um chamado pelo id
    Retorna os dados do chamado correspondente ao id informado.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
        description: Id do chamado.
    responses:
      200:
        description: Chamado encontrado.
        schema:
          $ref: '#/definitions/Chamado'
      404:
        description: Chamado não encontrado.
        schema:
          $ref: '#/definitions/Erro'
    """
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return nao_encontrado()
    return chamado, 200


@app.put("/chamados/<int:chamado_id>")
def atualizar_chamado(chamado_id):
    """Atualiza um chamado existente
    Atualiza título, descrição, solicitante, prioridade e status no SQLite, preservando o id. Não cria chamados novos.
    ---
    tags:
      - Chamados
    consumes:
      - application/json
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
        description: Id do chamado.
      - in: body
        name: body
        required: true
        description: Novos dados do chamado.
        schema:
          $ref: '#/definitions/ChamadoAtualizacao'
    responses:
      200:
        description: Chamado atualizado.
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: JSON inválido ou campos obrigatórios ausentes.
        schema:
          $ref: '#/definitions/Erro'
      404:
        description: Chamado não encontrado.
        schema:
          $ref: '#/definitions/Erro'
    """
    if buscar_chamado(chamado_id) is None:
        return nao_encontrado()

    dados = request.get_json(silent=True)
    erro = validar(dados, CAMPOS)
    if erro:
        return {"mensagem": erro}, 400

    conexao = get_db()
    conexao.execute(
        "UPDATE chamados SET titulo = ?, descricao = ?, solicitante = ?, "
        "status = ?, prioridade = ? WHERE id = ?",
        (*(dados[c] for c in CAMPOS), chamado_id),
    )
    conexao.commit()
    return buscar_chamado(chamado_id), 200


@app.delete("/chamados/<int:chamado_id>")
def excluir_chamado(chamado_id):
    """Exclui um chamado
    Remove o chamado correspondente ao id informado.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
        description: Id do chamado.
    responses:
      204:
        description: Chamado removido. Resposta sem corpo.
      404:
        description: Chamado não encontrado.
        schema:
          $ref: '#/definitions/Erro'
    """
    if buscar_chamado(chamado_id) is None:
        return nao_encontrado()

    conexao = get_db()
    conexao.execute("DELETE FROM chamados WHERE id = ?", (chamado_id,))
    conexao.commit()
    return "", 204
