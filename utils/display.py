"""
Helpers de presentación en terminal.
Ninguna lógica de negocio vive aquí — solo formateo de salida.
"""

import sqlite3
import textwrap
from config import COL_MAX_WIDTH

SEP  = "─" * 78
SEP2 = "═" * 78


def print_header(title: str, level: int = 1) -> None:
    marker = SEP2 if level == 1 else SEP
    print(f"\n{marker}")
    print(f"  {title}")
    print(marker)


def print_query_block(query: dict) -> None:
    """Imprime metadatos + SQL de una consulta antes de ejecutarla."""
    print(f"\n  [{query['id']}]  {query['title']}")
    print(f"  {SEP}")
    for line in textwrap.wrap(query["why"], width=74):
        print(f"  {line}")
    print()
    for line in query["sql"].splitlines():
        print(f"    {line}")
    print()


def print_results(cursor: sqlite3.Cursor) -> None:
    """Imprime el resultado de un SELECT en tabla ASCII."""
    rows = cursor.fetchall()
    if not rows:
        print("  (sin resultados)")
        return

    cols   = [d[0] for d in cursor.description]
    widths = [
        min(COL_MAX_WIDTH,
            max(len(str(c)), max((len(str(r[i])) for r in rows), default=0)))
        for i, c in enumerate(cols)
    ]

    def cell(v, w):
        s = "NULL" if v is None else str(v)
        return s[:w].ljust(w)

    row_line    = lambda r: "  │ " + " │ ".join(cell(v, w) for v, w in zip(r, widths)) + " │"
    header_line = "  │ " + " │ ".join(c[:w].ljust(w) for c, w in zip(cols, widths)) + " │"
    divider     = "  ├─" + "─┼─".join("─" * w for w in widths) + "─┤"
    top         = "  ┌─" + "─┬─".join("─" * w for w in widths) + "─┐"
    bottom      = "  └─" + "─┴─".join("─" * w for w in widths) + "─┘"

    print(top)
    print(header_line)
    print(divider)
    for row in rows:
        print(row_line(row))
    print(bottom)
    print(f"  ({len(rows)} fila(s))")
