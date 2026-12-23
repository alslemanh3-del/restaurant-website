مجلد الباك إند (Backend) — مطعم الذوق
=====================================

خادم Flask كامل مع قاعدة بيانات SQL خام:
  • محليًا: SQLite (ملف restaurant.db) يُنشأ تلقائيًا.
  • على Railway: PostgreSQL تلقائيًا عبر المتغيّر DATABASE_URL.

التشغيل المحلي:
    cd restaurant/backend
    python -m pip install -r requirements.txt
    python app.py
ثم افتح: http://localhost:5000

النشر على Railway:
    الكود من GitHub ← Root Directory = restaurant
    Variables: DATABASE_URL = ${{Postgres.DATABASE_URL}}
    التفاصيل الكاملة في RAILWAY.md

للتوثيق الكامل انظر:
    README.md    (شرح شامل)
    SETUP.txt    (دليل تشغيل سريع)
    API.txt      (مرجع نقاط API)
    RAILWAY.md   (دليل النشر على Railway)
