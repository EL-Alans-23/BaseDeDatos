"""
Carga de datos CSV → SQLite con manejo por fila de violaciones de integridad.

Diseño:
  - SAVEPOINT por fila: aisla cada violación sin abortar la carga completa.
  - Conversores de tipo explícitos: evita que CHECK constraints fallen por
    comparar strings con literales numéricos.
  - Orden de inserción respeta dependencias FK (sin FK no hay orden importado).
  - batch_size controla la frecuencia de COMMIT para balancear memoria y
    rendimiento.
"""

import csv
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from config import BATCH_SIZE


# ─────────────────────────────────────────────────────────────────────────────
# CONVERSORES DE TIPO
# ─────────────────────────────────────────────────────────────────────────────

def _null(v: str | None) -> str | None:
    """String vacío → None (NULL en SQLite)."""
    if v is None:
        return None
    v = v.strip()
    return None if v == "" else v

def _int(v: str | None) -> int | None:
    v = _null(v)
    return int(v) if v is not None else None

def _real(v: str | None) -> float | None:
    v = _null(v)
    return float(v) if v is not None else None


# ─────────────────────────────────────────────────────────────────────────────
# COLUMNAS POR TABLA
# ─────────────────────────────────────────────────────────────────────────────
# Cada entrada: (nombre_columna_en_csv, conversor).
# El orden define el orden de las columnas en el INSERT.

ColumnDef = tuple[str, Callable]

TABLE_COLUMNS: dict[str, list[ColumnDef]] = {
    "customers": [
        ("customer_id", _int),  ("full_name",  _null), ("email",      _null),
        ("phone",       _null), ("city",       _null), ("segment",    _null),
        ("created_at",  _null), ("is_active",  _int),  ("deleted_at", _null),
    ],
    "products": [
        ("product_id",   _int),  ("sku",          _null), ("product_name", _null),
        ("category",     _null), ("brand",         _null), ("unit_price",   _real),
        ("unit_cost",    _real), ("created_at",    _null), ("is_active",    _int),
        ("deleted_at",   _null),
    ],
    "orders": [
        ("order_id",       _int),  ("customer_id",    _int),  ("order_datetime", _null),
        ("channel",        _null), ("currency",       _null), ("current_status", _null),
        ("order_total",    _real), ("is_active",      _int),  ("deleted_at",     _null),
    ],
    "order_items": [
        ("order_item_id", _int),  ("order_id",      _int),  ("product_id",    _int),
        ("quantity",      _int),  ("unit_price",    _real), ("discount_rate", _real),
        ("line_total",    _real),
    ],
    "payments": [
        ("payment_id",       _int),  ("order_id",         _int),  ("payment_datetime", _null),
        ("method",           _null), ("payment_status",   _null), ("amount",           _real),
        ("currency",         _null),
    ],
    "order_status_history": [
        ("status_history_id", _int),  ("order_id",   _int),  ("status",     _null),
        ("changed_at",        _null), ("changed_by", _null), ("reason",     _null),
    ],
    "order_audit": [
        ("audit_id",   _int),  ("order_id",  _int),  ("field_name", _null),
        ("old_value",  _null), ("new_value", _null), ("changed_at", _null),
        ("changed_by", _null),
    ],
}

# Orden de inserción: respeta dependencias FK
LOAD_ORDER: list[str] = [
    "customers", "products", "orders",
    "order_items", "payments", "order_status_history", "order_audit",
]

CSV_FILENAMES: dict[str, str] = {
    "customers":            "customers.csv",
    "products":             "products.csv",
    "orders":               "orders.csv",
    "order_items":          "order_items.csv",
    "payments":             "payments.csv",
    "order_status_history": "order_status_history.csv",
    "order_audit":          "order_audit.csv",
}


# ─────────────────────────────────────────────────────────────────────────────
# RESULTADO DE CARGA
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class LoadResult:
    table:      str
    inserted:   int = 0
    rejected:   int = 0
    violations: list[tuple] = field(default_factory=list)  # (row_num, msg, data)

    @property
    def total(self) -> int:
        return self.inserted + self.rejected

    @property
    def ok(self) -> bool:
        return self.rejected == 0


# ─────────────────────────────────────────────────────────────────────────────
# CARGA DE UNA TABLA
# ─────────────────────────────────────────────────────────────────────────────

def load_table(conn: sqlite3.Connection, table: str, csv_path: Path,
               batch_size: int = BATCH_SIZE) -> LoadResult:
    """
    Carga un CSV en la tabla dada, aislando violaciones con SAVEPOINT.

    Por cada fila:
      1. Convierte tipos (string vacío → NULL, strings numéricos → int/real).
      2. Abre SAVEPOINT row_sp.
      3. Intenta INSERT.
      4. Si falla con IntegrityError → ROLLBACK TO SAVEPOINT, registra violación.
      5. Cada `batch_size` inserciones exitosas → COMMIT + BEGIN nuevo.

    Esto garantiza que una violación no deshace las filas previas del batch.
    """
    col_defs   = TABLE_COLUMNS[table]
    cols       = [c for c, _ in col_defs]
    converters = [fn for _, fn in col_defs]
    sql        = (f"INSERT INTO {table} ({', '.join(cols)}) "
                  f"VALUES ({', '.join('?' * len(cols))})")

    result = LoadResult(table=table)

    with open(csv_path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        conn.execute("BEGIN")

        for row_num, raw in enumerate(reader, start=2):
            # Conversión de tipos
            try:
                values = tuple(fn(raw.get(col)) for col, fn in zip(cols, converters))
            except (ValueError, TypeError) as exc:
                result.rejected += 1
                if len(result.violations) < 10:
                    result.violations.append((row_num, f"Conversión: {exc}", dict(raw)))
                continue

            # Inserción con SAVEPOINT por fila
            try:
                conn.execute("SAVEPOINT row_sp")
                conn.execute(sql, values)
                conn.execute("RELEASE row_sp")
                result.inserted += 1
            except sqlite3.IntegrityError as exc:
                conn.execute("ROLLBACK TO row_sp")
                conn.execute("RELEASE row_sp")
                result.rejected += 1
                if len(result.violations) < 10:
                    result.violations.append(
                        (row_num, str(exc), dict(zip(cols, values)))
                    )

            if result.inserted % batch_size == 0:
                conn.execute("COMMIT")
                conn.execute("BEGIN")

        conn.execute("COMMIT")

    return result


# ─────────────────────────────────────────────────────────────────────────────
# CARGA DE TODAS LAS TABLAS
# ─────────────────────────────────────────────────────────────────────────────

def load_all(conn: sqlite3.Connection,
             data_dir: Path) -> list[LoadResult]:
    """
    Carga todas las tablas en el orden correcto (respeta FK).
    Retorna lista de LoadResult para reporting.
    """
    results = []
    for table in LOAD_ORDER:
        csv_path = data_dir / CSV_FILENAMES[table]
        if not csv_path.exists():
            results.append(LoadResult(table=table, rejected=-1))  # -1 = archivo no encontrado
            continue
        results.append(load_table(conn, table, csv_path))
    return results
