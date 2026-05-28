# v0_naive.py
# Wrapper ingênuo de LLM — fornecido pelo instrutor na Aula 1.
# PROPOSITALMENTE quebrado: não usa RAG, não consulta banco, não cita fontes, alucina.
# Os alunos partem DAQUI. Primeira tarefa: medir o quão quebrado está (Aula 1).
# Evolução: v0 → v1 (eval harness) → v2 (RAG) → v3 (Tools) → v4 (Agentes).

from src.llm_client import get_llm_client, get_model_name

client = get_llm_client()
model = get_model_name()


def responde(pergunta: str) -> str:
    """Wrapper ingênuo: pergunta direto ao LLM, sem contexto dos termos, sem consultar DB."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Você é um assistente de atendimento de um banco digital."},
            {"role": "user", "content": pergunta}
        ]
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print("=== v0 — Wrapper Ingênuo (vai alucinar) ===")
    print(f"Modelo: {model}")
    print()

    perguntas = [
        "Qual a tarifa de TED?",
        "O PIX tem tarifa?",
        "Qual o saldo da conta 1?",
        "Qual a tarifa de DOC?",
    ]

    for pergunta in perguntas:
        print(f"Q: {pergunta}")
        print(f"A: {responde(pergunta)}")
        print("-" * 50)

    print()
    print("NOTA: Este wrapper NÃO tem RAG, NÃO cita fontes, NÃO consulta banco de dados.")
    print("Na Aula 1, você vai construir um eval harness para MEDIR o quão quebrado ele está.")
