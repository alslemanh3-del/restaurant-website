================================================================
 مطعم الذوق — النشر على Railway مع قاعدة بيانات PostgreSQL
================================================================

المشروع يدعم الآن قاعدتَي بيانات:
  • محليًا (بدون متغيّرات بيئة): SQLite في الملف restaurant.db
  • على Railway: PostgreSQL تلقائيًا عند وجود المتغيّر DATABASE_URL

الملفات المضافة لهذا الغرض:
  requirements.txt      ← Flask + gunicorn + psycopg[binary] (في backend/)
  Procfile              ← أمر التشغيل: gunicorn app:app على المنفذ $PORT (في backend/)
  restaurant/requirements.txt ← Flask + gunicorn + psycopg[binary] (Root Directory = restaurant)
  restaurant/Procfile         ← يشغّل gunicorn من مجلد backend
  schema_postgres.sql   ← جداول PostgreSQL (تُنشأ تلقائيًا عند الإقلاع)
  config.py             ← يقرأ DATABASE_URL و PORT و DB_PATH من البيئة
  db.py                 ← طبقة اتصال موحّدة (SQLite أو PostgreSQL)
  app.py                ← ينشئ الجداول ويملأ البيانات الأولية عند الإقلاع

----------------------------------------------------------------
1) ارفع الكود إلى GitHub
----------------------------------------------------------------
تأكد أن الملفات التالية ضمن الـcommit (كانت مستثناة سابقًا في .gitignore):
  restaurant/backend/db.py
  restaurant/backend/config.py
  restaurant/backend/schema_postgres.sql
  restaurant/backend/Procfile

  git add .gitignore restaurant/backend
  git commit -m "Add PostgreSQL support and Railway config"
  git push

----------------------------------------------------------------
2) أنشئ الخدمات على Railway
----------------------------------------------------------------
1. railway.app ← New Project ← Deploy from GitHub repo ← اختر المستودع.
2. داخل المشروع: + New ← Database ← Add PostgreSQL.
   (تُنشأ خدمة باسم Postgres تلقائيًا.)
3. اختر خدمة الموقع (الويب) ← Settings ← Source:
      Root Directory = restaurant
   (مهم: لأن restaurant/requirements.txt و restaurant/Procfile يشغّلان الباك اند
    من داخل backend، وهذا يسمح للخادم بخدمة الـfrontend من restaurant/frontend.)
4. اختر خدمة الموقع ← Variables ← New Variable:
      الاسم:  DATABASE_URL
      القيمة: ${{Postgres.DATABASE_URL}}
   (اضغط على الإضافة المرجعية بدل كتابة الرابط يدويًا.)
5. اختر خدمة الموقع ← Settings ← Networking ← Generate Domain.
   Railway يمرّر PORT تلقائيًا والتطبيق يستمع عليه.

----------------------------------------------------------------
3) التحقق بعد النشر
----------------------------------------------------------------
  https://<railway-domain>/api/health   ← يجب أن يرجع status=ok و database=PostgreSQL و tables=4
                                         (إن فشل الاتصال بالقاعدة يرجع 503 مع رسالة الخطأ)
  https://<railway-domain>/api/menu     ← يرجع 15 طبقًا
  https://<railway-domain>/             ← موقع المطعم
  https://<railway-domain>/api/reservations ← الحجوزات المحفوظة في PostgreSQL

عند أول إقلاع يقوم التطبيق تلقائيًا بـ:
  • إنشاء الجداول الأربعة (categories, dishes, reservations, messages)
  • إدخال 6 تصنيفات و15 طبقًا إن كانت الجداول فارغة

----------------------------------------------------------------
4) بديل: الاستمرار بـ SQLite على Railway (بدون PostgreSQL)
----------------------------------------------------------------
إن أردت الاحتفاظ بـ SQLite:
  1. لا تضف خدمة Postgres ولا المتغيّر DATABASE_URL.
  2. أضف Volume للخدمة واربطه بالمسار:  /data
  3. أضف المتغيّر:  DB_PATH=/data/restaurant.db
ملاحظة: PostgreSQL أفضل لأن بيانات SQLite قد تُفقد إذا لم يكن الـVolume مربوطًا.

----------------------------------------------------------------
5) تشغيل محلي (كما كان)
----------------------------------------------------------------
  cd restaurant/backend
  python -m pip install -r requirements.txt
  python seed.py
  python app.py
ثم افتح http://localhost:5000

لتجربة PostgreSQL محليًا: اضبط DATABASE_URL ثم شغّل:
  python seed.py
  python app.py

================================================================
© مطعم الذوق — اللاذقية
================================================================
