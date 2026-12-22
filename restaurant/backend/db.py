# =========================================================
# مطعم الذوق - وحدة الاتصال بقاعدة البيانات (SQL خام، بدون ORM)
# - محليًا: SQLite عبر sqlite3 من المكتبة القياسية
# - على Railway: PostgreSQL عبر DATABASE_URL باستخدام psycopg
# =========================================================
import os
import sqlite3
from config import DB_PATH, DATABASE_URL

SCHEMA_DIR = os.path.dirname(os.path.abspath(__file__))


def using_postgres():
    """هل نستخدم PostgreSQL؟ نعم إذا كان DATABASE_URL معرّفًا."""
    return bool(DATABASE_URL)


class _Row(dict):
    """صف يدعم الوصول بالاسم أو بالرقم (مثل sqlite3.Row)."""

    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]
        return super().__getitem__(key)


class _PgResult:
    """نتيجة استعلام PostgreSQL بواجهة مشابهة لمؤشّر sqlite3."""

    def __init__(self, cursor, lastrowid=None):
        self._cursor = cursor
        self.lastrowid = lastrowid

    def fetchall(self):
        return [_Row(r) for r in self._cursor.fetchall()]

    def fetchone(self):
        row = self._cursor.fetchone()
        return _Row(row) if row is not None else None

    @property
    def rowcount(self):
        return self._cursor.rowcount


class _PgConnection:
    """غلاف صغير يجعل اتصال PostgreSQL يشبه واجهة sqlite3 المستخدمة في المشروع."""

    def __init__(self, conn):
        self._conn = conn

    def execute(self, sql, params=()):
        pg_sql = sql.replace("?", "%s")
        head = sql.lstrip().upper()
        needs_id = head.startswith("INSERT") and "RETURNING" not in head
        if needs_id:
            # PostgreSQL لا يوفر lastrowid، فنطلب المعرّف الجديد صراحةً
            pg_sql = pg_sql.rstrip().rstrip(";") + " RETURNING id"
        cur = self._conn.cursor()
        cur.execute(pg_sql, params if params else None)
        lastrowid = None
        if needs_id:
            row = cur.fetchone()
            lastrowid = next(iter(row.values())) if row else None
        return _PgResult(cur, lastrowid)

    def executescript(self, sql):
        with self._conn.cursor() as cur:
            for statement in _split_statements(sql):
                cur.execute(statement)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def _split_statements(sql):
    """تقسيم ملف المخطط إلى عبارات منفصلة (psycopg ينفّذ عبارة واحدة في كل مرة)."""
    lines = [line for line in sql.splitlines() if not line.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def get_db():
    """إرجاع اتصال بقاعدة البيانات (PostgreSQL إن وُجد DATABASE_URL، وإلا SQLite)."""
    if using_postgres():
        import psycopg
        from psycopg.rows import dict_row

        # بعض المنصات تعطي postgres:// والمكتبة تتطلب postgresql://
        url = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        conn = psycopg.connect(url)
        conn.row_factory = dict_row
        return _PgConnection(conn)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row            # نتائج قابلة للوصول بالاسم
    conn.execute("PRAGMA foreign_keys = ON")  # تفعيل المفاتيح الأجنبية
    return conn


def init_db():
    """إنشاء الجداول من ملف المخطط المناسب إن لم تكن موجودة."""
    schema_file = "schema_postgres.sql" if using_postgres() else "schema.sql"
    schema_path = os.path.join(SCHEMA_DIR, schema_file)
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    conn = get_db()
    try:
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()


def query(sql, args=(), one=False):
    """تنفيذ استعلام SELECT وإرجاع النتائج."""
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        rows = cur.fetchall()
        return (dict(rows[0]) if rows else None) if one else [dict(r) for r in rows]
    finally:
        conn.close()


def execute(sql, args=(), commit=True):
    """تنفيذ استعلام INSERT/UPDATE/DELETE وإرجاع معرّف الصف الجديد."""
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        if commit:
            conn.commit()
        return cur.lastrowid
    finally:
        conn.close()
