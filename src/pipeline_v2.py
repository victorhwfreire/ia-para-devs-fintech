# pipeline_v2.py
# Pipeline RAG - Aula 2.
#
# Arquitetura:
#   Ingestao   -> le docs/produtos-tarifas.md, cria chunks e persiste no ChromaDB
#   Retrieval  -> consulta o ChromaDB usando embedding local via Ollama
#   Generation -> gera a resposta com LLM local via Ollama (gemma3:1b)

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import chromadb
import ollama


OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
LLM_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:1b")
COLLECTION_NAME = "f5_fintech_produtos_tarifas"

SECTION_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class DocumentoRecuperado:
    section: str
    source: str
    text: str
    distance: float


class OllamaEmbedding:
    """Cliente minimo de embedding local via Ollama."""

    def __init__(self, model: str = EMBEDDING_MODEL, host: str = OLLAMA_HOST):
        self.model = model
        self.client = ollama.Client(host=host)

    def embed(self, text: str) -> list[float]:
        try:
            response = self.client.embed(model=self.model, input=text)
            return response["embeddings"][0]
        except (AttributeError, KeyError, TypeError):
            response = self.client.embeddings(model=self.model, prompt=text)
            return response["embedding"]


class Ingestao:
    """Cria e popula a collection ChromaDB com produtos e tarifas."""

    def __init__(
        self,
        docs_path: Path | None = None,
        db_path: Path | None = None,
        embedding: OllamaEmbedding | None = None,
    ):
        project_root = Path(__file__).resolve().parents[1]
        self.docs_path = docs_path or project_root / "docs" / "produtos-tarifas.md"
        self.db_path = db_path or project_root / "db" / "chroma"
        self.embedding = embedding or OllamaEmbedding()
        self.client = chromadb.PersistentClient(path=str(self.db_path))
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def executar(self, force: bool = False) -> None:
        if force:
            self.client.delete_collection(COLLECTION_NAME)
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

        if self.collection.count() > 0:
            return

        chunks = list(self._chunk_sections(self.docs_path.read_text(encoding="utf-8")))
        self.collection.add(
            ids=[chunk["id"] for chunk in chunks],
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[chunk["metadata"] for chunk in chunks],
            embeddings=[self.embedding.embed(chunk["embedding_text"]) for chunk in chunks],
        )

    def _chunk_sections(self, markdown: str) -> Iterable[dict]:
        matches = list(SECTION_RE.finditer(markdown))
        for index, match in enumerate(matches):
            start = match.start()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
            section = markdown[start:end].strip()
            header, _, body = section.partition("\n")
            title = header.lstrip("# ").strip()
            section_id = _slug(title)
            text = body.strip()
            yield {
                "id": section_id,
                "text": text,
                "embedding_text": f"{title}\n{text}",
                "metadata": {
                    "section": title,
                    "source": "produtos-tarifas.md",
                },
            }


class Retrieval:
    """Recupera secoes relevantes no ChromaDB."""

    def __init__(
        self,
        db_path: Path | None = None,
        embedding: OllamaEmbedding | None = None,
        auto_ingest: bool = True,
    ):
        project_root = Path(__file__).resolve().parents[1]
        self.db_path = db_path or project_root / "db" / "chroma"
        self.embedding = embedding or OllamaEmbedding()
        self.client = chromadb.PersistentClient(path=str(self.db_path))
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        if auto_ingest and self.collection.count() == 0:
            Ingestao(db_path=self.db_path, embedding=self.embedding).executar()

    def buscar(self, pergunta: str, top_k: int = 3) -> list[DocumentoRecuperado]:
        result = self.collection.query(
            query_embeddings=[self.embedding.embed(pergunta)],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        documentos: list[DocumentoRecuperado] = []
        for text, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            documentos.append(
                DocumentoRecuperado(
                    section=str(metadata["section"]),
                    source=str(metadata["source"]),
                    text=text,
                    distance=float(distance),
                )
            )
        return documentos


class Generation:
    """Gera a resposta final com gemma3:1b via Ollama."""

    def __init__(self, model: str = LLM_MODEL, host: str = OLLAMA_HOST):
        self.model = model
        self.client = ollama.Client(host=host)

    def gerar(self, pergunta: str, documentos: list[DocumentoRecuperado]) -> str:
        if not documentos:
            return "Nao encontrei essa informacao na base de produtos e tarifas."

        contexto = "\n\n".join(
            f"[{doc.source} > {doc.section}]\n{doc.text}" for doc in documentos
        )
        prompt = f"""Voce e um assistente de atendimento de um banco digital.
Responda apenas com base no contexto recuperado.
Cite a secao usada como fonte.
Nao invente tarifas, taxas, prazos ou numeros.
Se a informacao nao estiver no contexto, diga que nao encontrou na base.

Contexto recuperado:
{contexto}

Pergunta:
{pergunta}
"""
        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "Responda em portugues, de forma objetiva, citando a fonte documental.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response["message"]["content"]


def responde(pergunta: str) -> str:
    """Alias para compatibilidade com o eval harness."""
    return responde_com_rag(pergunta)


def responde_com_rag(pergunta: str) -> str:
    documentos = Retrieval().buscar(pergunta, top_k=3)
    return Generation().gerar(pergunta, documentos)


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "secao"


if __name__ == "__main__":
    Ingestao().executar()
    perguntas = [
        "Qual a tarifa de TED?",
        "O PIX tem tarifa?",
        "Quanto rende o saldo em conta?",
    ]
    for pergunta in perguntas:
        print(f"Pergunta: {pergunta}")
        print(responde_com_rag(pergunta))
        print("-" * 50)
