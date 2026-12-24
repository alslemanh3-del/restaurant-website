# =========================================================
# مطعم الذوق - خادم Flask (API + خدمة الـFrontend)
# Flask فقط + sqlite3 (SQL خام) — بدون مكتبات إضافية
# =========================================================
import os
from flask import Flask, request, jsonify, send_from_directory
from db import get_db, init_db, using_postgres
from seed import seed as run_seed
from config import FRONTEND_DIR, PORT, DEBUG, HOST, RESTAURANT, TAX_RATE, DELIVERY_FEE, DISCOUNT_RATE

# إنشاء التطبيق بدون مجلد static افتراضي (نخدم الـfrontend يدويًا)
app = Flask(__name__, static_folder=None)
app.config["JSON_AS_ASCII"] = False  # دعم العربية في استجابات JSON


# ---------------------------------------------------------
# CORS يدوي (بدون Flask-CORS — التزامًا بطلب "Flask فقط")
# ---------------------------------------------------------
@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


# =========================================================
# نقاط الـAPI
# =========================================================

@app.route("/api/health")
def health():
    """فحص صحة الخادم وقاعدة البيانات (نوعها وعدد جداولها)."""
    db_type = "PostgreSQL" if using_postgres() else "SQLite"
    try:
        db = get_db()
        try:
            if using_postgres():
                cur = db.execute(
                    "SELECT COUNT(*) FROM information_schema.tables "
                    "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
                )
            else:
                cur = db.execute(
                    "SELECT COUNT(*) FROM sqlite_master "
                    "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
                )
            tables = cur.fetchone()[0]
        finally:
            db.close()
    except Exception as exc:
        return jsonify({
            "status": "error",
            "service": RESTAURANT["name"] + " API",
            "database": db_type,
            "connected": False,
            "error": str(exc),
        }), 503

    return jsonify({
        "status": "ok",
        "service": RESTAURANT["name"] + " API",
        "database": db_type,
        "connected": True,
        "tables": tables,
    })


@app.route("/api/info")
def info():
    """معلومات المطعم."""
    return jsonify(RESTAURANT)


# ----- التصنيفات -----
@app.route("/api/categories")
def get_categories():
    db = get_db()
    rows = db.execute(
        "SELECT key, label FROM categories ORDER BY sort_order"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


# ----- قائمة الطعام -----
@app.route("/api/menu")
def get_menu():
    category = request.args.get("category", "all")
    db = get_db()
    if category and category != "all":
        rows = db.execute(
            "SELECT id, name, category_key, description, price, rating, image "
            "FROM dishes WHERE available = 1 AND category_key = ? ORDER BY id",
            (category,),
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT id, name, category_key, description, price, rating, image "
            "FROM dishes WHERE available = 1 ORDER BY id"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


# ----- الحجوزات -----
@app.route("/api/reservations", methods=["GET", "POST", "OPTIONS"])
def reservations():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})

    if request.method == "GET":
        db = get_db()
        rows = db.execute(
            "SELECT * FROM reservations ORDER BY created_at DESC"
        ).fetchall()
        return jsonify([dict(r) for r in rows])

    # POST: إنشاء حجز جديد
    data = request.get_json(silent=True) or {}
    errors = validate_reservation(data)
    if errors:
        return jsonify({"ok": False, "errors": errors}), 400

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO reservations (name, phone, people, date, time, notes, status) "
            "VALUES (?, ?, ?, ?, ?, ?, 'pending')",
            (
                data["name"].strip(),
                data["phone"].strip(),
                str(data["people"]),
                data["date"],
                data["time"],
                (data.get("notes") or "").strip(),
            ),
        )
        db.commit()
        rid = cur.lastrowid
        ref = "R-" + str(rid).zfill(6)
        return jsonify({"ok": True, "ref": ref, "id": rid}), 201
    finally:
        db.close()


@app.route("/api/reservations/<int:rid>", methods=["GET"])
def get_reservation(rid):
    db = get_db()
    row = db.execute(
        "SELECT * FROM reservations WHERE id = ?", (rid,)
    ).fetchone()
    db.close()
    if not row:
        return jsonify({"ok": False, "error": "الحجز غير موجود"}), 404
    return jsonify(dict(row))


@app.route("/api/reservations/<int:rid>/status", methods=["POST", "OPTIONS"])
def update_status(rid):
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").strip()
    if new_status not in ("pending", "confirmed", "cancelled"):
        return jsonify({"ok": False, "error": "حالة غير صالحة"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "UPDATE reservations SET status = ? WHERE id = ?",
            (new_status, rid),
        )
        db.commit()
        if cur.rowcount == 0:
            return jsonify({"ok": False, "error": "الحجز غير موجود"}), 404
        return jsonify({"ok": True, "id": rid, "status": new_status})
    finally:
        db.close()


# ----- التواصل -----
@app.route("/api/contact", methods=["POST", "OPTIONS"])
def contact():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()

    errors = {}
    if len(name) < 2:
        errors["name"] = "الاسم مطلوب"
    if not message:
        errors["message"] = "الرسالة مطلوبة"
    if errors:
        return jsonify({"ok": False, "errors": errors}), 400

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
            (name, email, message),
        )
        db.commit()
        return jsonify({"ok": True, "id": cur.lastrowid}), 201
    finally:
        db.close()


