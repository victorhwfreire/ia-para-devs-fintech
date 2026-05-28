# tools_v3.py
# Ferramentas/MCP — Aula 3.
# TODO: implementar tool consultar_db(query, params) com prepared statements.
# O eval harness deve validar prepared statements e mode=ro.


def consultar_db(conta_id: int, mes: str) -> list:
    """Consulta transações no SQLite read-only com prepared statements."""
    raise NotImplementedError("Implementar na Aula 3")


def buscar_tarifas(produto: str) -> str:
    """Busca tarifa na base de conhecimento."""
    raise NotImplementedError("Implementar na Aula 3")
