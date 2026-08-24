"""
Armazena o histórico de preços coletados em um banco SQLite local.
"""

import sqlite3
from contextlib import contextmanager

import config


@contextmanager
def _conexao():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def inicializar_banco() -> None:
    with _conexao() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS precos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                origem TEXT NOT NULL,
                destino TEXT NOT NULL,
                preco REAL NOT NULL,
                moeda TEXT NOT NULL,
                companhia TEXT,
                numero_voo TEXT,
                data_ida TEXT,
                data_volta TEXT,
                coletado_em TEXT NOT NULL
            )
        """)


def salvar_voos(voos: list[dict], origem: str, destino: str, moeda: str) -> None:
    with _conexao() as conn:
        for voo in voos:
            if voo.get("preco") is None:
                continue
            conn.execute("""
                INSERT INTO precos (origem, destino, preco, moeda, companhia,
                                     numero_voo, data_ida, data_volta, coletado_em)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                origem, destino, voo["preco"], moeda, voo.get("companhia"),
                voo.get("numero_voo"), voo.get("data_ida"), voo.get("data_volta"),
                voo["coletado_em"],
            ))


def melhor_preco_historico(origem: str, destino: str) -> sqlite3.Row | None:
    with _conexao() as conn:
        cursor = conn.execute("""
            SELECT * FROM precos
            WHERE origem = ? AND destino = ?
            ORDER BY preco ASC
            LIMIT 1
        """, (origem, destino))
        return cursor.fetchone()


def ultimos_registros(origem: str, destino: str, limite: int = 10) -> list[sqlite3.Row]:
    with _conexao() as conn:
        cursor = conn.execute("""
            SELECT * FROM precos
            WHERE origem = ? AND destino = ?
            ORDER BY coletado_em DESC
            LIMIT ?
        """, (origem, destino, limite))
        return cursor.fetchall()