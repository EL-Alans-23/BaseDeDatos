"""
Fábrica de conexiones SQLite.
Centralizar aquí permite cambiar parámetros de conexión (WAL, FKs, cache)
en un solo lugar sin tocar el resto de la aplicación.
"""

import sqlite3
from pathlib import Path
from config import DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """
    Abre y configura una conexión SQLite.

    PRAGMAs aplicados:
      - foreign_keys = ON  → enforcement de FK en cada sesión (SQLite lo
                             resetea por conexión, no es persistente en la DB).
      - journal_mode = WAL → escrituras no bloquean lecturas concurrentes.
      - synchronous = NORMAL → balance entre seguridad y rendimiento.
    """
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous  = NORMAL")
    return conn
