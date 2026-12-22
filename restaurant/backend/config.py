# =========================================================
# مطعم الذوق - إعدادات الباك إند (Flask + SQLite / PostgreSQL)
# =========================================================
import os

# المسار الأساسي لمجلد الـbackend
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# رابط قاعدة بيانات PostgreSQL — على Railway يُضبط تلقائيًا عبر DATABASE_URL
DATABASE_URL = (os.environ.get("DATABASE_URL") or "").strip()

# مسار قاعدة بيانات SQLite (يُستخدم فقط عندما لا يوجد DATABASE_URL)
DB_PATH = (os.environ.get("DB_PATH") or "").strip() or os.path.join(BASE_DIR, "restaurant.db")

# مسار مجلد الـfrontend (الذي سيخدمه Flask على نفس المنفذ)
FRONTEND_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "frontend"))

# إعدادات التشغيل — Railway يضبط PORT تلقائيًا
PORT = int(os.environ.get("PORT", "5000"))
DEBUG = os.environ.get("FLASK_DEBUG", "0").lower() in ("1", "true", "yes")
HOST = "0.0.0.0"   # 0.0.0.0 للسماح بالوصول من البوابة/الشبكة

# معلومات المطعم (مرجعية)
RESTAURANT = {
    "name": "مطعم الذوق",
    "city": "اللاذقية",
    "phone": "+963 41 552 3344",
    "email": "info@al-thawq.com",
}
