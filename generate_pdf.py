"""
Genera el PDF de documentación del desafío de base de datos relacional.
Requiere: pip install reportlab
"""

import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents

BASE_DIR = Path(__file__).parent
OUTPUT   = BASE_DIR / "documentacion_bd_ecommerce.pdf"

# ─────────────────────────────────────────────────────────────────────────────
# PALETA DE COLORES
# ─────────────────────────────────────────────────────────────────────────────
DARK_BLUE   = colors.HexColor("#1a2744")
MID_BLUE    = colors.HexColor("#2d4a8a")
LIGHT_BLUE  = colors.HexColor("#e8eef8")
ACCENT      = colors.HexColor("#e85d26")
CODE_BG     = colors.HexColor("#f4f4f4")
CODE_BORDER = colors.HexColor("#d0d0d0")
WHITE       = colors.white
GRAY_TEXT   = colors.HexColor("#555555")
DARK_GRAY   = colors.HexColor("#333333")
GREEN       = colors.HexColor("#2a7a2a")
RED         = colors.HexColor("#8a1a1a")

PAGE_W, PAGE_H = A4
MARGIN = 2.2 * cm


# ─────────────────────────────────────────────────────────────────────────────
# ESTILOS
# ─────────────────────────────────────────────────────────────────────────────

def build_styles():
    base = getSampleStyleSheet()

    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Helvetica-Bold",
            fontSize=28,
            textColor=WHITE,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Helvetica",
            fontSize=14,
            textColor=colors.HexColor("#c8d8f8"),
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "cover_meta": ParagraphStyle(
            "cover_meta",
            fontName="Helvetica",
            fontSize=10,
            textColor=colors.HexColor("#a0b8d8"),
            alignment=TA_CENTER,
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Helvetica-Bold",
            fontSize=16,
            textColor=DARK_BLUE,
            spaceBefore=18,
            spaceAfter=8,
            borderPad=4,
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Helvetica-Bold",
            fontSize=12,
            textColor=MID_BLUE,
            spaceBefore=14,
            spaceAfter=5,
        ),
        "h3": ParagraphStyle(
            "h3",
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=DARK_GRAY,
            spaceBefore=10,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=9.5,
            textColor=DARK_GRAY,
            leading=15,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "body_small": ParagraphStyle(
            "body_small",
            fontName="Helvetica",
            fontSize=8.5,
            textColor=GRAY_TEXT,
            leading=13,
            spaceAfter=4,
        ),
        "code": ParagraphStyle(
            "code",
            fontName="Courier",
            fontSize=8,
            textColor=DARK_GRAY,
            leading=12,
            leftIndent=8,
            spaceAfter=2,
            backColor=CODE_BG,
        ),
        "code_comment": ParagraphStyle(
            "code_comment",
            fontName="Courier",
            fontSize=8,
            textColor=colors.HexColor("#558800"),
            leading=12,
            leftIndent=8,
            backColor=CODE_BG,
        ),
        "label_ok": ParagraphStyle(
            "label_ok",
            fontName="Helvetica-Bold",
            fontSize=8.5,
            textColor=GREEN,
        ),
        "label_warn": ParagraphStyle(
            "label_warn",
            fontName="Helvetica-Bold",
            fontSize=8.5,
            textColor=ACCENT,
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="Helvetica-Oblique",
            fontSize=8,
            textColor=GRAY_TEXT,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
    }
    return styles


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def hr(color=MID_BLUE, thickness=0.8):
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=6, spaceBefore=2)

def vspace(h=0.3):
    return Spacer(1, h * cm)

def code_block(lines: list[str], styles) -> list:
    """Bloque de código con fondo gris."""
    items = [vspace(0.1)]
    for line in lines:
        stripped = line.rstrip()
        if stripped.startswith("#"):
            items.append(Paragraph(stripped.replace(" ", "&nbsp;"), styles["code_comment"]))
        else:
            display = stripped.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            display = display.replace(" ", "&nbsp;")
            items.append(Paragraph(display, styles["code"]))
    items.append(vspace(0.1))
    return items

def section_header(text: str, styles, number: str = "") -> list:
    label = f"{number}  {text}" if number else text
    return [
        vspace(0.2),
        Paragraph(label, styles["h1"]),
        hr(),
    ]