# =========================================================
# الطلبات
# ---------------------------------------------------------
def _order_with_items(db, oid):
    """إرجاع طلب كامل مع عناصره (الشكل الذي يستهلكه الـFrontend)."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", (oid,)).fetchone()
    if not row:
        return None
    order = dict(row)
    items = db.execute(
        "SELECT dish_id, name, price, qty, line_total FROM order_items "
        "WHERE order_id = ? ORDER BY id",
        (oid,),
    ).fetchall()
    order["items"] = [dict(i) for i in items]
    return order


@app.route("/api/orders", methods=["GET", "POST", "OPTIONS"])
def orders():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})

    if request.method == "GET":
        db = get_db()
        rows = db.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
        db.close()
        return jsonify([dict(r) for r in rows])

    # POST: إنشاء طلب جديد — الأسعار والمجاميع تُحسب هنا فقط (من جدول dishes)
    data = request.get_json(silent=True) or {}
    customer = data.get("customer") or {}
    items = data.get("items")
    errors = {}

    name = str(customer.get("name") or "").strip()
    phone = str(customer.get("phone") or "").strip()
    address = str(customer.get("address") or "").strip()
    if len(name) < 2:
        errors["name"] = "الاسم مطلوب (حرفان على الأقل)"
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) < 8 or len(digits) > 13:
        errors["phone"] = "رقم هاتف غير صحيح (8-13 رقمًا)"
    if len(address) < 5:
        errors["address"] = "العنوان مطلوب"

    # تجميع الكميات حسب معرّف الطبق
    wanted = {}
    if not isinstance(items, list) or not items:
        errors["items"] = "الطلب فارغ"
    else:
        for it in items:
            try:
                did = int(it.get("id"))
                qty = int(it.get("qty"))
            except (TypeError, ValueError, AttributeError):
                errors["items"] = "عنصر غير صالح في الطلب"
                break
            if did <= 0 or qty < 1 or qty > 99:
                errors["items"] = "الكمية يجب أن تكون بين 1 و 99"
                break
            wanted[did] = wanted.get(did, 0) + qty

    if errors:
        return jsonify({"ok": False, "errors": errors}), 400

    db = get_db()
    try:
        # جلب الأسعار من قاعدة البيانات
        lines = []
        for did, qty in wanted.items():
            dish = db.execute(
                "SELECT id, name, price FROM dishes WHERE id = ? AND available = 1",
                (did,),
            ).fetchone()
            if not dish:
                return jsonify({
                    "ok": False,
                    "error": "أحد الأطباق غير متوفر",
                    "errors": {"items": "أحد الأطباق غير متوفر"},
                    "dish_id": did,
                }), 400
            price = round(float(dish["price"]), 2)
            lines.append({
                "dish_id": dish["id"],
                "name": dish["name"],
                "price": price,
                "qty": qty,
                "line_total": round(price * qty, 2),
            })

        subtotal = round(sum(l["line_total"] for l in lines), 2)
        tax = round(subtotal * TAX_RATE, 2)
        delivery = round(DELIVERY_FEE, 2)
        discount = round(subtotal * DISCOUNT_RATE, 2)
        total = round(subtotal + tax + delivery - discount, 2)

        cur = db.execute(
            "INSERT INTO orders (customer_name, customer_phone, customer_address, "
            "subtotal, tax, delivery, discount, total, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')",
            (name, phone, address, subtotal, tax, delivery, discount, total),
        )
        oid = cur.lastrowid
        ref = "O-" + str(oid).zfill(6)
        db.execute("UPDATE orders SET ref = ? WHERE id = ?", (ref, oid))
        for l in lines:
            db.execute(
                "INSERT INTO order_items (order_id, dish_id, name, price, qty, line_total) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (oid, l["dish_id"], l["name"], l["price"], l["qty"], l["line_total"]),
            )
        db.commit()
        order = _order_with_items(db, oid)
        return jsonify({"ok": True, "order": order}), 201
    finally:
        db.close()


@app.route("/api/orders/<int:oid>", methods=["GET"])
def get_order(oid):
    db = get_db()
    try:
        order = _order_with_items(db, oid)
    finally:
        db.close()
    if not order:
        return jsonify({"ok": False, "error": "الطلب غير موجود"}), 404
    return jsonify(order)


# دوال مساعدة
# =========================================================
def validate_reservation(d):
    """التحقق من بيانات الحجز — إرجاع dict بالأخطاء (فارغ = صحيح)."""
    errors = {}
    name = (d.get("name") or "").strip()
    phone = (d.get("phone") or "").strip()
    people = d.get("people")
    date = d.get("date")
    time = d.get("time")

    if len(name) < 2:
        errors["name"] = "الاسم مطلوب (حرفان على الأقل)"
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) < 8 or len(digits) > 13:
        errors["phone"] = "رقم هاتف غير صحيح (8-13 رقمًا)"
    if not people:
        errors["people"] = "عدد الأشخاص مطلوب"
    if not date:
        errors["date"] = "التاريخ مطلوب"
    if not time:
        errors["time"] = "الوقت مطلوب"
    return errors


# =========================================================
# خدمة الـFrontend (ملفات ثابتة + index.html)
# =========================================================
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    # لا تخدم مسارات /api عبر هذا المُلتقط
    if filename.startswith("api/"):
        return jsonify({"ok": False, "error": "المسار غير موجود"}), 404
    return send_from_directory(FRONTEND_DIR, filename)


# =========================================================
# تهيئة قاعدة البيانات + البيانات الأولية
# تُنفَّذ عند الاستيراد أيضًا، لأن Railway يشغّل التطبيق عبر gunicorn
# =========================================================
run_seed()  # ينشئ الجداول إن لم تكن موجودة، ويملأ البيانات إن كانت فارغة


# =========================================================
# نقطة الإقلاع
# =========================================================
if __name__ == "__main__":
    print(f"🍽️  خادم مطعم الذوق يعمل على http://localhost:{PORT}")
    print(f"   • الـAPI:       http://localhost:{PORT}/api/health")
    print(f"   • الموقع:      http://localhost:{PORT}/")
    app.run(host=HOST, port=PORT, debug=DEBUG, use_reloader=False)
