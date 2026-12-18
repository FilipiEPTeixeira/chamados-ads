# Testes manuais da persistência em SQLite

Roteiro executado em 18/12/2026 pela Swagger UI (`/apidocs/`), usando **Try it out** e **Execute**, com os cliques automatizados por um script (Playwright). Entre as etapas o servidor foi parado e iniciado de novo (`uv run flask --app app run`), e o conteúdo de `instance/chamados.db` foi conferido direto no arquivo. A exceção é o JSON quebrado do passo 11, que a Swagger UI não envia e foi testado com `curl`. O banco foi apagado antes de começar.

Os IDs abaixo foram os retornados pela API nesta execução.

## Resumo

| Passo | Operação | Resultado esperado | Status observado | Situação |
|---|---|---|---|---|
| 1 | Banco novo: listar sem registros | `200` e `[]`. | 200 | Sucesso |
| 2 | Cadastrar dois chamados | `201` em ambos, IDs distintos e status `aberto`. | 201, 201 | Sucesso |
| 3 | Listar os chamados | Os dois chamados cadastrados. | 200 | Sucesso |
| 4 | Consultar cada chamado pelo ID | `200` e os dados de cada chamado. | 200, 200 | Sucesso |
| 5 | Reiniciar a API e consultar o cadastro | Os dois chamados continuam existindo. | 200, 200 | Sucesso |
| 6 | Atualizar o primeiro chamado | `200`, mesmo ID e campos atualizados. | 200 | Sucesso |
| 7 | Reiniciar a API e consultar a atualização | Primeiro chamado atualizado e segundo inalterado. | 200, 200 | Sucesso |
| 8 | Excluir o primeiro chamado | `204`, sem corpo. | 204 | Sucesso |
| 9 | Reiniciar a API e consultar o chamado excluído | `404` para o excluído; a listagem só com o segundo. | 404, 200 | Sucesso |
| 10 | Atualizar e excluir um ID inexistente | `404` em ambas, sem alterar os registros. | 404, 404 (listagem: 200) | Sucesso |
| 11 | Validação de entrada | `400` com mensagem JSON e nada gravado. | 400, 400, 400 (listagem: 200) | Sucesso |
| 12 | Novo cadastro depois da exclusão | Novo ID, sem reaproveitar os já usados (`1` e `2`). | 201 | Sucesso |
| 13 | Texto malicioso no cadastro (injeção de SQL) | Gravado como texto comum; a tabela continua existindo. | 201, 200 | Sucesso |

## Inicialização repetida do banco

Com a API parada e dados gravados, rodou-se `uv run flask --app app init-db`. Os registros continuaram idênticos, porque o `schema.sql` usa `CREATE TABLE IF NOT EXISTS`. **Sucesso.**

## Detalhes de cada cenário

### 1. Banco novo: listar sem registros

- **Operação executada:** `GET /chamados`
- **Resultado esperado:** `200` e `[]`.
- **Status observado:** 200
- **Resultado observado:** `200` com `[]`. O banco `instance/chamados.db` foi criado na inicialização, vazio.
- **Situação:** Sucesso

`GET /chamados` → **200**

Resposta:

```json
[]
```

### 2. Cadastrar dois chamados

- **Operação executada:** `POST /chamados`, `POST /chamados`
- **Resultado esperado:** `201` em ambos, IDs distintos e status `aberto`.
- **Status observado:** 201, 201
- **Resultado observado:** `201` em ambos, IDs `1` e `2` e status `aberto`.
- **Situação:** Sucesso

`POST /chamados` → **201**

