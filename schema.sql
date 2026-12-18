-- Cria a tabela apenas se ela ainda não existir, então rodar este arquivo
-- de novo não apaga os registros de um banco já inicializado.
CREATE TABLE IF NOT EXISTS chamados (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT NOT NULL,
    descricao   TEXT NOT NULL,
    solicitante TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'aberto',
    prioridade  TEXT NOT NULL
);