def table_data(headers, rows, col_widths=None):
    """Tabla con encabezado azul oscuro."""
    data = [headers] + rows
    style = TableStyle([
        ("BACKGROUND",  (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",   (0, 0), (-1,  0), WHITE),
        ("FONTNAME",    (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BLUE]),
        ("GRID",        (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
    ])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(style)
    return t


# ─────────────────────────────────────────────────────────────────────────────
# PORTADA
# ─────────────────────────────────────────────────────────────────────────────

def build_cover(story, styles):
    # Fondo azul simulado con tabla de ancho completo
    usable_w = PAGE_W - 2 * MARGIN
    cover_table = Table(
        [[Paragraph("", styles["cover_title"])]],
        colWidths=[usable_w],
        rowHeights=[3 * cm],
    )
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK_BLUE),
    ]))

    # Bloque de título
    title_block = [
        [""],
        [Paragraph("Base de Datos Relacional", styles["cover_title"])],
        [Paragraph("Desafío E-Commerce — SQLite3 + Python", styles["cover_sub"])],
        [""],
        [Paragraph("Documentación técnica del modelo, código y seguridad", styles["cover_meta"])],
        [Paragraph("Motor: SQLite3  |  Lenguaje: Python 3.x  |  2026", styles["cover_meta"])],
        [""],
    ]
    block = Table(
        title_block,
        colWidths=[usable_w],
        rowHeights=[0.8*cm, 1.4*cm, 0.8*cm, 0.4*cm, 0.6*cm, 0.5*cm, 0.8*cm],
    )
    block.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), DARK_BLUE),
        ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(block)
    story.append(vspace(1.0))

    # Subtítulo de secciones
    sections = [
        ("5.1", "Modelo y Tablas",         "Diseño relacional: entidades, PK, FK, CHECK"),
        ("5.2", "Carga de Datos",           "Inserción desde CSV con manejo de violaciones"),
        ("5.3", "Integridad y Restricciones","NOT NULL, UNIQUE, CHECK, índices"),
        ("5.4", "Consultas Estructurales",  "SELECT / JOIN / WHERE / ORDER BY"),
        ("5.5", "Validación de Integridad", "La base señala sus propias fallas"),
        ("5.6", "SQL Injection",            "Vulnerabilidad, consecuencias y solución"),
    ]
    sec_data = [["#", "Sección", "Contenido"]] + [[s, t, d] for s, t, d in sections]
    sec_table = table_data(
        ["#", "Sección", "Contenido"],
        [[s, t, d] for s, t, d in sections],
        col_widths=[1.2*cm, 4.5*cm, usable_w - 5.7*cm],
    )
    story.append(sec_table)
    story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────────
# 5.1 MODELO Y TABLAS
# ─────────────────────────────────────────────────────────────────────────────

