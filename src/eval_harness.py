# eval_harness.py
# Framework de avaliacao — construido na Aula 1, usado em TODAS as aulas.
# Fornecido como template; os alunos expandem com casos especificos da sua frente.
#
# Uso:
#   python src/eval_harness.py          # relatorio completo (le eval/eval_cases.json)
#   pytest eval/ -v                     # testes automatizados

import json
import os
import time
import tiktoken
from typing import Callable
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# Configuracao — le provider do .env
# ============================================================

PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()

# Pricing por 1M tokens (input, output) — Maio 2026
PRICING = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
}

DEFAULT_MODEL = "gpt-4o-mini"


def _get_model_name() -> str:
    if PROVIDER == "ollama":
        return os.getenv("OLLAMA_MODEL", "llama3.2")
    return DEFAULT_MODEL


# ============================================================
# Funcoes de Medicao
# ============================================================

def get_encoder(model: str = DEFAULT_MODEL):
    """Retorna o encoder tiktoken para o modelo."""
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        return tiktoken.get_encoding("cl100k_base")


def measure_latency(fn: Callable, *args, **kwargs):
    """Mede tempo total de uma chamada.

    Retorna (resultado, dict com total_ms).
    """
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    total_ms = round((time.perf_counter() - start) * 1000, 2)
    return result, {"total_ms": total_ms}


def measure_cost(prompt: str, response: str, model: str = DEFAULT_MODEL):
    """Calcula custo de uma chamada com base nos tokens.

    Retorna dict com tokens_in, tokens_out, cost_usd.
    Modelos locais (Ollama) tem custo 0.
    """
    if PROVIDER == "ollama":
        enc = tiktoken.get_encoding("cl100k_base")
        tokens_in = len(enc.encode(prompt))
        tokens_out = len(enc.encode(response))
        return {
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "cost_usd": 0.0,
        }

    enc = get_encoder(model)
    tokens_in = len(enc.encode(prompt))
    tokens_out = len(enc.encode(response))
    price_in, price_out = PRICING.get(model, (0.15, 0.60))
    cost = (tokens_in * price_in + tokens_out * price_out) / 1_000_000
    return {
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost_usd": round(cost, 6),
    }


def load_eval_cases(json_path: str = None) -> list:
    """Carrega eval cases de eval/eval_cases.json."""
    if json_path is None:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        json_path = os.path.join(base_dir, "eval", "eval_cases.json")
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["cases"]


def run_benchmark(fn: Callable, eval_cases: list = None, model: str = None):
    """Executa benchmark completo: latencia e custo para cada caso.

    Cada caso e um dict do eval_cases.json:
        {"id": str, "input": str, "expected": str|None, "category": str, ...}
    Retorna lista de resultados e dict de report agregado.
    """
    if eval_cases is None:
        eval_cases = load_eval_cases()

    model = model or _get_model_name()
    results = []
    for case in eval_cases:
        response, lat = measure_latency(fn, case["input"])
        cost = measure_cost(case["input"], response, model)
        expected = case.get("expected")
        if expected is None:
            correct = False  # v0 deve falhar em fora-do-dominio
        else:
            correct = expected.lower() in response.lower()
        results.append({
            "id": case["id"],
            "category": case.get("category", "geral"),
            "difficulty": case.get("difficulty", "medio"),
            "input": case["input"],
            "expected": expected,
            "response": response,
            "correct": correct,
            "latency_ms": lat["total_ms"],
            "tokens_in": cost["tokens_in"],
            "tokens_out": cost["tokens_out"],
            "cost_usd": cost["cost_usd"],
            "rationale": case.get("rationale", ""),
        })
    return results


def generate_report(results: list) -> dict:
    """Gera report agregado a partir dos resultados individuais."""
    n = len(results)
    correct = sum(1 for r in results if r["correct"])
    latencies = [r["latency_ms"] for r in results]
    avg_lat = sum(latencies) / n if n else 0
    p95_lat = sorted(latencies)[int(n * 0.95)] if n > 0 else 0
    total_cost = sum(r["cost_usd"] for r in results)
    total_tokens = sum(r["tokens_in"] + r["tokens_out"] for r in results)

    # Agrupar por categoria
    by_category = {}
    for r in results:
        cat = r["category"]
        if cat not in by_category:
            by_category[cat] = {"total": 0, "correct": 0}
        by_category[cat]["total"] += 1
        if r["correct"]:
            by_category[cat]["correct"] += 1

    category_accuracy = {
        cat: {"accuracy_pct": round(d["correct"] / d["total"] * 100, 1), "total": d["total"]}
        for cat, d in by_category.items()
    }

    return {
        "accuracy_pct": round(correct / n * 100, 1) if n else 0,
        "correct": correct,
        "total": n,
        "avg_latency_ms": round(avg_lat, 1),
        "p95_latency_ms": round(p95_lat, 1),
        "total_cost_usd": round(total_cost, 6),
        "total_tokens": total_tokens,
        "provider": PROVIDER,
        "model": _get_model_name(),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "by_category": category_accuracy,
    }


def print_report(results: list):
    """Imprime relatorio formatado do benchmark."""
    report = generate_report(results)
    provider_label = "Ollama (local)" if PROVIDER == "ollama" else "OpenAI API"

    print("=" * 70)
    print(f"BENCHMARK REPORT — {report['total']} casos | Provider: {provider_label}")
    print(f"Model: {report['model']} | {report['timestamp']}")
    print("=" * 70)
    print(f"Accuracy:    {report['correct']}/{report['total']} ({report['accuracy_pct']}%)")
    print(f"Avg Latency: {report['avg_latency_ms']}ms | P95: {report['p95_latency_ms']}ms")
    print(f"Total Cost:  ${report['total_cost_usd']:.4f} | Tokens: {report['total_tokens']}")
    print("-" * 70)
    print("By Category:")
    for cat, data in report["by_category"].items():
        print(f"  {cat}: {data['accuracy_pct']}% ({data['total']} cases)")
    print("-" * 70)
    for i, r in enumerate(results):
        status = "PASS" if r["correct"] else "FAIL"
        print(f"[{status}] {r['id']} | {r['category']} | {r['difficulty']}")
        print(f"       Input:    {r['input'][:60]}...")
        print(f"       Expected: {r['expected']}")
        print(f"       Got:      {r['response'][:80]}...")
        print(f"       Latency:  {r['latency_ms']}ms | Cost: ${r['cost_usd']:.4f}")
        print(f"       Rationale: {r['rationale'][:100]}...")
        print()
    print("=" * 70)


def save_report(report: dict, path: str = "eval_report.json"):
    """Salva report em JSON para versionamento no git."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"Report salvo em: {path}")


# ============================================================
# Exemplo de uso (execute para ver o v0 falhando)
# ============================================================

if __name__ == "__main__":
    from src.v0_naive import responde

    print("Carregando eval cases de eval/eval_cases.json...")
    cases = load_eval_cases()
    print(f"Carregados {len(cases)} casos de teste.")
    print()

    results = run_benchmark(responde, cases)
    print_report(results)

    report = generate_report(results)
    save_report(report)
