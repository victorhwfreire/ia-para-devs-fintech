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

## Passo a Passo — Como Usar Este Repositório

### 1. Setup do Ambiente

```bash
# Clonar o repositório
git clone https://github.com/victorhwfreire/ia-para-devs-fintech.git
cd ia-para-devs-fintech

# Criar e ativar ambiente virtual
python -m venv .venv
source .venv/Scripts/activate  # Windows
# source .venv/bin/activate    # Mac/Linux

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Edite .env com seu provider e chave
```

### 2. Escolher Provider (OpenAI ou Ollama)

Edite o arquivo `.env`:

**Track A — OpenAI (API paga):**
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-sua-chave-aqui
```

**Track B — Ollama (modelo local, gratuito):**
```bash
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

> **Importante:** O código-fonte é **idêntico** nas duas tracks. A mudança acontece apenas no `.env`. O `llm_client.py` abstrai tudo.

> **Pré-requisito Ollama:** instale em https://ollama.com/download e execute `ollama pull llama3.2` antes.

### 3. Reconstruir o Banco SQLite (se necessário)

```bash
# O banco fintech.db já está no repositório.
# Se precisar reconstruir:
python db/build_db.py
```

Isso executa `db/seed.sql` e gera `db/fintech.db` com:
- Tabela `contas` (id, titular, saldo)
- Tabela `transacoes` (id, conta_id, tipo, valor, data, categoria)
- Dados de exemplo para testes

### 4. Executar o v0 (Wrapper Ingênuo)

```bash
python src/v0_naive.py
```

Observe que o v0 **não consulta o banco** e **não cita fontes**. As respostas parecem plausíveis, mas estão erradas.

### 5. Executar o Eval Harness (Aula 1)

```bash
# Relatório completo com métricas
python src/eval_harness.py
```

Isso:
- Carrega os 8 casos de baseline de `eval/eval_cases.json` (já fornecidos)
- Executa cada caso contra o v0
- Mede precisão, latência (P50/P95), custo ($), tokens
- Gera `eval_report.json` (versione este arquivo no git)
- Imprime relatório por categoria no terminal

```bash
# Testes automatizados com pytest
pytest eval/test_metrics.py -v
```

Os testes de conteúdo **vão falhar** — isso é ESPERADO. O v0 é propositalmente quebrado.

### 6. Preencher a Tabela de Progresso

Após executar o harness, preencha a linha do v1 no README:

```markdown
| Versão | Aula | Técnica | Precisão (%) | Latência (ms) | Custo ($) |
|---|---|---|---|---|---|
| v0 | pré-A1 | Naive | 0% | 450 | 0.002 |
| v1 | Aula 1 | Eval Harness | *(baseline)* | *(baseline)* | *(baseline)* |
```

**Regra:** só preencha com números reais do `eval_report.json`. Não estime.

### 7. Versionar com Tags Git

```bash
git add .
git commit -m "v1: eval harness + baseline documentada"
git tag v1
```

Repita para cada aula:
- `git tag v2` (RAG)
- `git tag v3` (Tools)
- `git tag v4` (Agentes)

### 8. Aulas Seguintes — Re-executar o Mesmo Harness

```bash
# Aula 2 (RAG) — após implementar pipeline_v2.py
python src/eval_harness.py
# Compare com baseline v1

# Aula 3 (Tools) — após implementar tools_v3.py
pytest eval/test_tools.py -v
python src/eval_harness.py

# Aula 4 (Agentes) — após implementar agent_v4.py
pytest eval/test_agent.py -v
python src/eval_harness.py
```

O eval set é o **mesmo** em todas as aulas. A comparação é justa.

### 9. Entender o Eval Set

Os casos de teste estão em `eval/eval_cases.json` (já fornecido, não precisa criar). Cada caso tem:
- `id`: identificador único (f5-01, f5-02...)
- `category`: tarifas, produtos, comparativos, sql_readonly, fora_do_dominio
- `difficulty`: facil, medio, dificil
- `input`: pergunta do usuário
- `expected`: resposta esperada (ou null para fora do domínio)
- `expected_source`: produtos-tarifas.md ou fintech.db
- `rationale`: por que este caso existe (leia este campo!)

**Baseline Aula 1 = primeiros 8 casos (f5-01 a f5-08).** Casos 9-16 testam funcionalidades avançadas (RAG, tools, fora do domínio).

### 10. Troubleshooting

| Problema | Solução |
|---|---|
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| `OPENAI_API_KEY not found` | Defina `LLM_PROVIDER=ollama` ou preencha a chave |
| `pytest not found` | `pip install pytest` |
| `fintech.db não existe` | `python db/build_db.py` |
| Testes de conteúdo falham | **Esperado** — v0 é propositalmente quebrado |
| Latência > 5s | Verifique conexão; use `gpt-4o-mini` ou Ollama |
| `Connection refused` (Ollama) | Verifique se `ollama serve` está rodando |
| Modelo Ollama não encontrado | Execute `ollama pull llama3.2` antes |
| Custo aparece como $0.0000 | **Esperado** — modelos locais têm custo zero |
| `FileNotFoundError: eval_cases.json` | Verifique se está em `eval/eval_cases.json` |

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
