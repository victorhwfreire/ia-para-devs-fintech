-- Seed do banco financeiro (mock F5). Read-only para o assistente.
-- Construa com: python build_db.py  (gera fintech.db)

CREATE TABLE IF NOT EXISTS accounts (
    id        INTEGER PRIMARY KEY,
    holder    TEXT NOT NULL,
    balance   REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS transactions (
    id        INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    date      TEXT NOT NULL,           -- ISO YYYY-MM-DD
    category  TEXT NOT NULL,           -- ex.: assinatura, mercado, transporte, tarifa
    description TEXT,
    amount    REAL NOT NULL,           -- negativo = débito, positivo = crédito
    FOREIGN KEY (account_id) REFERENCES accounts(id)
);

INSERT INTO accounts (id, holder, balance) VALUES
    (1, 'Ana Souza', 3250.75),
    (2, 'Bruno Lima', 880.10);

-- Conta 1 — fatura subiu em abril por novas assinaturas + parcelamento
INSERT INTO transactions (account_id, date, category, description, amount) VALUES
    (1, '2026-03-05', 'mercado',     'Supermercado Bom Preço', -320.40),
    (1, '2026-03-10', 'assinatura',  'Streaming A',            -39.90),
    (1, '2026-03-20', 'transporte',  'App de mobilidade',      -88.00),
    (1, '2026-04-05', 'mercado',     'Supermercado Bom Preço', -355.10),
    (1, '2026-04-08', 'assinatura',  'Streaming A',            -39.90),
    (1, '2026-04-09', 'assinatura',  'Streaming B (novo)',     -55.90),
    (1, '2026-04-12', 'assinatura',  'Academia (novo)',        -129.90),
    (1, '2026-04-15', 'tarifa',      'Juros parcelamento fatura', -210.30),
    (1, '2026-04-20', 'transporte',  'App de mobilidade',      -76.50);
