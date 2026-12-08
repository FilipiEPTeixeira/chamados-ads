# Testes manuais do CRUD

Roteiro executado em 07/12/2026 pela Swagger UI (`/apidocs/`), usando **Try it out** e **Execute**, com os cliques automatizados por um script (Playwright). O servidor foi recém-iniciado e o código não foi alterado durante a sequência.

## Resumo

| Passo | Operação | Resultado esperado | Status observado | Situação |
|---|---|---|---|---|
| 1 | Listar sem registros | `200` e array vazio. | 200 | Sucesso |
| 2 | Cadastrar dois chamados diferentes | `201` em ambos, com IDs distintos e status inicial `aberto`. | 201, 201 | Sucesso |
| 3 | Listar os chamados | Os dois registros cadastrados. | 200 | Sucesso |
| 4 | Consultar cada chamado pelo ID | `200` e os dados correspondentes. | 200, 200 | Sucesso |
| 5 | Atualizar o primeiro chamado | `200`, mesmo ID e campos atualizados. | 200 | Sucesso |
| 6 | Consultar os dois chamados novamente | Primeiro atualizado e segundo preservado. | 200, 200 | Sucesso |
| 7 | Excluir o primeiro chamado | `204`, sem corpo. | 204 | Sucesso |
| 8 | Consultar o chamado excluído | `404` e mensagem JSON informando que não foi encontrado. | 404 | Sucesso |
| 9 | Listar novamente | Apenas o segundo chamado. | 200 | Sucesso |
| 10 | Atualizar e excluir um ID inexistente | `404` em ambas as operações, sem alterar os registros existentes. | 404, 404 (listagem: 200) | Sucesso |

## Detalhes de cada cenário

### 1. Listar sem registros

- **Operação executada:** `GET /chamados`
- **Resultado esperado:** `200` e array vazio.
- **Status observado:** 200
- **Resultado observado:** `200` com `[]`.
- **Situação:** Sucesso

`GET /chamados` → **200**

Resposta:

```json
[]
```

### 2. Cadastrar dois chamados diferentes

- **Operação executada:** `POST /chamados`, `POST /chamados`
- **Resultado esperado:** `201` em ambos, com IDs distintos e status inicial `aberto`.
- **Status observado:** 201, 201
- **Resultado observado:** `201` em ambos, IDs `1` e `2`, status `aberto`.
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
- **Resultado esperado:** Os dois registros cadastrados.
- **Status observado:** 200
- **Resultado observado:** `200` com os chamados `1` e `2`.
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
- **Resultado esperado:** `200` e os dados correspondentes.
- **Status observado:** 200, 200
- **Resultado observado:** `200` nas duas consultas, com os dados de cada chamado.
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

### 5. Atualizar o primeiro chamado

- **Operação executada:** `PUT /chamados/1`
- **Resultado esperado:** `200`, mesmo ID e campos atualizados.
- **Status observado:** 200
- **Resultado observado:** `200`, ID `1` preservado e os cinco campos atualizados.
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

### 6. Consultar os dois chamados novamente

- **Operação executada:** `GET /chamados/1`, `GET /chamados/2`
- **Resultado esperado:** Primeiro atualizado e segundo preservado.
- **Status observado:** 200, 200
- **Resultado observado:** `200` nas duas; o `1` aparece atualizado e o `2` sem alterações.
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

### 7. Excluir o primeiro chamado

- **Operação executada:** `DELETE /chamados/1`
- **Resultado esperado:** `204`, sem corpo.
- **Status observado:** 204
- **Resultado observado:** `204` com corpo vazio (0 bytes).
- **Situação:** Sucesso

`DELETE /chamados/1` → **204**

Resposta sem corpo.

### 8. Consultar o chamado excluído

- **Operação executada:** `GET /chamados/1`
- **Resultado esperado:** `404` e mensagem JSON informando que não foi encontrado.
- **Status observado:** 404
- **Resultado observado:** `404` com a mensagem `Chamado não encontrado`.
- **Situação:** Sucesso

`GET /chamados/1` → **404**

Resposta:

```json
{
  "mensagem": "Chamado não encontrado"
}
```

### 9. Listar novamente

- **Operação executada:** `GET /chamados`
- **Resultado esperado:** Apenas o segundo chamado.
- **Status observado:** 200
- **Resultado observado:** `200` apenas com o chamado `2`.
- **Situação:** Sucesso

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
- **Resultado esperado:** `404` em ambas as operações, sem alterar os registros existentes.
- **Status observado:** 404, 404 (listagem: 200)
- **Resultado observado:** `404` no `PUT` e no `DELETE`; a listagem seguinte continuou só com o chamado `2`, inalterado.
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

## Falhas encontradas e correções

Antes do roteiro, o código da tag `semana-02` foi executado e apresentou as falhas abaixo. Todas foram corrigidas, e os resultados acima são da execução com o código corrigido.

| Falha observada | Causa | Correção |
|---|---|---|
| `POST /chamados` retornava `404` | As rotas estavam como `/chamado`, no singular | Rotas renomeadas para `/chamados` |
| `POST /chamado` retornava `500` (`NameError`) | `proximo_id` e a lista de chamados não eram inicializados | Criadas as variáveis `chamados = []` e `proximo_id = 1` |
| `GET /chamado/1` retornava `500` (`UnboundLocalError`) | A variável do laço tinha o mesmo nome da coleção | Coleção renomeada para `chamados` e busca movida para `buscar_chamado` |
| Cadastro responderia `200`, com o chamado dentro de outro objeto e sem `status` | Retorno diferente do especificado | `POST` retorna `201` com o próprio chamado e `status` igual a `aberto` |
