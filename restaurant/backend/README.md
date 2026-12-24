# مطعم الذوق — Backend (Flask + SQLite / PostgreSQL)

خادم **Flask** بسيط بقاعدة بيانات **SQL خام** لإدارة قائمة الطعام والحجوزات ورسائل التواصل لمطعم الذوق في اللاذقية.

- **محليًا:** يستخدم SQLite (ملف `restaurant.db`) تلقائيًا.
- **على Railway:** يستخدم PostgreSQL تلقائيًا عند وجود المتغيّر `DATABASE_URL`.

> **التقنيات:** Flask 3.x + SQL خام بدون ORM (`sqlite3` محليًا، `psycopg` مع PostgreSQL).

---

## 📁 بنية المجلدات

```
restaurant/
├── Procfile             ← أمر التشغيل على Railway (Root Directory = restaurant)
├── requirements.txt     ← Flask + gunicorn + psycopg[binary] (لـRailway)
├── frontend/            ← موقع المطعم (HTML/CSS/JS + img) — يخدمه Flask
└── backend/
    ├── app.py             ← خادم Flask (نقاط API + خدمة الـFrontend)
    ├── db.py              ← طبقة اتصال موحّدة (SQLite أو PostgreSQL)
    ├── config.py          ← الإعدادات (DATABASE_URL، DB_PATH، PORT، FLASK_DEBUG)
    ├── schema.sql         ← مخطط قاعدة البيانات لـSQLite
    ├── schema_postgres.sql← مخطط قاعدة البيانات لـPostgreSQL
    ├── seed.py            ← بيانات أولية (6 تصنيفات + 15 طبقًا)
    ├── requirements.txt   ← التبعيات (Flask + gunicorn + psycopg[binary])
    ├── Procfile           ← أمر التشغيل على Railway (Root Directory = backend)
    ├── RAILWAY.md         ← دليل النشر على Railway
    ├── README.md          ← هذا الملف
    ├── SETUP.txt          ← دليل التشغيل السريع (نص عادي)
    ├── API.txt            ← مرجع نقاط API (نص عادي)
    ├── restaurant.db      ← قاعدة SQLite المحلية (تُنشأ تلقائيًا، غير مرفوعة على GitHub)
    └── flask.log          ← سجل الخادم (يُنشأ عند التشغيل، غير مرفوع)
```

---

## 🚀 التشغيل المحلي

### المتطلبات
- Python 3.10 أو أحدث.

### الخطوات

```bash
cd restaurant/backend
python -m pip install -r requirements.txt
python app.py
```

- التطبيق ينشئ الجداول ويملأ البيانات الأولية **تلقائيًا عند الإقلاع** (لا حاجة لتشغيل `seed.py`، لكن يمكن تشغيله يدويًا: `python seed.py`).
- افتح المتصفح على: **http://localhost:5000**
- الموقع (`../frontend/`) والـAPI على نفس المنفذ: `http://localhost:5000/api/...`

### متغيّرات البيئة (اختيارية محليًا)

| المتغيّر       | الافتراضي            | الوصف                                              |
|----------------|----------------------|----------------------------------------------------|
| `DATABASE_URL` | (فارغ)               | رابط PostgreSQL. إذا كان فارغًا يُستخدم SQLite.     |
| `DB_PATH`      | `backend/restaurant.db` | مسار ملف SQLite (عند عدم وجود `DATABASE_URL`).   |
| `PORT`         | `5000`               | منفذ الخادم (Railway يضبطه تلقائيًا).               |
| `FLASK_DEBUG`  | `0`                  | `1` أو `true` لتشغيل وضع التصحيح.                   |
| `STORE_WHATSAPP` | `963944221889`     | رقم واتساب المتجر للأرقام فقط مع رمز الدولة.        |
| `TAX_RATE`     | `0`                  | نسبة الضريبة (0.05 = 5%).                           |
| `DELIVERY_FEE` | `0`                  | رسوم التوصيل الثابتة.                               |
| `DISCOUNT_RATE`| `0`                  | نسبة الخصم (0.10 = 10%).                            |

---

## 🗄️ قاعدة البيانات

### الجداول (6)

