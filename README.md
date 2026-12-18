# chamados-ads

Filipi Emanuel Pinto Teixeira - ADS UFCA

## Objetivo

API em Flask para o gerenciamento de chamados de TI. A API permite cadastrar, listar, consultar, atualizar e excluir chamados, com documentação interativa feita com Flasgger (Swagger 2.0). Os dados são gravados em um banco **SQLite**, então permanecem depois que a API é reiniciada.

## Requisitos

- Python 3.14 ou superior.
- [uv](https://docs.astral.sh/uv/) instalado.
- O SQLite já vem com o Python (módulo `sqlite3`), não é preciso instalar nada.

## Instalação das dependências

Com o [uv](https://docs.astral.sh/uv/) instalado, rode no terminal, dentro da pasta do projeto:

```bash
uv sync --locked
```

## Banco de dados

O banco é o arquivo `instance/chamados.db`, e a estrutura da tabela está em `schema.sql`. O código de acesso ao banco (`get_db`, fechamento da conexão e o comando `init-db`) fica em `db.py`. A pasta `instance/` está no `.gitignore`, então o banco não vai para o repositório.

O banco é criado automaticamente quando a API inicia. Para inicializá-lo manualmente:

```bash
uv run flask --app app init-db
```

O `schema.sql` usa `CREATE TABLE IF NOT EXISTS`, então inicializar de novo cria um banco novo quando ele não existe e **não apaga** os registros de um banco que já existe. Para recomeçar do zero, pare a API e apague o arquivo `instance/chamados.db`.

## Como executar

```bash
uv run flask --app app run
```

A aplicação ficará disponível em `http://127.0.0.1:5000`.

## Documentação da API

Com o servidor em execução:

| Recurso | Endereço |
|---------|----------|
| Swagger UI | `http://127.0.0.1:5000/apidocs/` |
| Especificação JSON | `http://127.0.0.1:5000/apispec_1.json` |

No GitHub Codespaces, abra a porta `5000` pela aba **Ports** e acrescente `/apidocs/` ao final do endereço.

Os registros dos testes manuais, incluindo a verificação da persistência, estão em [TESTES.md](TESTES.md).

## Endpoints

| Método | Rota             | Descrição                   | Sucesso | Erro |
|--------|------------------|-----------------------------|---------|------|
| GET    | `/`              | Rota inicial da API         | 200     | -    |
| POST   | `/chamados`      | Cadastra um novo chamado    | 201     | 400  |
| GET    | `/chamados`      | Lista todos os chamados     | 200     | -    |
| GET    | `/chamados/{id}` | Consulta um chamado pelo id | 200     | 404  |
| PUT    | `/chamados/{id}` | Atualiza um chamado         | 200     | 400, 404 |
| DELETE | `/chamados/{id}` | Exclui um chamado           | 204     | 404  |

### GET /

```bash
curl http://127.0.0.1:5000/
```

Resposta esperada:

```json
{"mensagem": "API funcionando"}
```

### POST /chamados

Cadastra um chamado. O corpo deve ser um JSON com os campos `titulo`, `descricao`, `solicitante` e `prioridade`. O banco gera um `id` inteiro único, que não é reaproveitado depois de uma exclusão, e o `status` inicial é `aberto`. Campos ausentes ou vazios retornam `400`.

Exemplo de cadastro:

```bash
curl -X POST http://127.0.0.1:5000/chamados \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Impressora sem conexão",
    "descricao": "A impressora do laboratório não aparece na rede.",
    "solicitante": "Ana",
    "prioridade": "media"
  }'
```

Resposta (status `201`):

```json
{
  "id": 1,
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media",
  "status": "aberto"
}
```

É possível cadastrar vários chamados sem sobrescrever os anteriores.

### GET /chamados

Retorna status `200` e uma lista JSON com todos os chamados cadastrados.

```bash
curl http://127.0.0.1:5000/chamados
```

Quando não há chamados, a resposta é:

```json
[]
```

### GET /chamados/{id}

Retorna status `200` e os dados do chamado quando o identificador existe.

```bash
curl http://127.0.0.1:5000/chamados/1
```

Quando o identificador não existe, retorna status `404` e:

```json
{
  "mensagem": "Chamado não encontrado"
}
```

### PUT /chamados/{id}

Atualiza os campos `titulo`, `descricao`, `solicitante`, `status` e `prioridade` (todos obrigatórios), preservando o `id`. Retorna status `200` e o chamado atualizado.

```bash
curl -X PUT http://127.0.0.1:5000/chamados/1 \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Impressora reconectada",
    "descricao": "Cabo de rede substituído, aguardando confirmação.",
    "solicitante": "Ana",
    "status": "em andamento",
    "prioridade": "baixa"
  }'
```

Quando o identificador não existe, retorna status `404` e nenhum chamado é criado.

### DELETE /chamados/{id}

Remove o chamado e retorna status `204`, sem corpo.

```bash
curl -i -X DELETE http://127.0.0.1:5000/chamados/1
```

Quando o identificador não existe, retorna status `404` e a mensagem `Chamado não encontrado`.

## Observações

- As respostas da API são em JSON, exceto o `204` da exclusão, que não tem corpo.
- Todas as consultas ao banco usam SQL parametrizado.
- Para conferir a persistência: cadastre, pare a API (`Ctrl+C`), inicie de novo e consulte.