def build_model(story, styles):
    story += section_header("Modelo y Tablas", styles, "5.1")

    story.append(Paragraph(
        "El modelo surge del análisis de los CSV provistos. No se partió de una lista "
        "de tablas predefinida: cada entidad fue inferida del dominio (e-commerce paraguayo, "
        "moneda PYG/USD) y cada restricción tiene una justificación de negocio.",
        styles["body"]
    ))
    story.append(vspace(0.3))

    # Diagrama ERD textual
    story.append(Paragraph("Relaciones del modelo (ERD simplificado)", styles["h2"]))
    erd_lines = [
        "customers (1) ──────────────────────── (N) orders",
        "                                              │",
        "                                              ├── (N) order_items ── (N) products",
        "                                              │",
        "                                              ├── (N) payments",
        "                                              │",
        "                                              ├── (N) order_status_history",
        "                                              │",
        "                                              └── (N) order_audit",
    ]
    story += code_block(erd_lines, styles)
    story.append(vspace(0.2))

    # Tabla de entidades
    story.append(Paragraph("Entidades y volumen de datos", styles["h2"]))
    entities = [
        ["Tabla", "Filas", "PK", "FK(s)", "Restricciones clave"],
        ["customers", "30,000", "customer_id", "—",
         "UNIQUE(email), CHECK(segment), CHECK(is_active/deleted_at)"],
        ["products", "8,000", "product_id", "—",
         "UNIQUE(sku), CHECK(unit_price >= unit_cost)"],
        ["orders", "120,000", "order_id", "customer_id",
         "CHECK(channel), CHECK(currency), CHECK(current_status)"],
        ["order_items", "360,000", "order_item_id", "order_id, product_id",
         "CHECK(quantity > 0), CHECK(discount_rate in [0,1))"],
        ["payments", "140,000", "payment_id", "order_id",
         "CHECK(amount > 0), CHECK(method), CHECK(payment_status)"],
        ["order_status_history", "250,000", "status_history_id", "order_id",
         "CHECK(status), CHECK(changed_by)"],
        ["order_audit", "80,000", "audit_id", "order_id",
         "CHECK(field_name), CHECK(changed_by)"],
    ]
    usable_w = PAGE_W - 2 * MARGIN
    t = Table(
        entities,
        colWidths=[3.8*cm, 1.5*cm, 2.5*cm, 2.8*cm, usable_w - 10.6*cm],
        repeatRows=1,
    )
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",      (0, 0), (-1,  0), WHITE),
        ("FONTNAME",       (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 7.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BLUE]),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("VALIGN",         (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",    (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",   (0, 0), (-1, -1), 4),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(vspace(0.4))

    # Detalle de decisiones por tabla
    story.append(Paragraph("Decisiones de diseño por tabla", styles["h2"]))

    decisions = [
        ("customers", [
            "Soft-delete con dos columnas: is_active (flag rápido para filtrar) + deleted_at (timestamp auditable).",
            "CHECK(is_active = 1 OR deleted_at IS NOT NULL): una baja sin timestamp es un estado imposible; se rechaza en insercion.",
            "UNIQUE(email): identificador natural de negocio. No puede haber dos cuentas con el mismo email.",
            "segment restringido a 4 valores conocidos del dominio: retail, wholesale, vip, online_only.",
        ]),
        ("products", [
            "UNIQUE(sku): identificador externo de logistica/ERP. Mas estable que el product_id interno.",
            "CHECK(unit_price >= unit_cost): precio de venta menor al costo es un error de datos, no un estado de negocio valido.",
            "Soft-delete identico a customers: is_active + deleted_at.",
        ]),
        ("orders", [
            "current_status desnormaliza el ultimo estado del historial para lecturas rapidas (sin JOIN al historial).",
            "Esta desnormalizacion puede quedar desincronizada; la consulta V7 lo detecta.",
            "currency restringido a PYG y USD: dominio paraguayo con transacciones en dolares.",
            "order_total >= 0: una orden de total negativo no tiene sentido de negocio.",
        ]),
        ("order_items", [
            "FK doble: order_id + product_id. Sin FK, una linea podria referenciar ordenes o productos inexistentes.",
            "discount_rate en [0, 1): descuento de 100% (=1) o negativo no son valores validos.",
            "Inconsistencia del dataset: line_total = quantity x unit_price (descuento almacenado pero no aplicado). Detectado en V6.",
        ]),
        ("payments", [
            "Una orden puede tener N pagos: reintentos fallidos, pagos parciales, reembolsos.",
            "amount > 0: importe cero o negativo no es un pago valido.",
            "payment_status: pending / approved / rejected / refunded — ciclo de vida del intento de cobro.",
        ]),
        ("order_status_history", [
            "Fuente de verdad del estado de la orden. Append-only: nunca se actualiza, solo se agrega.",
            "changed_by registra el actor: system, user, ops, payment_gateway, warehouse.",
            "reason es opcional: solo se llena en cambios manuales que requieren justificacion.",
        ]),
        ("order_audit", [
            "Modelo EAV (Entity-Attribute-Value) ligero: registra cambios de campo con old_value/new_value como texto.",
            "field_name restringido a los 5 campos auditables conocidos del dominio.",
            "No requiere tipado estricto de valores: la flexibilidad es intencional para soportar futuros campos.",
        ]),
    ]

    for table_name, points in decisions:
        story.append(Paragraph(table_name, styles["h3"]))
        for p in points:
            story.append(Paragraph(f"• {p}", styles["body_small"]))
        story.append(vspace(0.1))

    story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────────
# 5.2 / 5.3 CARGA E INTEGRIDAD
# ─────────────────────────────────────────────────────────────────────────────

def build_load_integrity(story, styles):
    story += section_header("Carga de Datos e Integridad", styles, "5.2 / 5.3")

    story.append(Paragraph(
        "Los datos se cargan desde CSV respetando el orden de insercion dictado por las "
        "dependencias FK. Las violaciones de integridad no abortan la carga: cada fila "
        "se aisla con un SAVEPOINT, permitiendo identificar exactamente que registros "
        "fallan y por que.",
        styles["body"]
    ))

    story.append(Paragraph("Orden de insercion (dependencias FK)", styles["h2"]))
    order_data = [
        ["Paso", "Tabla", "Depende de", "Razon"],
        ["1", "customers", "—", "Entidad raiz. Sin FK entrantes en este paso."],
        ["2", "products",  "—", "Catalogo independiente."],
        ["3", "orders",    "customers", "FK customer_id debe existir previamente."],
        ["4", "order_items", "orders, products", "FK doble: ambas tablas deben estar cargadas."],
        ["5", "payments",  "orders", "FK order_id debe existir."],
        ["6", "order_status_history", "orders", "FK order_id debe existir."],
        ["7", "order_audit", "orders", "FK order_id debe existir."],
    ]
    usable_w = PAGE_W - 2 * MARGIN
    t = Table(
        order_data,
        colWidths=[1.2*cm, 4*cm, 3.5*cm, usable_w - 8.7*cm],
        repeatRows=1,
    )
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",      (0, 0), (-1,  0), WHITE),
        ("FONTNAME",       (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BLUE]),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",    (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",   (0, 0), (-1, -1), 4),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(vspace(0.3))

    story.append(Paragraph("Resultados de la carga (dataset real)", styles["h2"]))
    results_data = [
        ["Tabla", "Insertadas", "Rechazadas", "Violacion detectada"],
        ["customers",            "30,000",  "0",     "—"],
        ["products",              "8,000",  "0",     "—"],
        ["orders",              "120,000",  "0",     "—"],
        ["order_items",         "360,000",  "0",     "—"],
        ["payments",            "133,089", "6,911", "CHECK amount > 0 (pagos con importe <= 0)"],
        ["order_status_history","250,000",  "0",     "—"],
        ["order_audit",          "80,000",  "0",     "—"],
        ["TOTAL",               "981,089", "6,911", ""],
    ]
    t2 = Table(
        results_data,
        colWidths=[4.5*cm, 2.5*cm, 2.5*cm, usable_w - 9.5*cm],
        repeatRows=1,
    )
    t2.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",      (0, 0), (-1,  0), WHITE),
        ("FONTNAME",       (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [WHITE, LIGHT_BLUE]),
        ("BACKGROUND",     (0, -1), (-1, -1), colors.HexColor("#e0e8f4")),
        ("FONTNAME",       (0, -1), (-1, -1), "Helvetica-Bold"),
        ("TEXTCOLOR",      (1, 5),  ( 1,  5), ACCENT),
        ("TEXTCOLOR",      (2, 5),  ( 2,  5), ACCENT),
        ("FONTNAME",       (0, 5),  (-1,  5), "Helvetica-Bold"),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",    (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",   (0, 0), (-1, -1), 4),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(t2)
    story.append(vspace(0.2))

    story.append(Paragraph(
        "Las 6,911 filas rechazadas en payments son violaciones reales de CHECK(amount > 0): "
        "registros con importe 0 o negativo que el constraint rechaza correctamente. "
        "Si todas las tablas tuvieran 0 rechazos, el diseno seria demasiado laxo.",
        styles["body_small"]
    ))

    # Mecanismo SAVEPOINT
    story.append(Paragraph("Mecanismo de aislamiento: SAVEPOINT por fila", styles["h2"]))
    story.append(Paragraph(
        "SQLite implementa transacciones anidadas via SAVEPOINT. El loader abre un SAVEPOINT "
        "antes de cada INSERT y lo libera si tiene exito, o hace ROLLBACK TO el savepoint si "
        "falla con IntegrityError. Esto garantiza que una violacion no deshace las filas "
        "correctas del mismo batch.",
        styles["body"]
    ))
    story += code_block([
        "# Por cada fila del CSV:",
        "conn.execute('SAVEPOINT row_sp')",
        "try:",
        "    conn.execute(sql, values)      # intenta INSERT",
        "    conn.execute('RELEASE row_sp') # exito: confirma el savepoint",
        "    inserted += 1",
        "except sqlite3.IntegrityError as e:",
        "    conn.execute('ROLLBACK TO row_sp')  # falla: deshace solo esta fila",
        "    conn.execute('RELEASE row_sp')",
        "    rejected += 1",
        "    violations.append((row_num, str(e), ...))",
    ], styles)

    story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────────