| الجدول        | الوصف                                        |
|---------------|----------------------------------------------|
| `categories`  | تصنيفات قائمة الطعام (6 صفوف)                |
| `dishes`      | الأطباق (15 صفًا) — اسم، سعر، صورة، تصنيف     |
| `reservations`| الحجوزات — اسم، هاتف، عدد، تاريخ، وقت، حالة   |
| `messages`    | رسائل التواصل من الزوّار                      |
| `orders`      | الطلبات — المجاميع محسوبة في السيرفر          |
| `order_items` | عناصر كل طلب (اسم الطبق، السعر، الكمية)      |

### فحص الاتصال

```
GET /api/health
```

استجابة 200 عند النجاح:

```json
{
  "status": "ok",
  "service": "مطعم الذوق API",
  "database": "PostgreSQL",
  "connected": true,
  "tables": 6
}
```

- `database` تكون `PostgreSQL` أو `SQLite` حسب القاعدة المستخدمة.
- عند فشل الاتصال بالقاعدة يرجع **503** مع `connected: false` ورسالة `error`.

### عرض البيانات

- **SQLite محليًا:** أي أداة مثل DB Browser for SQLite، أو:

```bash
python -c "import sqlite3; c = sqlite3.connect('restaurant.db'); [print(r) for r in c.execute('SELECT * FROM reservations ORDER BY id')]"
```

- **PostgreSQL على Railway:** تبويب **Data** في خدمة Postgres على Railway، أو أمر `curl https://<domain>/api/reservations`.

---

## 🛒 الطلبات وواتساب

- `POST /api/orders` يحفظ الطلب ويحسب الأسعار والمجاميع من قاعدة البيانات (لا من المتصفح).
- واجهة الطلب في `frontend/script.js`: زر "أضف للطلب" على كل طبق ← نافذة "إتمام الطلب" ← زر "اطلب عبر واتساب" يحفظ الطلب أولًا ثم يفتح `wa.me` على رقم المتجر برسالة مرتّبة.
- الكلمات الثابتة للرسالة والواجهة في `frontend/translations.js`.

---

## 🔌 ربط الـFrontend

الـFrontend يُخدَم من نفس خادم Flask (المسار `/` و`/<filename>` من مجلد `../frontend/`). في `../frontend/script.js`:

```js
const API_ENDPOINT = "/api/reservations?XTransformPort=5000";
```

- الطلب نسبي (بدون اسم نطاق)، لذلك يعمل محليًا وعلى Railway بدون أي تعديل.
- معامل `XTransformPort` يُتجاهَل على Flask؛ وجوده لا يضر.

---

## ☁️ النشر على Railway

المشروع منشور على Railway مع PostgreSQL. الخطوات الكاملة في **RAILWAY.md**، وملخّصها:

1. ارفع الكود إلى GitHub (فرع `master`). كل `push` يعيد النشر تلقائيًا.
2. على Railway: **New Project ← Deploy from GitHub repo ← `restaurant-website`**.
3. **+ New ← Database ← PostgreSQL**.
4. في خدمة الموقع: **Settings ← Source ← Root Directory = `restaurant`**.
5. في خدمة الموقع: **Variables ← Add Reference Variable ← `DATABASE_URL`** من خدمة Postgres (تصبح `${{Postgres.DATABASE_URL}}`).
6. اضغط **Deploy**، ثم **Settings ← Networking ← Generate Domain**.

كيف يعمل البناء على Railway:

- `restaurant/requirements.txt` يثبّت Flask وgunicorn وpsycopg[binary].
- `restaurant/Procfile` يشغّل:
  `gunicorn --chdir backend app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 60`
- عند أول إقلاع ينشئ التطبيق الجداول الأربعة ويملأ 6 تصنيفات و15 طبقًا في PostgreSQL.
- **Root Directory = `restaurant`** ضروري ليصل مجلد `frontend/` إلى الخادم؛ لو كان `restaurant/backend` ترجع الصفحة الرئيسية 404.

> بديل: يمكن الاستمرار بـSQLite على Railway عبر Volume و`DB_PATH` — التفاصيل في RAILWAY.md.

---

## 📚 توثيق إضافي

- **SETUP.txt** — دليل تشغيل سريع محليًا وعلى Railway (نص عادي).
- **API.txt** — مرجع كامل لنقاط الـAPI (نص عادي).
- **RAILWAY.md** — دليل النشر على Railway خطوة بخطوة.

---

© مطعم الذوق — اللاذقية