JSON enviado:

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media"
}
```

Resposta:

```json
{
  "descricao": "A impressora do laboratório não aparece na rede.",
  "id": 1,
  "prioridade": "media",
  "solicitante": "Ana",
  "status": "aberto",
  "titulo": "Impressora sem conexão"
}
```

`POST /chamados` → **201**

JSON enviado:

```json
{
  "titulo": "Computador não liga",
  "descricao": "O computador da secretaria não dá sinal de energia.",
  "solicitante": "Bruno",
  "prioridade": "alta"
}
```

Resposta:

```json
{
  "descricao": "O computador da secretaria não dá sinal de energia.",
  "id": 2,
  "prioridade": "alta",
  "solicitante": "Bruno",
  "status": "aberto",
  "titulo": "Computador não liga"
}
```

### 3. Listar os chamados

- **Operação executada:** `GET /chamados`
- **Resultado esperado:** Os dois chamados cadastrados.
- **Status observado:** 200
- **Resultado observado:** `200` com os dois chamados.
- **Situação:** Sucesso

`GET /chamados` → **200**

Resposta:

```json
[
  {
    "descricao": "A impressora do laboratório não aparece na rede.",
    "id": 1,
    "prioridade": "media",
    "solicitante": "Ana",
    "status": "aberto",
    "titulo": "Impressora sem conexão"
  },
  {
    "descricao": "O computador da secretaria não dá sinal de energia.",
    "id": 2,
    "prioridade": "alta",
    "solicitante": "Bruno",
    "status": "aberto",
    "titulo": "Computador não liga"
  }
]
```

### 4. Consultar cada chamado pelo ID

- **Operação executada:** `GET /chamados/1`, `GET /chamados/2`
- **Resultado esperado:** `200` e os dados de cada chamado.
- **Status observado:** 200, 200
- **Resultado observado:** `200` nas duas consultas, com os dados corretos.
- **Situação:** Sucesso

`GET /chamados/1` → **200**

Resposta:

```json
{
  "descricao": "A impressora do laboratório não aparece na rede.",
  "id": 1,
  "prioridade": "media",
  "solicitante": "Ana",
  "status": "aberto",
  "titulo": "Impressora sem conexão"
}
```

`GET /chamados/2` → **200**

Resposta:

```json
{
  "descricao": "O computador da secretaria não dá sinal de energia.",
  "id": 2,
  "prioridade": "alta",
  "solicitante": "Bruno",
  "status": "aberto",
  "titulo": "Computador não liga"
}
```

### 5. Reiniciar a API e consultar o cadastro

- **Operação executada:** `GET /chamados`, `GET /chamados/1`
- **Resultado esperado:** Os dois chamados continuam existindo.
- **Status observado:** 200, 200
- **Resultado observado:** Após parar e iniciar o servidor, a listagem e a consulta por ID retornaram os dados cadastrados. Conferido também no arquivo do banco.
- **Situação:** Sucesso

`GET /chamados` → **200**

Resposta:

```json
[
  {
    "descricao": "A impressora do laboratório não aparece na rede.",
    "id": 1,
    "prioridade": "media",
    "solicitante": "Ana",
    "status": "aberto",
    "titulo": "Impressora sem conexão"
  },
  {
    "descricao": "O computador da secretaria não dá sinal de energia.",
    "id": 2,
    "prioridade": "alta",
    "solicitante": "Bruno",
    "status": "aberto",
    "titulo": "Computador não liga"
  }
]
```

`GET /chamados/1` → **200**

Resposta:

```json
{
  "descricao": "A impressora do laboratório não aparece na rede.",
  "id": 1,
  "prioridade": "media",
  "solicitante": "Ana",
  "status": "aberto",
  "titulo": "Impressora sem conexão"
}
```

### 6. Atualizar o primeiro chamado

- **Operação executada:** `PUT /chamados/1`
- **Resultado esperado:** `200`, mesmo ID e campos atualizados.
- **Status observado:** 200
- **Resultado observado:** `200`, ID preservado e os cinco campos atualizados.
- **Situação:** Sucesso

`PUT /chamados/1` → **200**

JSON enviado:

```json
{
  "titulo": "Impressora reconectada",
  "descricao": "Cabo de rede substituído, aguardando confirmação.",
  "solicitante": "Ana",
  "status": "em andamento",
  "prioridade": "baixa"
}
```

Resposta:

```json
{
  "descricao": "Cabo de rede substituído, aguardando confirmação.",
  "id": 1,
  "prioridade": "baixa",
  "solicitante": "Ana",
  "status": "em andamento",
  "titulo": "Impressora reconectada"
}
```

### 7. Reiniciar a API e consultar a atualização

- **Operação executada:** `GET /chamados/1`, `GET /chamados/2`
- **Resultado esperado:** Primeiro chamado atualizado e segundo inalterado.
- **Status observado:** 200, 200
- **Resultado observado:** Após novo reinício, o primeiro continuou atualizado (`em andamento`) e o segundo ficou sem alterações.
- **Situação:** Sucesso

`GET /chamados/1` → **200**

Resposta:

```json
{
  "descricao": "Cabo de rede substituído, aguardando confirmação.",
  "id": 1,
  "prioridade": "baixa",
  "solicitante": "Ana",
  "status": "em andamento",
  "titulo": "Impressora reconectada"
}
```

`GET /chamados/2` → **200**

Resposta:

```json
{
  "descricao": "O computador da secretaria não dá sinal de energia.",
  "id": 2,
  "prioridade": "alta",
  "solicitante": "Bruno",
  "status": "aberto",
  "titulo": "Computador não liga"
}
```

### 8. Excluir o primeiro chamado

- **Operação executada:** `DELETE /chamados/1`
- **Resultado esperado:** `204`, sem corpo.
- **Status observado:** 204
- **Resultado observado:** `204` com corpo vazio (0 bytes).
- **Situação:** Sucesso

`DELETE /chamados/1` → **204**

Resposta sem corpo.

### 9. Reiniciar a API e consultar o chamado excluído

- **Operação executada:** `GET /chamados/1`, `GET /chamados`
- **Resultado esperado:** `404` para o excluído; a listagem só com o segundo.
- **Status observado:** 404, 200
- **Resultado observado:** Após o terceiro reinício, o chamado excluído retornou `404` com mensagem JSON e a listagem trouxe só o segundo.
- **Situação:** Sucesso

`GET /chamados/1` → **404**

Resposta:

```json
{
  "mensagem": "Chamado não encontrado"
}
```

`GET /chamados` → **200**

Resposta:

```json
[
  {
    "descricao": "O computador da secretaria não dá sinal de energia.",
    "id": 2,
    "prioridade": "alta",
    "solicitante": "Bruno",
    "status": "aberto",
    "titulo": "Computador não liga"
  }
]
```

### 10. Atualizar e excluir um ID inexistente

- **Operação executada:** `PUT /chamados/9999`, `DELETE /chamados/9999`, `GET /chamados`
- **Resultado esperado:** `404` em ambas, sem alterar os registros.
- **Status observado:** 404, 404 (listagem: 200)
- **Resultado observado:** `404` no `PUT` e no `DELETE`; a listagem seguinte permaneceu igual.
- **Situação:** Sucesso

`PUT /chamados/9999` → **404**

JSON enviado:

```json
{
  "titulo": "Teste",
  "descricao": "ID inexistente",
  "solicitante": "Carla",
  "status": "aberto",
  "prioridade": "baixa"
}
```

Resposta:

```json
{
  "mensagem": "Chamado não encontrado"
}
```

`DELETE /chamados/9999` → **404**

Resposta:

```json
{
  "mensagem": "Chamado não encontrado"
}
```

`GET /chamados` → **200**

Resposta:

```json
[
  {
    "descricao": "O computador da secretaria não dá sinal de energia.",
    "id": 2,
    "prioridade": "alta",
    "solicitante": "Bruno",
    "status": "aberto",
    "titulo": "Computador não liga"
  }
]
```

### 11. Validação de entrada

- **Operação executada:** `POST /chamados`, `POST /chamados`, `PUT /chamados/2`, `GET /chamados`
- **Resultado esperado:** `400` com mensagem JSON e nada gravado.
- **Status observado:** 400, 400, 400 (listagem: 200)
- **Resultado observado:** `POST` sem campos, `POST` com JSON quebrado e `PUT` incompleto retornaram `400`. A listagem não mudou.
- **Situação:** Sucesso

`POST /chamados` → **400**

JSON enviado:

```json
{
  "titulo": "Sem campos"
}
```

Resposta:

```json
{
  "mensagem": "Campos obrigatórios ausentes ou inválidos (texto não vazio): descricao, solicitante, prioridade"
}
```

`POST /chamados` → **400**

JSON enviado:

```
{json quebrado (via curl)
```

Resposta:

```json
{
  "mensagem": "O corpo da requisição deve ser um objeto JSON"
}
```

`PUT /chamados/2` → **400**

JSON enviado:

```json
{
  "titulo": "x"
}
```

Resposta:

```json
{
  "mensagem": "Campos obrigatórios ausentes ou inválidos (texto não vazio): descricao, solicitante, status, prioridade"
}
```

`GET /chamados` → **200**

Resposta:

```json
[
  {
    "descricao": "O computador da secretaria não dá sinal de energia.",
    "id": 2,
    "prioridade": "alta",
    "solicitante": "Bruno",
    "status": "aberto",
    "titulo": "Computador não liga"
  }
]
```

### 12. Novo cadastro depois da exclusão

- **Operação executada:** `POST /chamados`
- **Resultado esperado:** Novo ID, sem reaproveitar os já usados (`1` e `2`).
- **Status observado:** 201
- **Resultado observado:** `201` com ID `3`, maior que os anteriores (`AUTOINCREMENT`).
- **Situação:** Sucesso

`POST /chamados` → **201**

JSON enviado:

```json
{
  "titulo": "Mouse com defeito",
  "descricao": "Cursor travando.",
  "solicitante": "Carla",
  "prioridade": "baixa"
}
```

Resposta:

```json
{
  "descricao": "Cursor travando.",
  "id": 3,
  "prioridade": "baixa",
  "solicitante": "Carla",
  "status": "aberto",
  "titulo": "Mouse com defeito"
}
```

### 13. Texto malicioso no cadastro (injeção de SQL)

- **Operação executada:** `POST /chamados`, `GET /chamados`
- **Resultado esperado:** Gravado como texto comum; a tabela continua existindo.
- **Status observado:** 201, 200
- **Resultado observado:** O título `x'); DROP TABLE chamados;--` foi gravado como texto e a listagem seguinte funcionou. O SQL é parametrizado.
- **Situação:** Sucesso

`POST /chamados` → **201**

JSON enviado:

```json
{
  "titulo": "x'); DROP TABLE chamados;--",
  "descricao": "d",
  "solicitante": "s",
  "prioridade": "p"
}
```

Resposta:

```json
{
  "descricao": "d",
  "id": 4,
  "prioridade": "p",
  "solicitante": "s",
  "status": "aberto",
  "titulo": "x'); DROP TABLE chamados;--"
}
```

`GET /chamados` → **200**

Resposta:

```json
[
  {
    "descricao": "O computador da secretaria não dá sinal de energia.",
    "id": 2,
    "prioridade": "alta",
    "solicitante": "Bruno",
    "status": "aberto",
    "titulo": "Computador não liga"
  },
  {
    "descricao": "Cursor travando.",
    "id": 3,
    "prioridade": "baixa",
    "solicitante": "Carla",
    "status": "aberto",
    "titulo": "Mouse com defeito"
  },
  {
    "descricao": "d",
    "id": 4,
    "prioridade": "p",
    "solicitante": "s",
    "status": "aberto",
    "titulo": "x'); DROP TABLE chamados;--"
  }
]
```

## Falhas encontradas e correções

Nenhuma falha na execução final. Durante a preparação, só um ajuste no roteiro: a Swagger UI não envia JSON com sintaxe quebrada, então esse caso foi feito com `curl`.