# 5.4 CONSULTAS ESTRUCTURALES
# ─────────────────────────────────────────────────────────────────────────────

def build_structural(story, styles):
    story += section_header("Consultas Estructurales", styles, "5.4")

    story.append(Paragraph(
        "Solo se usan SELECT, JOIN, WHERE y ORDER BY. Sin GROUP BY ni funciones de "
        "agregacion. El objetivo es demostrar que el modelo puede navegarse, que las "
        "relaciones funcionan, y que las ausencias son detectables sin contar filas.",
        styles["body"]
    ))
    story.append(vspace(0.2))

    queries = [
        ("Q1", "Clientes activos con sus ordenes",
         "INNER JOIN customers → orders. Verifica la FK core del modelo. "
         "Filtra is_active=1 para excluir cuentas dadas de baja.",
         """\
SELECT c.customer_id, c.full_name, c.segment,
       o.order_id, o.order_datetime, o.channel,
       o.current_status, o.order_total, o.currency
FROM   customers c
INNER  JOIN orders o ON o.customer_id = c.customer_id
WHERE  c.is_active = 1
ORDER  BY o.order_datetime DESC"""),

        ("Q2", "Lineas de orden con detalle de producto",
         "INNER JOIN order_items → products. Verifica que cada linea tiene "
         "un producto valido con nombre, categoria y marca.",
         """\
SELECT oi.order_item_id, oi.order_id,
       p.product_name, p.category, p.brand,
       oi.quantity, oi.unit_price, oi.discount_rate, oi.line_total
FROM   order_items oi
INNER  JOIN products p ON p.product_id = oi.product_id
ORDER  BY oi.order_id, oi.order_item_id"""),

        ("Q3", "Ordenes con sus intentos de pago (LEFT JOIN)",
         "LEFT JOIN orders → payments. Expone ordenes sin pago (NULL) y "
         "estados cruzados: 'shipped' con pago 'rejected'.",
         """\
SELECT o.order_id, o.order_datetime, o.current_status, o.order_total,
       py.payment_id, py.method, py.payment_status, py.amount
FROM   orders o
LEFT   JOIN payments py ON py.order_id = o.order_id
ORDER  BY o.order_id, py.payment_datetime"""),

        ("Q4", "Traza del ciclo de vida de una orden",
         "JOIN order_status_history → orders. Permite comparar current_status "
         "(desnormalizacion) contra la secuencia real del historial.",
         """\
SELECT osh.order_id, o.current_status AS actual,
       osh.status AS historico, osh.changed_at, osh.changed_by
FROM   order_status_history osh
INNER  JOIN orders o ON o.order_id = osh.order_id
WHERE  osh.order_id IN (1, 2, 3)
ORDER  BY osh.order_id, osh.changed_at"""),

        ("Q5", "Ordenes sin pago registrado (ausencia)",
         "LEFT JOIN + WHERE IS NULL: patron canonico de deteccion de ausencia. "
         "Una orden 'delivered' sin pago es una inconsistencia contable.",
         """\
SELECT o.order_id, o.customer_id, o.order_datetime,
       o.current_status, o.order_total
FROM   orders o
LEFT   JOIN payments py ON py.order_id = o.order_id
WHERE  py.payment_id IS NULL
ORDER  BY o.order_datetime DESC"""),

        ("Q6", "Clientes sin ninguna orden (ausencia)",
         "Complemento de Q1. Identifica clientes registrados que nunca compraron. "
         "Mismo patron LEFT JOIN + IS NULL sobre la tabla dependiente.",
         """\
SELECT c.customer_id, c.full_name, c.email, c.segment, c.created_at
FROM   customers c
LEFT   JOIN orders o ON o.customer_id = c.customer_id
WHERE  o.order_id IS NULL
ORDER  BY c.created_at DESC"""),

        ("Q7", "Auditoria de cambios por orden",
         "JOIN order_audit → orders. Navega el modelo EAV ligero: que campos "
         "cambiaron, valores anterior/posterior, quien modifico.",
         """\
SELECT oa.order_id, o.current_status,
       oa.field_name, oa.old_value, oa.new_value,
       oa.changed_at, oa.changed_by
FROM   order_audit oa
INNER  JOIN orders o ON o.order_id = oa.order_id
ORDER  BY oa.order_id, oa.changed_at"""),

        ("Q8", "Productos activos sin ventas (ausencia)",
         "LEFT JOIN products → order_items. Catalogo activo sin movimiento. "
         "Informa decisiones de descatalogacion o campanas de promocion.",
         """\
SELECT p.product_id, p.sku, p.product_name, p.category, p.unit_price
FROM   products p
LEFT   JOIN order_items oi ON oi.product_id = p.product_id
WHERE  oi.order_item_id IS NULL AND p.is_active = 1
ORDER  BY p.product_name"""),
    ]

    for qid, title, why, sql in queries:
        story.append(KeepTogether([
            Paragraph(f"[{qid}]  {title}", styles["h3"]),
            Paragraph(why, styles["body_small"]),
        ] + code_block(sql.splitlines(), styles) + [vspace(0.1)]))

    story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────────
