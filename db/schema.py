"""
DDL: definición de tablas e índices.

Cada sentencia CREATE TABLE es un string independiente para facilitar:
  - lectura y code review
  - migración incremental (agregar tablas sin tocar las existentes)
  - pruebas unitarias por tabla

Los comentarios en el DDL explican el PORQUÉ de cada restricción,
no el QUÉ (el nombre de la columna ya lo dice).
"""

import sqlite3

# ─────────────────────────────────────────────────────────────────────────────
# TABLAS
# ─────────────────────────────────────────────────────────────────────────────

CREATE_TABLES: list[str] = [

    # ── customers ────────────────────────────────────────────────────────────
    # Entidad raíz del dominio. Toda orden pertenece a un cliente.
    # Soft-delete: is_active + deleted_at.
    #   CHECK(is_active=1 OR deleted_at IS NOT NULL): una baja sin timestamp
    #   no puede auditarse → rechazada en inserción.
    # UNIQUE(email): identificador natural de negocio (login, notificaciones).
    """CREATE TABLE IF NOT EXISTS customers (
        customer_id  INTEGER PRIMARY KEY,
        full_name    TEXT    NOT NULL,
        email        TEXT    NOT NULL,
        phone        TEXT,
        city         TEXT,
        segment      TEXT    NOT NULL
                     CHECK(segment IN ('retail','wholesale','vip','online_only')),
        created_at   TEXT    NOT NULL,
        is_active    INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
        deleted_at   TEXT,
        UNIQUE(email),
        CHECK(is_active = 1 OR deleted_at IS NOT NULL)
    )""",

    # ── products ─────────────────────────────────────────────────────────────
    # Catálogo de productos.
    # UNIQUE(sku): identificador externo de logística/ERP.
    # CHECK(unit_price >= unit_cost): margen negativo es un error de datos,
    #   no un estado válido del negocio. Se rechaza en inserción.
    """CREATE TABLE IF NOT EXISTS products (
        product_id   INTEGER PRIMARY KEY,
        sku          TEXT    NOT NULL,
        product_name TEXT    NOT NULL,
        category     TEXT    NOT NULL,
        brand        TEXT    NOT NULL,
        unit_price   REAL    NOT NULL CHECK(unit_price > 0),
        unit_cost    REAL    NOT NULL CHECK(unit_cost > 0),
        created_at   TEXT    NOT NULL,
        is_active    INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
        deleted_at   TEXT,
        UNIQUE(sku),
        CHECK(unit_price >= unit_cost)
    )""",

    # ── orders ───────────────────────────────────────────────────────────────
    # Entidad central. Conecta clientes con ítems y pagos.
    # current_status desnormaliza el último estado del historial para
    #   lecturas rápidas; puede quedar desincronizado (detectado en V7).
    # currency: PYG (guaraní) o USD — dominio paraguayo.
    """CREATE TABLE IF NOT EXISTS orders (
        order_id       INTEGER PRIMARY KEY,
        customer_id    INTEGER NOT NULL,
        order_datetime TEXT    NOT NULL,
        channel        TEXT    NOT NULL
                       CHECK(channel IN ('web','mobile','store','phone')),
        currency       TEXT    NOT NULL CHECK(currency IN ('PYG','USD')),
        current_status TEXT    NOT NULL
                       CHECK(current_status IN (
                           'created','packed','shipped',
                           'paid','delivered','cancelled','refunded')),
        order_total    REAL    NOT NULL CHECK(order_total >= 0),
        is_active      INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
        deleted_at     TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )""",

    # ── order_items ──────────────────────────────────────────────────────────
    # Líneas de una orden. FK doble: orden + producto.
    # discount_rate: [0, 1). El dataset almacena el descuento pero
    #   line_total = quantity × unit_price (sin aplicarlo).
    #   Esa inconsistencia se detecta en la validación V6.
    """CREATE TABLE IF NOT EXISTS order_items (
        order_item_id INTEGER PRIMARY KEY,
        order_id      INTEGER NOT NULL,
        product_id    INTEGER NOT NULL,
        quantity      INTEGER NOT NULL CHECK(quantity > 0),
        unit_price    REAL    NOT NULL CHECK(unit_price > 0),
        discount_rate REAL    NOT NULL DEFAULT 0
                      CHECK(discount_rate >= 0 AND discount_rate < 1),
        line_total    REAL    NOT NULL CHECK(line_total >= 0),
        FOREIGN KEY (order_id)   REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )""",

    # ── payments ─────────────────────────────────────────────────────────────
    # Intentos de pago. Una orden puede tener N registros (reintentos,
    #   reembolsos parciales). amount > 0: importe cero no es un pago válido.
    """CREATE TABLE IF NOT EXISTS payments (
        payment_id       INTEGER PRIMARY KEY,
        order_id         INTEGER NOT NULL,
        payment_datetime TEXT    NOT NULL,
        method           TEXT    NOT NULL
                         CHECK(method IN ('card','cash','transfer','wallet')),
        payment_status   TEXT    NOT NULL
                         CHECK(payment_status IN (
                             'pending','approved','rejected','refunded')),
        amount           REAL    NOT NULL CHECK(amount > 0),
        currency         TEXT    NOT NULL CHECK(currency IN ('PYG','USD')),
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )""",

    # ── order_status_history ─────────────────────────────────────────────────
    # Fuente de verdad del ciclo de vida de la orden.
    # changed_by registra quién realizó el cambio (actor del sistema/negocio).
    # reason: justificación opcional de cambios manuales.
    """CREATE TABLE IF NOT EXISTS order_status_history (
        status_history_id INTEGER PRIMARY KEY,
        order_id          INTEGER NOT NULL,
        status            TEXT    NOT NULL
                          CHECK(status IN (
                              'created','packed','shipped','paid',
                              'delivered','cancelled','refunded')),
        changed_at        TEXT    NOT NULL,
        changed_by        TEXT    NOT NULL
                          CHECK(changed_by IN (
                              'system','user','ops',
                              'payment_gateway','warehouse')),
        reason            TEXT,
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )""",

    # ── order_audit ──────────────────────────────────────────────────────────
    # Auditoría de campo (EAV ligero): registra cambios específicos sobre
    #   órdenes con valor anterior y posterior.
    # field_name restringido al conjunto de campos auditables conocidos.
    # old_value / new_value como TEXT: modelo genérico sin tipado estricto.
    """CREATE TABLE IF NOT EXISTS order_audit (
        audit_id    INTEGER PRIMARY KEY,
        order_id    INTEGER NOT NULL,
        field_name  TEXT    NOT NULL
                    CHECK(field_name IN (
                        'current_status','customer_phone',
                        'notes','order_total','shipping_address')),
        old_value   TEXT,
        new_value   TEXT,
        changed_at  TEXT    NOT NULL,
        changed_by  TEXT    NOT NULL
                    CHECK(changed_by IN ('system','support','ops')),
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )""",
]

