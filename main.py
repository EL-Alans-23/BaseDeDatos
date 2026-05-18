import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from config import DATA_DIR, DB_PATH

from db.connection import get_connection
from db.schema     import create_schema
from db.loader     import load_all

from queries.structural import STRUCTURAL_QUERIES
from queries.integrity  import INTEGRITY_QUERIES
from security.injection import EXPLANATION

from utils.display import (
    SEP2, print_header, print_query_block, print_results
)


# ─────────────────────────────────────────────────────────────────────────────
# SECCIÓN 5.1 — CREACIÓN DEL MODELO
# ─────────────────────────────────────────────────────────────────────────────

def section_schema(conn) -> None:
    print_header("5.1  CREACIÓN DEL MODELO Y TABLAS")
    created = create_schema(conn)
    for name in created:
        print(f"  ✓  Tabla creada: {name}")
    print(f"\n  {len(created)} tablas  |  índices aplicados  |  Foreign keys: ON")


# ─────────────────────────────────────────────────────────────────────────────
# SECCIÓN 5.2 / 5.3 — CARGA E INTEGRIDAD
# ─────────────────────────────────────────────────────────────────────────────

def section_load(conn) -> None:
    print_header("5.2  CARGA DE DATOS  /  5.3  INTEGRIDAD Y RESTRICCIONES")
    print(f"  Directorio de datos: {DATA_DIR}\n")

    results = load_all(conn, DATA_DIR)

    total_ins = total_rej = 0
    for r in results:
        if r.rejected == -1:
            print(f"  ⚠  {r.table:<25} archivo no encontrado")
            continue

        total_ins += r.inserted
        total_rej += r.rejected
        marker = "✓" if r.ok else "⚠"
        print(f"  {marker}  {r.table:<25} {r.inserted:>8,} insertadas  |  {r.rejected:>5,} rechazadas")

        for row_num, msg, data in r.violations[:3]:
            short = {k: str(v)[:40] for k, v in list(data.items())[:4]}
            print(f"     └─ fila {row_num}: {msg[:80]}")
            print(f"        datos: {short}")

    print(f"\n  {'TOTAL':>25}     {total_ins:>8,} insertadas  |  {total_rej:>5,} rechazadas")
    print(f"\n  Filas rechazadas = violaciones reales de restricciones.")
    print(f"  Si rej == 0 en todas las tablas, el diseño es demasiado laxo.")


# ─────────────────────────────────────────────────────────────────────────────
# SECCIONES 5.4 / 5.5 — CONSULTAS
# ─────────────────────────────────────────────────────────────────────────────

def section_queries(conn, queries: list[dict], title: str) -> None:
    print_header(title)
    for q in queries:
        print_query_block(q)
        try:
            cur = conn.execute(q["sql"])
            print_results(cur)
        except Exception as exc:
            print(f"  ✗  Error: {exc}")


# ─────────────────────────────────────────────────────────────────────────────
# SECCIÓN 5.6 — SQL INJECTION
# ─────────────────────────────────────────────────────────────────────────────

def section_security() -> None:
    print_header("5.6  SEGURIDAD – SQL INJECTION")
    print(EXPLANATION)


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = get_connection(DB_PATH)

    section_schema(conn)

    if DATA_DIR.exists():
        section_load(conn)
    else:
        print(f"\n  ⚠  {DATA_DIR} no encontrado — cargando sin datos.\n")

    conn.execute("PRAGMA foreign_keys = ON")

    section_queries(
        conn, STRUCTURAL_QUERIES,
        "5.4  CONSULTAS ESTRUCTURALES (SELECT / JOIN / WHERE / ORDER BY)"
    )
    section_queries(
        conn, INTEGRITY_QUERIES,
        "5.5  VALIDACIÓN DE INTEGRIDAD — LA BASE SEÑALA SUS FALLAS"
    )
    section_security()

    conn.close()
    print(f"\n{SEP2}")
    print(f"  Base guardada en: {DB_PATH}")
    print(SEP2)


if __name__ == "__main__":
    main()