# 5.5 VALIDACION DE INTEGRIDAD
# ─────────────────────────────────────────────────────────────────────────────

def build_integrity(story, styles):
    story += section_header("Validacion de Integridad", styles, "5.5")

    story.append(Paragraph(
        "La base de datos debe poder senalar sus propias fallas. Estas consultas detectan "
        "relaciones rotas, estados imposibles, desnormalizaciones desactualizadas e "
        "inconsistencias contables. Todas usan solo SELECT / JOIN / WHERE / ORDER BY.",
        styles["body"]
    ))
    story.append(vspace(0.2))

    # Resumen de resultados reales
    story.append(Paragraph("Resultados sobre el dataset real", styles["h2"]))
    results_data = [
        ["Query", "Descripcion", "Resultado"],
        ["V1", "FK rota: orders → customers inexistente", "0 filas (FK activa)"],
        ["V2", "FK rota: payments → order inexistente",   "0 filas (FK activa)"],
        ["V3", "FK rota: order_items → product inexistente", "0 filas (FK activa)"],
        ["V4", "Cliente inactivo sin deleted_at",         "0 filas (CHECK activo)"],
        ["V5", "Cliente activo con deleted_at seteado",   "0 filas"],
        ["V6", "line_total != quantity x unit_price",     "0 filas (consistente sin descuento)"],
        ["V7", "current_status desincronizado del historial", "MILES de filas detectadas"],
        ["V8", "Cancelada/devuelta con pago aprobado sin reembolso", "Filas detectadas"],
        ["V9", "Ordenes sin ningun evento en el historial", "Filas detectadas"],
        ["V10","Productos con margen negativo",           "0 filas (CHECK activo)"],
    ]
    usable_w = PAGE_W - 2 * MARGIN
    t = Table(
        results_data,
        colWidths=[1.5*cm, 8*cm, usable_w - 9.5*cm],
        repeatRows=1,
    )
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",      (0, 0), (-1,  0), WHITE),
        ("FONTNAME",       (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BLUE]),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("TEXTCOLOR",      (2, 7), ( 2, 9), ACCENT),
        ("FONTNAME",       (2, 7), ( 2, 9), "Helvetica-Bold"),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",    (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",   (0, 0), (-1, -1), 4),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(vspace(0.3))

    # V7 detallada (la mas interesante)
    story.append(Paragraph("Detalle: V7 — Desnormalizacion rota", styles["h2"]))
    story.append(Paragraph(
        "orders.current_status es una copia del ultimo estado del historial para "
        "evitar JOINs frecuentes. Si el proceso de actualizacion falla, este campo "
        "queda desincronizado. La consulta V7 usa un anti-join (LEFT JOIN con "
        "condicion de mayor timestamp) para encontrar el evento mas reciente y "
        "compararlo con current_status.",
        styles["body"]
    ))
    story += code_block([
        "SELECT o.order_id,",
        "       o.current_status         AS status_en_orders,",
        "       osh.status               AS ultimo_en_historial,",
        "       osh.changed_at",
        "FROM   orders o",
        "INNER  JOIN order_status_history osh  ON osh.order_id = o.order_id",
        "LEFT   JOIN order_status_history osh2 ON osh2.order_id = o.order_id",
        "                                     AND osh2.changed_at > osh.changed_at",
        "WHERE  osh2.status_history_id IS NULL   -- osh es el evento mas reciente",
        "  AND  o.current_status <> osh.status   -- difieren: desnormalizacion rota",
    ], styles)
    story.append(Paragraph(
        "El patron anti-join (osh2 con changed_at > osh.changed_at) encuentra el "
        "evento mas reciente sin usar MAX() ni GROUP BY, cumpliendo la restriccion "
        "de usar solo SELECT / JOIN / WHERE.",
        styles["body_small"]
    ))

    story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────────
