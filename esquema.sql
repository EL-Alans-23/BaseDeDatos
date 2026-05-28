PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers(

    customer_id INTEGER PRIMARY KEY,

    full_name TEXT NOT NULL,

    email TEXT NOT NULL UNIQUE CHECK (email LIKE '%@%'),

    phone TEXT NOT NULL,

    city TEXT NOT NULL,

    segment TEXT CHECK (
        segment IN (
            'retail',
            'wholesale',
            'online_only',
            'vip'
        )
    ),

    created_at TEXT NOT NULL,

    is_active INTEGER NOT NULL
        DEFAULT 1
        CHECK (is_active IN (0,1)),

    deleted_at TEXT DEFAULT NULL
);

CREATE INDEX IF NOT EXISTS idx_customers_segment
ON customers(segment);



CREATE TABLE IF NOT EXISTS products(

    product_id INTEGER PRIMARY KEY,

    sku TEXT NOT NULL UNIQUE,

    product_name TEXT NOT NULL,

    category TEXT NOT NULL,

    brand TEXT NOT NULL,

    unit_price NUMERIC NOT NULL
        CHECK (unit_price > 0),

    unit_cost NUMERIC NOT NULL
        CHECK (unit_cost > 0),

    created_at TEXT NOT NULL,

    is_active INTEGER NOT NULL
        DEFAULT 1
        CHECK (is_active IN (0,1)),

    deleted_at TEXT DEFAULT NULL,

    CHECK (unit_price > unit_cost)
);

CREATE INDEX IF NOT EXISTS idx_products_category
ON products(category);

CREATE INDEX IF NOT EXISTS idx_products_brand
ON products(brand);



CREATE TABLE IF NOT EXISTS orders(

    order_id INTEGER PRIMARY KEY,

    customer_id INTEGER NOT NULL
        REFERENCES customers(customer_id),

    order_datetime TEXT NOT NULL,

    channel TEXT CHECK (
        channel IN (
            'web',
            'mobile',
            'phone',
            'store'
        )
    ),

    currency TEXT CHECK (
        currency IN ('PYG','USD')
    ),

    current_status TEXT CHECK (
        current_status IN (
            'created',
            'packed',
            'paid',
            'shipped',
            'delivered',
            'cancelled',
            'refunded'
        )
    ),

    order_total NUMERIC NOT NULL
        CHECK(order_total > 0),

    is_active INTEGER NOT NULL
        DEFAULT 1
        CHECK (is_active IN (0,1)),

    deleted_at TEXT DEFAULT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_customer_id
ON orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_status
ON orders(current_status);

CREATE INDEX IF NOT EXISTS idx_orders_datetime_desc
ON orders(order_datetime DESC);

CREATE INDEX IF NOT EXISTS idx_orders_status_currency
ON orders(current_status, currency);



CREATE TABLE IF NOT EXISTS order_items(

    order_item_id INTEGER PRIMARY KEY,

    order_id INTEGER NOT NULL
        REFERENCES orders(order_id),

    product_id INTEGER NOT NULL
        REFERENCES products(product_id),

    quantity INTEGER NOT NULL
        CHECK (quantity > 0),

    unit_price NUMERIC NOT NULL
        CHECK (unit_price > 0),

    discount_rate NUMERIC NOT NULL
        DEFAULT 0
        CHECK (
            discount_rate >= 0
            AND discount_rate < 1
        ),

    line_total NUMERIC NOT NULL
        CHECK (line_total > 0),

    UNIQUE(order_id, product_id)
);

CREATE INDEX IF NOT EXISTS idx_order_items_order_id
ON order_items(order_id);

CREATE INDEX IF NOT EXISTS idx_order_items_product_id
ON order_items(product_id);



CREATE TABLE IF NOT EXISTS payments(

    payment_id INTEGER PRIMARY KEY,

    order_id INTEGER NOT NULL
        REFERENCES orders(order_id),

    payment_datetime TEXT NOT NULL,

    method TEXT CHECK (
        method IN (
            'card',
            'transfer',
            'cash',
            'wallet'
        )
    ),

    payment_status TEXT CHECK (
        payment_status IN (
            'approved',
            'pending',
            'rejected',
            'refunded'
        )
    ),

    amount NUMERIC NOT NULL
        CHECK (amount > 0),

    currency TEXT CHECK (
        currency IN ('PYG','USD')
    )
);

CREATE INDEX IF NOT EXISTS idx_payments_order_id
ON payments(order_id);

CREATE INDEX IF NOT EXISTS idx_payments_status
ON payments(payment_status);



CREATE TABLE IF NOT EXISTS order_status_history(

    status_history_id INTEGER PRIMARY KEY,

    order_id INTEGER NOT NULL
        REFERENCES orders(order_id),

    status TEXT CHECK (
        status IN (
            'created',
            'packed',
            'paid',
            'shipped',
            'delivered',
            'cancelled',
            'refunded'
        )
    ),

    changed_at TEXT NOT NULL,

    changed_by TEXT CHECK (
        changed_by IN (
            'system',
            'support',
            'ops',
            'warehouse',
            'payment_gateway'
        )
    ),

    reason TEXT DEFAULT NULL
);

CREATE INDEX IF NOT EXISTS idx_status_history_order_id
ON order_status_history(order_id);



CREATE TABLE IF NOT EXISTS order_audit(

    audit_id INTEGER PRIMARY KEY,

    order_id INTEGER NOT NULL
        REFERENCES orders(order_id),

    field_name TEXT NOT NULL
        CHECK (
            field_name IN (
                'current_status',
                'shipping_address',
                'order_total',
                'notes',
                'customer_phone'
            )
        ),

    old_value TEXT NOT NULL,

    new_value TEXT NOT NULL,

    changed_at TEXT NOT NULL,

    changed_by TEXT CHECK (
        changed_by IN (
            'system',
            'support',
            'ops'
        )
    )
);

CREATE INDEX IF NOT EXISTS idx_order_audit_order_id
ON order_audit(order_id);

CREATE INDEX IF NOT EXISTS idx_order_audit_field
ON order_audit(field_name);