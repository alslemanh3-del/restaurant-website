================================================================
  مطعم الذوق — موقع كامل (Frontend + Backend)
================================================================

بنية المشروع:
    restaurant/
    ├── frontend/   (index.html, style.css, script.js, standalone.html, img/)
    ├── backend/    (app.py, db.py, config.py, seed.py, schema*.sql, ...)
    ├── Procfile    (أمر التشغيل على Railway)
    └── requirements.txt (Flask + gunicorn + psycopg[binary] لـRailway)

التشغيل المحلي (SQLite):
    cd restaurant/backend
    python -m pip install -r requirements.txt
    python app.py

ثم افتح المتصفّح على:  http://localhost:5000

النشر على Railway (PostgreSQL):
    GitHub ← Railway ← Root Directory = restaurant
    DATABASE_URL = ${{Postgres.DATABASE_URL}}
    الدليل الكامل: restaurant/backend/RAILWAY.md
================================================================
