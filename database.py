"""Camada de acesso ao banco de dados SQLite."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "financas.db"

TIPOS_VALIDOS = ("receita", "despesa")


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar():
    with conectar() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS transacoes (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT    NOT NULL,
                valor     REAL    NOT NULL CHECK (valor > 0),
                tipo      TEXT    NOT NULL CHECK (tipo IN ('receita', 'despesa')),
                categoria TEXT    NOT NULL,
                data      TEXT    NOT NULL  -- formato AAAA-MM-DD
            )
            """
        )


def listar(mes=None):
    """Lista transações; `mes` opcional no formato AAAA-MM."""
    sql = "SELECT * FROM transacoes"
    params = []
    if mes:
        sql += " WHERE substr(data, 1, 7) = ?"
        params.append(mes)
    sql += " ORDER BY data DESC, id DESC"
    with conectar() as conn:
        return [dict(r) for r in conn.execute(sql, params)]


def adicionar(descricao, valor, tipo, categoria, data):
    with conectar() as conn:
        cur = conn.execute(
            "INSERT INTO transacoes (descricao, valor, tipo, categoria, data) "
            "VALUES (?, ?, ?, ?, ?)",
            (descricao, valor, tipo, categoria, data),
        )
        return cur.lastrowid


def remover(transacao_id):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM transacoes WHERE id = ?", (transacao_id,))
        return cur.rowcount > 0


def resumo(mes=None):
    """Totais de receitas, despesas, saldo e despesas por categoria."""
    transacoes = listar(mes)
    receitas = sum(t["valor"] for t in transacoes if t["tipo"] == "receita")
    despesas = sum(t["valor"] for t in transacoes if t["tipo"] == "despesa")

    por_categoria = {}
    for t in transacoes:
        if t["tipo"] == "despesa":
            por_categoria[t["categoria"]] = por_categoria.get(t["categoria"], 0) + t["valor"]

    return {
        "receitas": round(receitas, 2),
        "despesas": round(despesas, 2),
        "saldo": round(receitas - despesas, 2),
        "despesas_por_categoria": dict(
            sorted(por_categoria.items(), key=lambda kv: kv[1], reverse=True)
        ),
    }
