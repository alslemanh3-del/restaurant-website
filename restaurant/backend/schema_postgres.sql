-- =========================================================
-- مطعم الذوق - مخطط قاعدة البيانات (PostgreSQL - Railway)
-- =========================================================

-- التصنيفات
CREATE TABLE IF NOT EXISTS categories (
    id         SERIAL PRIMARY KEY,
    key        TEXT    NOT NULL UNIQUE,        -- appetizers, mains, grills, salads, desserts, drinks
    label      TEXT    NOT NULL,               -- الاسم العربي المعروض
    sort_order INTEGER DEFAULT 0
);

-- الأطباق
CREATE TABLE IF NOT EXISTS dishes (
    id           SERIAL PRIMARY KEY,
    name         TEXT    NOT NULL,
    category_key TEXT    NOT NULL REFERENCES categories(key),
    description  TEXT,
    price        DOUBLE PRECISION NOT NULL,
    rating       DOUBLE PRECISION DEFAULT 4.5,
    image        TEXT,                         -- مسار الصورة (مثال: img/hummus.png)
    available    INTEGER DEFAULT 1,            -- 1 = متوفر، 0 = غير متوفر
    created_at   TEXT    DEFAULT to_char(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS')
);

-- الحجوزات
CREATE TABLE IF NOT EXISTS reservations (
    id         SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    phone      TEXT NOT NULL,
    people     TEXT NOT NULL,                  -- نص (قد يكون "أكثر من 8")
    date       TEXT NOT NULL,                  -- YYYY-MM-DD
    time       TEXT NOT NULL,                  -- HH:MM
    notes      TEXT,
    status     TEXT DEFAULT 'pending',         -- pending | confirmed | cancelled
    created_at TEXT DEFAULT to_char(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS')
);

CREATE INDEX IF NOT EXISTS idx_reservations_date ON reservations(date);
CREATE INDEX IF NOT EXISTS idx_reservations_status ON reservations(status);

-- رسائل التواصل
CREATE TABLE IF NOT EXISTS messages (
    id         SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL,
    message    TEXT NOT NULL,
    created_at TEXT DEFAULT to_char(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS')
);

-- الطلبات (الأسعار والمجاميع تُحسب في السيرفر)
CREATE TABLE IF NOT EXISTS orders (
    id               SERIAL PRIMARY KEY,
    ref              TEXT,
    customer_name    TEXT NOT NULL,
    customer_phone   TEXT NOT NULL,
    customer_address TEXT NOT NULL,
    subtotal         DOUBLE PRECISION NOT NULL DEFAULT 0,
    tax              DOUBLE PRECISION NOT NULL DEFAULT 0,
    delivery         DOUBLE PRECISION NOT NULL DEFAULT 0,
    discount         DOUBLE PRECISION NOT NULL DEFAULT 0,
    total            DOUBLE PRECISION NOT NULL DEFAULT 0,
    payment_url      TEXT,
    tracking_url     TEXT,
    status           TEXT DEFAULT 'pending',   -- pending | confirmed | delivered | cancelled
    created_at       TEXT DEFAULT to_char(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS')
);

CREATE TABLE IF NOT EXISTS order_items (
    id         SERIAL PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES orders(id),
    dish_id    INTEGER,
    name       TEXT NOT NULL,
    price      DOUBLE PRECISION NOT NULL,
    qty        INTEGER NOT NULL,
    line_total DOUBLE PRECISION NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id);
