"""
5.4 Consultas estructurales.

Reglas:
  - Solo SELECT, JOIN, WHERE, ORDER BY.
  - Sin GROUP BY ni funciones de agregación.
  - Objetivo: navegar el modelo, relacionar entidades, detectar ausencias.

Cada consulta es un dict con:
  id          → identificador corto para referencia cruzada
  title       → descripción breve
  why         → justificación de diseño (qué demuestra la consulta)
  sql         → sentencia SQL lista para ejecutar
"""

STRUCTURAL_QUERIES: list[dict] = [
    {
        "id": "Q1",
        "title": "Clientes activos con sus órdenes",
        "why": (
            "Relación core del modelo: customers → orders (INNER JOIN). "
            "Verifica que la FK customer_id en orders apunta a clientes reales. "
            "Filtra is_active=1 para excluir cuentas dadas de baja."
        ),
        "sql": """\
SELECT c.customer_id, c.full_name, c.segment,
       o.order_id, o.order_datetime, o.channel,
       o.current_status, o.order_total, o.currency
FROM   customers c
INNER  JOIN orders o ON o.customer_id = c.customer_id
WHERE  c.is_active = 1
ORDER  BY o.order_datetime DESC
LIMIT  15""",
    },
    {
        "id": "Q2",
        "title": "Líneas de orden con detalle completo de producto",
        "why": (
            "Navega order_items → products. Permite verificar que unit_price "
            "en order_items concuerda con el catálogo y que cada línea tiene "
            "un producto existente con categoría y marca."
        ),
        "sql": """\
SELECT oi.order_item_id, oi.order_id,
       p.product_name, p.category, p.brand,
       oi.quantity, oi.unit_price, oi.discount_rate, oi.line_total
FROM   order_items oi
INNER  JOIN products p ON p.product_id = oi.product_id
ORDER  BY oi.order_id, oi.order_item_id
LIMIT  15""",
    },
    {
        "id": "Q3",
        "title": "Órdenes con todos sus intentos de pago (LEFT JOIN)",
        "why": (
            "Una orden puede tener 0, 1 o N pagos. LEFT JOIN expone órdenes "
            "sin pago (payment_id IS NULL). Muestra estados cruzados: "
            "'shipped' con pago 'rejected', 'created' con pago 'approved', etc."
        ),
        "sql": """\
SELECT o.order_id, o.order_datetime, o.current_status, o.order_total,
       py.payment_id, py.payment_datetime, py.method,
       py.payment_status, py.amount, py.currency
FROM   orders o
LEFT   JOIN payments py ON py.order_id = o.order_id
ORDER  BY o.order_id, py.payment_datetime
LIMIT  20""",
    },
    {
        "id": "Q4",
        "title": "Traza completa del ciclo de vida (primeras 3 órdenes)",
        "why": (
            "order_status_history es la fuente de verdad del estado de una orden. "
            "El JOIN con orders permite comparar current_status (desnormalización) "
            "contra la secuencia real. Ordena por changed_at para leer la línea "
            "de tiempo."
        ),
        "sql": """\
SELECT osh.order_id,
       o.current_status            AS estado_actual_en_orders,
       osh.status                  AS estado_historico,
       osh.changed_at, osh.changed_by, osh.reason
FROM   order_status_history osh
INNER  JOIN orders o ON o.order_id = osh.order_id
WHERE  osh.order_id IN (1, 2, 3)
ORDER  BY osh.order_id, osh.changed_at""",
    },
    {
        "id": "Q5",
        "title": "Órdenes sin ningún pago registrado (detección de ausencia)",
        "why": (
            "LEFT JOIN + WHERE IS NULL: patrón canónico de detección de ausencia. "
            "Una orden sin pago en estado 'created' es normal; en 'delivered' "
            "es un problema de conciliación."
        ),
        "sql": """\
SELECT o.order_id, o.customer_id, o.order_datetime,
       o.current_status, o.order_total, o.currency
FROM   orders o
LEFT   JOIN payments py ON py.order_id = o.order_id
WHERE  py.payment_id IS NULL
ORDER  BY o.order_datetime DESC
LIMIT  15""",
    },
    {
        "id": "Q6",
        "title": "Clientes registrados sin ninguna orden (detección de ausencia)",
        "why": (
            "Complemento de Q1. Identifica clientes que nunca compraron. "
            "Mismo patrón LEFT JOIN + IS NULL sobre la tabla dependiente."
        ),
        "sql": """\
SELECT c.customer_id, c.full_name, c.email,
       c.segment, c.created_at, c.is_active
FROM   customers c
LEFT   JOIN orders o ON o.customer_id = c.customer_id
WHERE  o.order_id IS NULL
ORDER  BY c.created_at DESC
LIMIT  15""",
    },
    {
        "id": "Q7",
        "title": "Historial de auditoría de campo por orden",
        "why": (
            "Relaciona order_audit → orders. Muestra qué campos cambiaron, "
            "valor anterior y posterior, y quién lo modificó. "
            "Navega el modelo EAV ligero de auditoría."
        ),
        "sql": """\
SELECT oa.order_id, o.current_status,
       oa.field_name, oa.old_value, oa.new_value,
       oa.changed_at, oa.changed_by
FROM   order_audit oa
INNER  JOIN orders o ON o.order_id = oa.order_id
ORDER  BY oa.order_id, oa.changed_at
LIMIT  15""",
    },
    {
        "id": "Q8",
        "title": "Productos activos que nunca aparecieron en una orden",
        "why": (
            "LEFT JOIN products → order_items con IS NULL revela catálogo "
            "activo sin movimiento. Informa decisiones de descatalogación "
            "o campañas de promoción."
        ),
        "sql": """\
SELECT p.product_id, p.sku, p.product_name,
       p.category, p.brand, p.unit_price
FROM   products p
LEFT   JOIN order_items oi ON oi.product_id = p.product_id
WHERE  oi.order_item_id IS NULL
  AND  p.is_active = 1
ORDER  BY p.product_name
LIMIT  15""",
    },
]