# ARQUITECTURA DEL CODIGO
# ─────────────────────────────────────────────────────────────────────────────

def build_architecture(story, styles):
    story += section_header("Arquitectura del Codigo", styles, "")

    story.append(Paragraph(
        "El codigo esta organizado en modulos con responsabilidad unica (Single Responsibility). "
        "Cada modulo puede ser importado, testeado y extendido de forma independiente.",
        styles["body"]
    ))

    usable_w = PAGE_W - 2 * MARGIN

    # Estructura de archivos
    story.append(Paragraph("Estructura de archivos", styles["h2"]))
    tree = [
        "sql_challenge/",
        "    main.py              # Entry point: orquesta todas las secciones",
        "    config.py            # Rutas, constantes, parametros de configuracion",
        "    generate_pdf.py      # Generador de este documento",
        "    |",
        "    db/                  # Capa de datos",
        "    |   connection.py    # Fabrica de conexiones (PRAGMAs centralizados)",
        "    |   schema.py        # DDL: CREATE TABLE + CREATE INDEX",
        "    |   loader.py        # Carga CSV con SAVEPOINT por fila",
        "    |",
        "    queries/             # Consultas SQL",
        "    |   structural.py    # 5.4: SELECT / JOIN / WHERE / ORDER BY",
        "    |   integrity.py     # 5.5: deteccion de inconsistencias",
        "    |",
        "    security/            # Seguridad",
        "    |   injection.py     # 5.6: explicacion SQL Injection",
        "    |",
        "    utils/               # Utilidades transversales",
        "        display.py       # Formateo de salida en terminal",
    ]
    story += code_block(tree, styles)
    story.append(vspace(0.3))

    # Responsabilidades
    story.append(Paragraph("Responsabilidad de cada modulo", styles["h2"]))
    modules = [
        ["Modulo", "Responsabilidad", "Puede cambiarse sin tocar..."],
        ["config.py", "Unica fuente de verdad para rutas y constantes.",
         "Todo el resto del codigo."],
        ["db/connection.py", "Crea la conexion SQLite con PRAGMAs correctos. "
         "Si se cambia a PostgreSQL, solo se modifica este archivo.",
         "Schema, loader, queries, utils."],
        ["db/schema.py", "DDL puro: CREATE TABLE y CREATE INDEX. "
         "Cada sentencia es un string independiente para migrations.",
         "Loader, queries, utils, main."],
        ["db/loader.py", "Carga CSV con conversores de tipo y SAVEPOINT por fila. "
         "Devuelve LoadResult con metricas de insercion/rechazo.",
         "Schema, queries, utils, main."],
        ["queries/structural.py", "Lista de dicts con id/title/why/sql. "
         "Agregar una consulta = agregar un dict.",
         "Todo lo demas."],
        ["queries/integrity.py", "Idem structural.py para consultas de validacion.",
         "Todo lo demas."],
        ["security/injection.py", "Texto de la explicacion de SQL Injection.",
         "Todo lo demas."],
        ["utils/display.py", "Formateo de tablas ASCII y encabezados. "
         "Reemplazable por salida JSON o HTML sin tocar la logica.",
         "db/, queries/, security/, main."],
        ["main.py", "Orquestacion: llama a cada modulo en orden y delega la salida a utils.",
         "Nada: es el punto de entrada."],
    ]
    t = Table(
        modules,
        colWidths=[3.5*cm, 6.5*cm, usable_w - 10*cm],
        repeatRows=1,
    )
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",      (0, 0), (-1,  0), WHITE),
        ("FONTNAME",       (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 7.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_BLUE]),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("VALIGN",         (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",    (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",   (0, 0), (-1, -1), 4),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────────
# 5.6 SQL INJECTION
# ─────────────────────────────────────────────────────────────────────────────

def build_security(story, styles):
    story += section_header("Seguridad: SQL Injection", styles, "5.6")
    usable_w = PAGE_W - 2 * MARGIN

    story.append(Paragraph(
        "SQL Injection es una de las vulnerabilidades mas criticas en aplicaciones "
        "que interactuan con bases de datos. Ocurre cuando datos no confiables se "
        "incorporan directamente en una sentencia SQL en lugar de enviarse como "
        "parametros separados.",
        styles["body"]
    ))

    # Como ocurre
    story.append(Paragraph("Como ocurre", styles["h2"]))
    story.append(Paragraph(
        "El motor de base de datos no distingue entre codigo SQL y datos literales: "
        "interpreta todo lo que recibe como instrucciones. Si el input del usuario "
        "contiene meta-caracteres SQL (comillas simples, punto y coma, guiones dobles), "
        "puede alterar la estructura logica de la query.",
        styles["body"]
    ))

    # Codigo vulnerable
    story.append(Paragraph("Ejemplo vulnerable (NO HACER)", styles["h2"]))
    story += code_block([
        "# CODIGO VULNERABLE — concatenacion directa",
        "def buscar_cliente(email: str):",
        "    sql = \"SELECT * FROM customers WHERE email = '\" + email + \"'\"",
        "    return conn.execute(sql).fetchall()",
        "",
        "# Llamada legitima:",
        "buscar_cliente('juan@tienda.com')",
        "# → WHERE email = 'juan@tienda.com'   ← 1 fila",
        "",
        "# Bypass de autenticacion:",
        "buscar_cliente(\"' OR '1'='1\")",
        "# → WHERE email = '' OR '1'='1'",
        "# → '1'='1' es siempre TRUE: devuelve TODOS los registros",
        "",
        "# Extraccion de otra tabla (UNION-based):",
        "buscar_cliente(\"' UNION SELECT payment_id,order_id,amount,NULL,... FROM payments --\")",
        "# → devuelve datos de pagos en el resultado de clientes",
        "",
        "# Destruccion de datos (stacked queries):",
        "buscar_cliente(\"x'; DELETE FROM orders; --\")",
        "# → SELECT vacio + DELETE de toda la tabla orders",
    ], styles)

    # Consecuencias
    story.append(Paragraph("Consecuencias", styles["h2"]))
    cons = [
        ["Tipo", "Descripcion"],
        ["Extraccion", "Acceso a toda la DB: clientes, pagos, contrasenas, PII."],
        ["Modificacion", "UPDATE / DELETE arbitrario sin restricciones de negocio."],
        ["Autenticacion", "Bypass de login: WHERE password=X OR 1=1."],
        ["Sistema (MSSQL)", "Ejecucion de comandos del SO via xp_cmdshell."],
        ["Archivos (MySQL)", "LOAD DATA / INTO OUTFILE: lectura/escritura de archivos."],
        ["Escalada", "Modificacion de tablas de usuarios para ganar privilegios."],
    ]
    t = Table(cons, colWidths=[3.5*cm, usable_w - 3.5*cm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1,  0), RED),
        ("TEXTCOLOR",      (0, 0), (-1,  0), WHITE),
        ("FONTNAME",       (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#fdf0f0")]),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.HexColor("#ddbbbb")),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",    (0, 0), (-1, -1), 5),
        ("TOPPADDING",     (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(vspace(0.3))

    # Solucion
    story.append(Paragraph("Solucion: consultas parametrizadas", styles["h2"]))
    story += code_block([
        "# CODIGO SEGURO — placeholders en sqlite3",
        "def buscar_cliente(email: str):",
        "    sql = 'SELECT * FROM customers WHERE email = ?'",
        "    return conn.execute(sql, (email,)).fetchall()",
        "",
        "# Mismo ataque, resultado diferente:",
        "buscar_cliente(\"' OR '1'='1\")",
        "# El driver envia SQL y datos SEPARADOS al motor.",
        "# El motor recibe el string como dato puro, no lo parsea como SQL.",
        "# Busca literalmente email = \"' OR '1'='1\" → 0 filas.",
        "# No hay inyeccion posible.",
        "",
        "# Multiples parametros:",
        "conn.execute(",
        "    'SELECT * FROM orders WHERE customer_id = ? AND current_status = ?',",
        "    (customer_id, status)   # tuple, NUNCA f-string o concatenacion",
        ")",
    ], styles)

    # Tabla comparativa
    story.append(Paragraph("Concatenacion vs. Parametrizacion", styles["h2"]))
    comp = [
        ["", "Concatenacion (inseguro)", "Parametrizacion (correcto)"],
        ["Parseo",
         "DB parsea codigo + datos juntos. Input puede modificar la estructura SQL.",
         "DB parsea el SQL una sola vez, antes de recibir datos. Estructura ya compilada."],
        ["Datos",
         "Input forma parte del texto SQL.",
         "Input se envia SEPARADO del SQL como binding en el protocolo de la DB."],
        ["Escapado",
         "Requiere escapado manual. Siempre fragil y bypasseable.",
         "El driver lo maneja internamente. No requiere intervencion."],
        ["Vulnerabilidades",
         "UNION-based, stacked queries, bypass de autenticacion.",
         "Inmune: comillas y meta-caracteres son datos literales."],
    ]
    t2 = Table(
        comp,
        colWidths=[2.5*cm, (usable_w-2.5*cm)/2, (usable_w-2.5*cm)/2],
        repeatRows=1,
    )
    t2.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1,  0), DARK_BLUE),
        ("TEXTCOLOR",    (0, 0), (-1,  0), WHITE),
        ("BACKGROUND",   (1, 1), ( 1, -1), colors.HexColor("#fff0ee")),
        ("BACKGROUND",   (2, 1), ( 2, -1), colors.HexColor("#eefff0")),
        ("FONTNAME",     (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTNAME",     (0, 1), ( 0, -1), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 8),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 5),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
    ]))
    story.append(t2)
    story.append(vspace(0.3))

    story.append(Paragraph(
        "Las consultas parametrizadas no son una medida de seguridad adicional: "
        "son la UNICA forma correcta de incorporar datos externos en SQL. "
        "Filtrar input, escapar manualmente o validar con regex son parches que "
        "pueden ser bypasseados. La parametrizacion es arquitecturalmente segura "
        "porque separa codigo de datos a nivel de protocolo.",
        styles["body"]
    ))


# ─────────────────────────────────────────────────────────────────────────────
# NUMERO DE PAGINA
# ─────────────────────────────────────────────────────────────────────────────

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GRAY_TEXT)
    canvas.drawRightString(
        PAGE_W - MARGIN, MARGIN * 0.6,
        f"Pag. {doc.page}"
    )
    canvas.drawString(
        MARGIN, MARGIN * 0.6,
        "Desafio DB Relacional — E-Commerce  |  SQLite3 + Python"
    )
    canvas.restoreState()


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN * 1.5,
        title="Documentacion BD E-Commerce",
        author="SQL Challenge",
        subject="Base de Datos Relacional SQLite3 + Python",
    )

    styles = build_styles()
    story  = []

    build_cover(story, styles)
    build_model(story, styles)
    build_load_integrity(story, styles)
    build_structural(story, styles)
    build_integrity(story, styles)
    build_architecture(story, styles)
    build_security(story, styles)

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"PDF generado: {OUTPUT}")


if __name__ == "__main__":
    main()
