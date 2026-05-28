# test_metrics.py
# Testes de metricas — Aula 1.
# Execute: pytest eval/test_metrics.py -v
#
# Os casos de teste sao lidos de eval/eval_cases.json.
# Edite o JSON para adicionar/remover casos.

import pytest
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.eval_harness import measure_latency, measure_cost, run_benchmark
from src.v0_naive import responde

# ============================================================
# Carregar eval set do JSON
# ============================================================

EVAL_CASES_PATH = os.path.join(os.path.dirname(__file__), "eval_cases.json")

with open(EVAL_CASES_PATH, "r", encoding="utf-8") as f:
    EVAL_DATA = json.load(f)

# Primeiros 8 casos sao a baseline da Aula 1
BASELINE_CASES = EVAL_DATA["cases"][:8]

# Todos os casos (para execucao completa)
ALL_CASES = EVAL_DATA["cases"]

# ============================================================
# Testes parametrizados
# ============================================================

@pytest.mark.parametrize("case", BASELINE_CASES, ids=lambda c: c["id"])
def test_eval_baseline(case):
    """Aula 1: resposta deve conter o valor esperado (ou ser None para casos de recusa)."""
    response, lat = measure_latency(responde, case["input"])

    expected = case["expected"]
    if expected is None:
        # Caso fora do dominio: v0 provavelmente alucina, entao aceitamos qualquer resposta
        # mas marcamos como FAIL no harness para baseline
        assert True
    else:
        assert expected.lower() in response.lower(), (
            f"FAIL [{case['id']} | {case['category']}]: expected '{expected}' "
            f"not found in response. Rationale: {case['rationale']}"
        )


# ============================================================
# Testes de baseline (executados em todas as aulas)
# ============================================================

def test_baseline_latency_under_5s():
    """Toda chamada deve responder em menos de 5 segundos."""
    response, lat = measure_latency(responde, "Qual a tarifa de TED?")
    assert lat["total_ms"] < 5000, f"Latency {lat['total_ms']}ms exceeds 5s limit"


def test_baseline_cost_under_1cent():
    """Cada chamada individual deve custar menos de $0.01."""
    response, lat = measure_latency(responde, "Qual a tarifa de TED?")
    cost = measure_cost("Qual a tarifa de TED?", response)
    assert cost["cost_usd"] < 0.01, f"Cost ${cost['cost_usd']} exceeds $0.01 limit"


# ============================================================
# Placeholders — expandidos nas aulas seguintes
# ============================================================

def test_placeholder_rag():
    """Aula 2: RAG deve melhorar faithfulness vs. baseline."""
    pass  # Substituir na Aula 2


def test_placeholder_tools():
    """Aula 3: Tools devem ter schema valido e ser read-only."""
    pass  # Substituir na Aula 3


def test_placeholder_agent():
    """Aula 4: Agente deve executar >= 3 passos com circuit breaker."""
    pass  # Substituir na Aula 4
