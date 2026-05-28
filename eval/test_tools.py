# test_tools.py
# Testes de Tools — Aula 3.
# TODO: adicionar casos que validam prepared statements e read-only.

import pytest


def test_placeholder_tool_prepared_statements():
    """Aula 3: SQL deve usar prepared statements (nunca interpolação)."""
    pass


def test_placeholder_tool_sql_injection_blocked():
    """Aula 3: DROP TABLE deve ser bloqueado por prepared statements + mode=ro."""
    pass