# ─────────────────────────────────────────────────────────────────────────────
# ÍNDICES
# ─────────────────────────────────────────────────────────────────────────────
# Criterio: índice en toda FK (sin él cada JOIN hace full-scan de la tabla
# referenciada) y en columnas usadas frecuentemente en WHERE / ORDER BY.

CREATE_INDEXES: list[str] = [
    # FK lookups
    "CREATE INDEX IF NOT EXISTS idx_orders_customer_id      ON orders(customer_id)",
    "CREATE INDEX IF NOT EXISTS idx_items_order_id          ON order_items(order_id)",
    "CREATE INDEX IF NOT EXISTS idx_items_product_id        ON order_items(product_id)",
    "CREATE INDEX IF NOT EXISTS idx_payments_order_id       ON payments(order_id)",
    "CREATE INDEX IF NOT EXISTS idx_status_history_order_id ON order_status_history(order_id)",
    "CREATE INDEX IF NOT EXISTS idx_audit_order_id          ON order_audit(order_id)",
    # Filtros frecuentes
    "CREATE INDEX IF NOT EXISTS idx_orders_current_status   ON orders(current_status)",
    "CREATE INDEX IF NOT EXISTS idx_orders_datetime         ON orders(order_datetime)",
    "CREATE INDEX IF NOT EXISTS idx_status_history_changed  ON order_status_history(changed_at)",
    "CREATE INDEX IF NOT EXISTS idx_payments_status         ON payments(payment_status)",
]


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIÓN DE CREACIÓN
# ─────────────────────────────────────────────────────────────────────────────

def create_schema(conn: sqlite3.Connection) -> list[str]:
    """
    Aplica el DDL completo en la conexión recibida.
    Retorna lista de nombres de tablas creadas (para logging).
    """
    created = []
    for ddl in CREATE_TABLES:
        conn.execute(ddl)
        # extrae el nombre: "CREATE TABLE IF NOT EXISTS <name> ..."
        name = ddl.strip().split()[5]
        created.append(name)

    for idx_sql in CREATE_INDEXES:
        conn.execute(idx_sql)

    conn.commit()
    return created
