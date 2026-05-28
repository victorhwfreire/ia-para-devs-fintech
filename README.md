# F5 — Financeiro / Fintech · IA Para Devs · Módulo 4 (v4)

> **Frente:** Financeiro / Fintech — responde sobre extratos, transações e produtos financeiros.
> **Evolução:** v0 → v1 (eval) → v2 (RAG) → v3 (Tools) → v4 (Agentes + Decisão).

---

## Estrutura

```
├── docs/
│   ├── GLOSSARY.md          # jargão explicado com exemplos
│   └── produtos-tarifas.md  # termos e tarifas
├── db/
│   ├── seed.sql             # schema e dados iniciais
│   ├── build_db.py          # gera fintech.db
│   └── fintech.db           # banco SQLite (gerado)
├── src/
│   ├── v0_naive.py          # wrapper ingênuo (fornecido)
│   ├── eval_harness.py      # harness de avaliação (Aula 1)
│   ├── pipeline_v2.py       # RAG (Aula 2)
│   ├── tools_v3.py          # Ferramentas/MCP (Aula 3)
│   └── agent_v4.py          # Agente ReAct (Aula 4)
├── eval/
│   ├── test_metrics.py      # métricas (Aula 1)
│   ├── test_rag.py          # RAG (Aula 2)
│   ├── test_tools.py        # tools (Aula 3)
│   └── test_agent.py        # agente (Aula 4)
└── README.md                # baseline de métricas + decisões
```

---

## Tabela de Métricas (preencha a cada aula)

Re-execute `pytest eval/ -v` após cada aula e atualize esta tabela.

| Versão | Aula | Técnica | Precisão (%) | Latência (ms) | Custo ($) |
|---|---|---|---|---|---|
| v0 | pré-A1 | Naive | ___ | ___ | ___ |
| v1 | Aula 1 | Eval Harness | *(baseline)* | *(baseline)* | *(baseline)* |
| v2 | Aula 2 | RAG | ___ | ___ | ___ |
| v3 | Aula 3 | Tools | ___ | ___ | ___ |
| v4 | Aula 4 | Agente | ___ | ___ | ___ |

---

## Registro de Versões

### v0 — Wrapper Ingênuo
- Data: ___
- O que é: wrapper de LLM sem RAG, sem tools, sem métricas.
- Problemas conhecidos: alucina valores, não consulta banco, não cita fontes.

### v1 — Eval Harness
- Data: ___
- O que mudou: ___
- Baseline capturada: ___

### v2 — RAG e Grounding
- Data: ___
- O que mudou: ___
- Métricas vs. baseline: ___
- Trade-off: ___

### v3 — Ferramentas e MCP
- Data: ___
- O que mudou: ___
- Métricas vs. v2: ___
- Trade-off: ___

### v4 — Agentes
- Data: ___
- O que mudou: ___
- Métricas vs. v3: ___
- Trade-off: ___

---

## Decisão Final (Aula 4 — Individual)

Cada aluno preenche individualmente:

```
### [Seu Nome] — Deploy como Agente ou Manter Pipeline?

| Versão | Técnica | Precisão (%) | Latência (ms) | Custo ($) |
|---|---|---|---|---|
| v0 | Naive | ... | ... | ... |
| v2 | RAG | ... | ... | ... |
| v3 | Tools | ... | ... | ... |
| v4 | Agente | ... | ... | ... |

### Decisão: [Agente / Pipeline]

### Justificativa:
[2-3 parágrafos conectando os números ao domínio de fintech]
```

**Critérios de avaliação:**
- Usa números reais do eval harness
- Identifica o trade-off central (qualidade vs. custo/latência)
- Toma posição clara
- Conecta a decisão ao domínio (fintech exige precisão numérica e compliance)

---

## Reflexão do Aluno

Após cada aula, cada aluno responde (3 linhas no README):

1. Hoje eu aprendi...
2. O trade-off que tomamos foi...
3. Ainda não entendo...

---

## Como rodar os evals

```bash
# Executar todos os testes de métricas
pytest eval/test_metrics.py -v

# Executar com relatório detalhado
pytest eval/ -v --tb=short
```

**O eval harness é a ferramenta central do módulo.** Construído na Aula 1, re-executado em todas as aulas seguintes. Se algo quebrou, o harness mostra.

---

## Checklist de Segurança

- [ ] Nunca commitar `.env` ou chaves de API.
- [ ] SQL é read-only com prepared statements.
- [ ] Nenhuma tool executa código arbitrário.
- [ ] Logs não contêm PII (CPF, nome, conta_id).
- [ ] Agente tem circuit breaker e max_iterations.

---

## Stack

- **Embeddings:** `text-embedding-3-small` (ou `BGE-M3` para PT-BR)
- **LLM API:** `gpt-4o-mini` / `gpt-4o`
- **LLM Local (Ollama):** `llama3.2`, `phi4`, `qwen2.5`, `mistral`
- **Vector Store:** ChromaDB
- **Banco:** SQLite (modo read-only)
- **Evals:** pytest, tiktoken, pandas
- **Agentes:** OpenAI function calling (compatível com Ollama via endpoint `/v1`)

---

*F5 Fintech · IA Para Devs · CESAR School · v4*
