"""
5.6 Seguridad: SQL Injection.

Este módulo contiene la explicación textual (para salida en terminal)
y ejemplos de código que demuestran la vulnerabilidad y su solución.
"""

EXPLANATION = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                    5.6  SEGURIDAD – SQL INJECTION                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

¿Cómo ocurre?
─────────────
SQL Injection ocurre cuando datos externos (input de usuario, parámetros HTTP,
contenido de archivos) se CONCATENAN directamente en una cadena SQL que luego
se ejecuta en la base de datos.

El motor no distingue entre código SQL y datos literales: interpreta todo como
instrucciones. Si el input contiene meta-caracteres SQL (comillas, punto y
coma, comentarios), puede alterar la estructura de la query.

¿Qué práctica lo habilita?
──────────────────────────
La concatenación de strings para construir SQL. No importa cuán complejo sea
el filtrado manual: si en algún punto hay f-string, + o format() con datos
del exterior, la vulnerabilidad existe.

  # ⚠️  CÓDIGO VULNERABLE — nunca hacer esto
  def buscar_cliente(email: str):
      sql = "SELECT * FROM customers WHERE email = '" + email + "'"
      return conn.execute(sql).fetchall()

  # Llamada legítima:
  buscar_cliente("juan@tienda.com")
  → SELECT * FROM customers WHERE email = 'juan@tienda.com'
    Resultado: 1 fila

  # Bypass de autenticación:
  buscar_cliente("' OR '1'='1")
  → SELECT * FROM customers WHERE email = '' OR '1'='1'
    '1'='1' es siempre TRUE → devuelve TODOS los registros.

  # Extracción de otra tabla (UNION-based):
  buscar_cliente("' UNION SELECT payment_id,order_id,amount,NULL,NULL,NULL,NULL,NULL,NULL FROM payments --")
  → Devuelve filas de payments en el resultado de clientes.

  # Destrucción (stacked queries — depende del driver):
  buscar_cliente("x'; DELETE FROM orders; --")
  → SELECT vacío + DELETE de toda la tabla orders.

Consecuencias
─────────────
  • Extracción masiva: clientes, pagos, contraseñas, PII.
  • Modificación arbitraria: UPDATE / DELETE sin restricciones.
  • Bypass de autenticación: WHERE password=X OR 1=1.
  • En MySQL/MSSQL con permisos: lectura/escritura de archivos del SO.
  • En SQL Server: ejecución de comandos via xp_cmdshell.
  • Escalada de privilegios si la DB tiene múltiples roles.

¿Cómo diseñar correctamente el acceso a datos?
───────────────────────────────────────────────
  Regla absoluta: NUNCA concatenar input externo en SQL.
  Siempre usar consultas parametrizadas (prepared statements / placeholders).

  # ✅  CÓDIGO SEGURO — placeholders en sqlite3
  def buscar_cliente(email: str):
      sql = "SELECT * FROM customers WHERE email = ?"
      return conn.execute(sql, (email,)).fetchall()

  # Mismo ataque, resultado diferente:
  buscar_cliente("' OR '1'='1")
  → El driver envía sql y datos SEPARADOS al motor.
    El motor los recibe como dato puro, no los parsea como SQL.
    Busca literalmente email = "' OR '1'='1" → 0 filas.
    No hay inyección posible.

  # Múltiples parámetros:
  conn.execute(
      "SELECT * FROM orders WHERE customer_id = ? AND current_status = ?",
      (customer_id, status)   # tuple, nunca f-string
  )

¿Qué cambia con consultas parametrizadas?
──────────────────────────────────────────
  ┌─────────────────────────┬───────────────────────────────────────────────┐
  │ CONCATENACIÓN (inseguro) │ PARAMETRIZACIÓN (correcto)                   │
  ├─────────────────────────┼───────────────────────────────────────────────┤
  │ Input forma parte del    │ Input se envía SEPARADO del SQL compilado.   │
  │ texto SQL antes de       │ El motor parsea el SQL una sola vez, antes   │
  │ parsearlo.               │ de recibir los datos.                        │
  │                          │                                              │
  │ La DB parsea código      │ Los datos nunca pueden modificar la          │
  │ + datos juntos.          │ estructura de la query: ya fue compilada.    │
  │                          │                                              │
  │ Requiere escapado manual │ No requiere escapado: el driver lo maneja    │
  │ → siempre frágil.        │ de forma transparente y correcta.            │
  │                          │                                              │
  │ Vulnerable a UNION,      │ Inmune: comillas, punto y coma, y cualquier  │
  │ stacked queries, bypass. │ meta-carácter son datos literales.           │
  └─────────────────────────┴───────────────────────────────────────────────┘

  Las consultas parametrizadas no son una medida de seguridad adicional:
  son la ÚNICA forma correcta de incorporar datos externos en SQL.
  Filtrar input, escapar manualmente o usar ORMs sin parámetros son parches.

  En este proyecto: conn.execute(sql, values) con tupla de valores —
  nunca conn.execute(f"... WHERE id = {user_id}").
"""
