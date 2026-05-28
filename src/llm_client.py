# llm_client.py
# Factory de cliente LLM — suporta OpenAI (API) e Ollama (local).
# Centraliza configuração para todo o projeto.

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()


def get_llm_client() -> OpenAI:
    """Retorna um cliente OpenAI compatível (OpenAI API ou Ollama local)."""
    if PROVIDER == "ollama":
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        return OpenAI(
            base_url=f"{host}/v1",
            api_key="ollama",  # Ollama não valida a chave
        )
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def get_model_name() -> str:
    """Retorna o nome do modelo conforme o provider."""
    if PROVIDER == "ollama":
        return os.getenv("OLLAMA_MODEL", "llama3.2")
    return "gpt-4o-mini"


def is_local() -> bool:
    """True se estiver usando modelo local (Ollama)."""
    return PROVIDER == "ollama"
