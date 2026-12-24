-- =========================================================
-- مطعم الذوق - قاعدة البيانات (SQLite - SQL خام)
-- =========================================================

-- التصنيفات
CREATE TABLE IF NOT EXISTS categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    key         TEXT    NOT NULL UNIQUE,        -- appetizers, mains, grills, salads, desserts, drinks
    label       TEXT    NOT NULL,               -- الاسم العربي المعروض
    sort_order INTEGER  DEFAULT 0
);

-- الأطباق
CREATE TABLE IF NOT EXISTS dishes (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    category_key TEXT    NOT NULL,
    description  TEXT,
    price        REAL    NOT NULL,
    rating       REAL    DEFAULT 4.5,
    image        TEXT,                            -- مسار الصورة (مثال: img/hummus.png)
    available    INTEGER DEFAULT 1,               -- 1 = متوفر، 0 = غير متوفر
    created_at   TEXT    DEFAULT (datetime('now')),
    FOREIGN KEY (category_key) REFERENCES categories(key)
);

-- الحجوزات
CREATE TABLE IF NOT EXISTS reservations (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    phone      TEXT    NOT NULL,
    people     TEXT    NOT NULL,                 -- نص (قد يكون "أكثر من 8")
    date       TEXT    NOT NULL,                 -- YYYY-MM-DD
    time       TEXT    NOT NULL,                 -- HH:MM
    notes      TEXT,
    status     TEXT    DEFAULT 'pending',        -- pending | confirmed | cancelled
    created_at TEXT    DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_reservations_date ON reservations(date);
CREATE INDEX IF NOT EXISTS idx_reservations_status ON reservations(status);

-- رسائل التواصل
CREATE TABLE IF NOT EXISTS messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    email      TEXT    NOT NULL,
    message    TEXT    NOT NULL,
    created_at TEXT    DEFAULT (datetime('now'))
);

-- الطلبات (الأسعار والمجاميع تُحسب في السيرفر)
CREATE TABLE IF NOT EXISTS orders (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    ref              TEXT,
    customer_name    TEXT NOT NULL,
    customer_phone   TEXT NOT NULL,
    customer_address TEXT NOT NULL,
    subtotal         REAL NOT NULL DEFAULT 0,
    tax              REAL NOT NULL DEFAULT 0,
    delivery         REAL NOT NULL DEFAULT 0,
    discount         REAL NOT NULL DEFAULT 0,
    total            REAL NOT NULL DEFAULT 0,
    payment_url      TEXT,
    tracking_url     TEXT,
    status           TEXT DEFAULT 'pending',   -- pending | confirmed | delivered | cancelled
    created_at       TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS order_items (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id   INTEGER NOT NULL,
    dish_id    INTEGER,
    name       TEXT NOT NULL,
    price      REAL NOT NULL,
    qty        INTEGER NOT NULL,
    line_total REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id);
