"""Constrói o SQLite fintech.db a partir de seed.sql. Uso: python build_db.py"""
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "fintech.db"
SEED = HERE / "seed.sql"


def build() -> None:
    if DB.exists():
        DB.unlink()
    conn = sqlite3.connect(DB)
    conn.executescript(SEED.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()
    print(f"OK: {DB} criado.")


def example_readonly_query(account_id: int, period_prefix: str) -> list:
    """Exemplo de consulta com PREPARED STATEMENT (nunca interpolar entrada)."""
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)  # read-only
    cur = conn.cursor()
    cur.execute(
        "SELECT date, category, description, amount FROM transactions "
        "WHERE account_id = ? AND date LIKE ? ORDER BY date",
        (account_id, f"{period_prefix}%"),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    build()
    print("Abril/2026 da conta 1:", example_readonly_query(1, "2026-04"))
