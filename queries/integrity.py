"""
5.5 Consultas de validación de integridad.

La base de datos señala sus propias fallas.
Cada consulta detecta una categoría de inconsistencia:
  - FKs rotas (registros huérfanos)
  - Estados imposibles (contradicciones lógicas)
  - Cálculos inconsistentes (líneas con totales incorrectos)
  - Desnormalizaciones desactualizadas (current_status vs historial)
  - Inconsistencias contables (cancelado pero cobrado sin reembolso)
  - Entidades incompletas (sin historial, sin trazabilidad)
"""

INTEGRITY_QUERIES: list[dict] = [
    {
        "id": "V1",
        "title": "FK rota: órdenes con customer_id que no existe en customers",
        "why": (
            "PRAGMA foreign_keys = ON bloquea estas filas en inserción. "
            "Si la FK estaba desactivada durante una migración, pueden existir "
            "órdenes huérfanas. Esta consulta las detecta post-carga."
        ),
        "sql": """\
SELECT o.order_id, o.customer_id, o.order_datetime, o.current_status
FROM   orders o
LEFT   JOIN customers c ON c.customer_id = o.customer_id
WHERE  c.customer_id IS NULL
ORDER  BY o.order_id
LIMIT  20""",
    },
    {
        "id": "V2",
        "title": "FK rota: pagos con order_id que no existe en orders",
        "why": (
            "Un pago sin orden padre es un registro financiero huérfano: "
            "no puede conciliarse ni asociarse a un cliente."
        ),
        "sql": """\
SELECT py.payment_id, py.order_id, py.amount, py.payment_status, py.currency
FROM   payments py
LEFT   JOIN orders o ON o.order_id = py.order_id
WHERE  o.order_id IS NULL
ORDER  BY py.payment_id
LIMIT  20""",
    },
    {
        "id": "V3",
        "title": "FK rota: líneas de orden apuntando a productos inexistentes",
        "why": (
            "order_items.product_id → products. Si el producto fue eliminado "
            "físicamente (en lugar de soft-delete) la línea no puede mostrar "
            "nombre ni categoría del producto."
        ),
        "sql": """\
SELECT oi.order_item_id, oi.order_id, oi.product_id, oi.line_total
FROM   order_items oi
LEFT   JOIN products p ON p.product_id = oi.product_id
WHERE  p.product_id IS NULL
ORDER  BY oi.order_item_id
LIMIT  20""",
    },
    {
        "id": "V4",
        "title": "Estado imposible: cliente inactivo sin deleted_at",
        "why": (
            "is_active=0 implica baja. Sin deleted_at no se puede auditar "
            "cuándo ocurrió. El CHECK del schema rechaza estas filas; esta "
            "consulta las detectaría en bases sin enforcement activo."
        ),
        "sql": """\
SELECT customer_id, full_name, email, is_active, deleted_at, created_at
FROM   customers
WHERE  is_active = 0
  AND  deleted_at IS NULL
ORDER  BY customer_id
LIMIT  20""",
    },
    {
        "id": "V5",
        "title": "Contradicción: cliente activo con deleted_at seteado",
        "why": (
            "is_active=1 pero con fecha de baja: el registro es activo y "
            "eliminado al mismo tiempo. No hay CHECK que prohíba este caso "
            "(solo el opuesto); es una inconsistencia silenciosa."
        ),
        "sql": """\
SELECT customer_id, full_name, email, is_active, deleted_at
FROM   customers
WHERE  is_active = 1
  AND  deleted_at IS NOT NULL
ORDER  BY customer_id
LIMIT  20""",
    },
    {
        "id": "V6",
        "title": "line_total no coincide con quantity × unit_price",
        "why": (
            "El discount_rate está almacenado pero NO se aplica al line_total "
            "(line_total = quantity × unit_price sin descuento). Filas donde "
            "difieren tienen un valor inconsistente — error de ETL o lógica rota."
        ),
        "sql": """\
SELECT order_item_id, order_id,
       quantity, unit_price, discount_rate, line_total,
       ROUND(quantity * unit_price, 2)                       AS esperado_sin_descuento,
       ROUND(quantity * unit_price * (1 - discount_rate), 2) AS esperado_con_descuento
FROM   order_items
WHERE  ABS(line_total - ROUND(quantity * unit_price, 2)) > 0.01
ORDER  BY order_item_id
LIMIT  20""",
    },
    {
        "id": "V7",
        "title": "current_status en orders difiere del último estado en el historial",
        "why": (
            "orders.current_status desnormaliza el historial. Si no se "
            "actualizó correctamente queda desincronizado. Patrón anti-join: "
            "busca el evento más reciente (no existe osh2 posterior) y compara."
        ),
        "sql": """\
SELECT o.order_id,
       o.current_status           AS status_en_orders,
       osh.status                 AS ultimo_en_historial,
       osh.changed_at
FROM   orders o
INNER  JOIN order_status_history osh  ON osh.order_id = o.order_id
LEFT   JOIN order_status_history osh2 ON osh2.order_id = o.order_id
                                     AND osh2.changed_at > osh.changed_at
WHERE  osh2.status_history_id IS NULL
  AND  o.current_status <> osh.status
ORDER  BY o.order_id
LIMIT  20""",
    },
    {
        "id": "V8",
        "title": "Inconsistencia contable: cancelada/devuelta con pago aprobado sin reembolso",
        "why": (
            "Una orden cancelled/refunded con pago approved debería tener "
            "un pago refunded asociado. Si no existe, el dinero figura cobrado "
            "pero la orden no está activa: inconsistencia contable."
        ),
        "sql": """\
SELECT o.order_id, o.current_status, o.order_total,
       py.payment_id, py.payment_status, py.amount
FROM   orders o
INNER  JOIN payments py  ON py.order_id = o.order_id
LEFT   JOIN payments ref ON ref.order_id = o.order_id
                         AND ref.payment_status = 'refunded'
WHERE  o.current_status IN ('cancelled','refunded')
  AND  py.payment_status = 'approved'
  AND  ref.payment_id IS NULL
ORDER  BY o.order_id
LIMIT  20""",
    },
    {
        "id": "V9",
        "title": "Órdenes sin ningún evento en order_status_history",
        "why": (
            "Toda orden debería tener al menos el evento 'created'. "
            "Sin historial no puede auditarse, no tiene trazabilidad "
            "y su current_status carece de respaldo."
        ),
        "sql": """\
SELECT o.order_id, o.order_datetime, o.current_status, o.customer_id
FROM   orders o
LEFT   JOIN order_status_history osh ON osh.order_id = o.order_id
WHERE  osh.status_history_id IS NULL
ORDER  BY o.order_id
LIMIT  20""",
    },
    {
        "id": "V10",
        "title": "Productos con margen negativo (unit_cost > unit_price)",
        "why": (
            "CHECK(unit_price >= unit_cost) rechaza estas filas en inserción. "
            "Esta consulta las detectaría en bases migradas sin enforcement "
            "o si el CHECK fue removido post-carga."
        ),
        "sql": """\
SELECT product_id, sku, product_name, category,
       unit_price, unit_cost,
       ROUND(unit_price - unit_cost, 2) AS margen
FROM   products
WHERE  unit_cost > unit_price
ORDER  BY (unit_cost - unit_price) DESC
LIMIT  20""",
    },
]
