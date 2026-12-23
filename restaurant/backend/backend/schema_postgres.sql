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
