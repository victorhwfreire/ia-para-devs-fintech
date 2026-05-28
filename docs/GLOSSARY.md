# Glossário — IA Para Devs · Módulo 4 (v4)

> Definições rápidas com exemplos concretos. Se você não sabe o que é algum desses termos, comece por aqui.
> **v4:** Cada termo agora inclui um exemplo do dia a dia do módulo.

---

## LLM
**Large Language Model.** Modelo que gera texto predizendo a próxima palavra com base em padrões estatísticos. Não "pensa" — completa padrões.
- **Exemplo no módulo:** `gpt-4o-mini` respondendo "Qual a tarifa de TED?" sem consultar nenhum documento → inventa R$ 15,00 (errado).

## RAG
**Retrieval-Augmented Generation.** Busca documentos relevantes antes de gerar resposta, em vez de confiar só no conhecimento do LLM.
- **Exemplo no módulo:** pipeline que busca no PDF de tarifas antes de responder "Qual a tarifa de TED?" → responde R$ 8,90 citando a seção do documento.

## Embedding
Representação numérica (vetor) de texto que captura significado semântico. Textos similares ficam próximos no espaço vetorial.
- **Exemplo no módulo:** "tarifa de transferência" e "custo de TED" geram vetores próximos, mesmo sem compartilhar palavras.

## Chunking
Divisão de documentos longos em pedaços menores para busca por similaridade.
- **Exemplo no módulo:** um PDF de 50 páginas de termos bancários → ~200 chunks de 512 tokens cada. Chunk_size=512, chunk_overlap=50.

## Vector Store
Banco de dados otimizado para buscar vetores por similaridade.
- **Exemplo no módulo:** ChromaDB armazenando embeddings do style guide. Quando você pergunta "snake_case", ele encontra a regra REG-001.

## MCP
**Model Context Protocol.** Protocolo aberto (Anthropic, 2024) para padronizar conexão entre IA e ferramentas externas.
- **Exemplo no módulo:** servidor MCP que expõe a tool `consultar_db` com schema tipado. O cliente chama via JSON-RPC.

## Tool Calling
Padrão em que o LLM decide qual ferramenta chamar e com quais parâmetros, mas não executa código diretamente.
- **Exemplo no módulo:** LLM decide chamar `buscar_diff(pr_id=3)`. O sistema executa e retorna o diff. O LLM então gera a resposta.

## Agente
Sistema de IA que decide autonomamente o próximo passo, usando ferramentas e memória, em vez de seguir pipeline fixo.
- **Exemplo no módulo:** agente ReAct que recebe "por que a fatura subiu?" → decide consultar transações → decide categorizar → decide buscar tarifas → explica a variação.

## ReAct
Padrão arquitetural de agente: Reasoning (raciocinar) + Action (agir) em loop.
- **Exemplo no módulo:** "Pensamento: preciso ver as transações de maio. Ação: consultar_db(conta_id=1, mes=5). Observação: 45 transações. Pensamento: agora preciso categorizar..."

## Faithfulness
Métrica: a resposta é fiel às fontes ou o LLM inventou informação?
- **Exemplo no módulo:** pergunta "Qual a tarifa de TED?", o documento diz R$ 8,90, o LLM respondeu R$ 8,90 → faithfulness = 1.0. Se respondesse R$ 15,00 → 0.

## TTFT
**Time to First Token.** Tempo até o primeiro token aparecer. Métrica crítica de latência percebida.
- **Exemplo no módulo:** v0 (wrapper simples) = 450ms. v2 (RAG) = 780ms. v4 (agente) = 2100ms. O usuário espera 2 segundos no agente. Aceitável?

## Semantic Cache
Cache que armazena resultados por similaridade semântica, não por igualdade exata de string.
- **Exemplo no módulo:** "Qual a tarifa de TED?" e "Quanto custa uma TED?" → mesma resposta do cache, sem chamar o LLM de novo.

## Circuit Breaker
Padrão de resiliência: após N falhas consecutivas, para de tentar por um período.
- **Exemplo no módulo:** agente tenta chamar `consultar_db` 3 vezes e falha → circuit breaker abre → agente responde "não foi possível consultar os dados" em vez de loopar para sempre.

## Prepared Statements
Técnica SQL: query pré-compilada com placeholders (`?`), evitando SQL injection.
- **Exemplo no módulo:** `SELECT * FROM transacoes WHERE conta_id = ?` com parâmetro `(1,)` — seguro. NUNCA: `f"SELECT * FROM transacoes WHERE conta_id = {input}"` — vulnerável.

## PII
**Personally Identifiable Information.** Dados que identificam uma pessoa.
- **Exemplo no módulo:** CPF, nome, número de conta, endereço. Nunca devem aparecer em logs de benchmark ou outputs do agente.

## HITL
**Human-in-the-Loop.** Intervenção humana obrigatória em ações críticas.
- **Exemplo no módulo:** o agente de code review NUNCA mergeia o PR sozinho. Ele gera comentários. Um humano decide.

## Data Poisoning
Ataque: documentos maliciosos injetados na base de conhecimento para manipular respostas.
- **Exemplo no módulo:** alguém adiciona um documento falso ao style guide dizendo "SQL injection é aceitável". O RAG recupera esse documento. O agente aprova código vulnerável.

## Eval Harness
Framework de testes automatizados que mede qualidade, latência e custo de um sistema de IA.
- **Exemplo no módulo:** `pytest eval/ -v` executa casos de teste contra o pipeline e gera tabela de métricas. Construído na Aula 1, usado em todas as aulas seguintes.

---

*Glossário v4 · IA Para Devs — CESAR School · Atualizado com exemplos concretos conforme recomendação do council.*
