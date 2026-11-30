# chamados-ads

Filipi Emanuel Pinto Teixeira - ADS UFCA

## Objetivo

API em Flask para o gerenciamento de chamados de TI. Nesta etapa, a API permite cadastrar, listar e consultar chamados por identificador. Os dados ficam armazenados **em memória** (não há banco de dados), então são perdidos quando o servidor é reiniciado.

## Instalação das dependências

Com o [uv](https://docs.astral.sh/uv/) instalado, rode no terminal, dentro da pasta do projeto:

```bash
uv sync --locked
```

## Como executar

```bash
uv run flask --app app run
```

A aplicação ficará disponível em `http://127.0.0.1:5000`.

## Endpoints

| Método | Rota             | Descrição                         | Sucesso | Erro |
|--------|------------------|-----------------------------------|---------|------|
| GET    | `/`              | Rota inicial da API               | 200     | -    |
| POST   | `/chamados`      | Cadastra um novo chamado          | 201     | -    |
| GET    | `/chamados`      | Lista todos os chamados           | 200     | -    |
| GET    | `/chamados/{id}` | Consulta um chamado pelo id       | 200     | 404  |

### GET /

```bash
curl http://127.0.0.1:5000/
```

Resposta esperada:

```json
{"mensagem": "API funcionando"}
```

### POST /chamados

Cadastra um chamado. O corpo deve ser um JSON com os campos `titulo`, `descricao`, `solicitante` e `prioridade`. A API gera um `id` inteiro e único durante a execução e define o `status` inicial como `aberto`.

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

## Observações

- Todas as respostas são em JSON (`Content-Type: application/json`).
- Atualização, exclusão, filtros e validação completa de entradas não fazem parte desta etapa.
