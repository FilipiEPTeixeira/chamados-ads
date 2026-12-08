from flasgger import Swagger
from flask import Flask, request

app = Flask(__name__)

# Informações gerais e modelos reutilizados pela documentação (Swagger 2.0)
modelo_swagger = {
    "swagger": "2.0",
    "info": {
        "title": "API de Chamados de TI",
        "description": "CRUD de chamados com dados armazenados em memória.",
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

# Armazenamento em memória: os dados são perdidos quando o servidor reinicia
chamados = []
proximo_id = 1


def buscar_chamado(chamado_id):
    """Retorna o chamado com o id informado ou None se não existir."""
    for chamado in chamados:
        if chamado["id"] == chamado_id:
            return chamado
    return None


def nao_encontrado():
    return {"mensagem": "Chamado não encontrado"}, 404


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
    Cria um chamado com id gerado pela API e status inicial "aberto".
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
        description: Corpo da requisição não é um JSON válido.
      415:
        description: Content-Type diferente de application/json.
    """
    global proximo_id

    dados = request.get_json()
    chamado = {
        "id": proximo_id,
        "titulo": dados.get("titulo"),
        "descricao": dados.get("descricao"),
        "solicitante": dados.get("solicitante"),
        "status": "aberto",
        "prioridade": dados.get("prioridade"),
    }
    chamados.append(chamado)
    proximo_id += 1

    return chamado, 201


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
    return chamados, 200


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
    Atualiza os campos editáveis e preserva o id. Não cria chamados novos.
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
        description: Corpo da requisição não é um JSON válido.
      404:
        description: Chamado não encontrado.
        schema:
          $ref: '#/definitions/Erro'
      415:
        description: Content-Type diferente de application/json.
    """
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return nao_encontrado()

    dados = request.get_json()
    for campo in ("titulo", "descricao", "solicitante", "status", "prioridade"):
        if campo in dados:
            chamado[campo] = dados[campo]

    return chamado, 200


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
    chamado = buscar_chamado(chamado_id)
    if chamado is None:
        return nao_encontrado()

    chamados.remove(chamado)
    return "", 204
