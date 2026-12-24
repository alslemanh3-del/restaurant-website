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

# إعدادات الطلبات
# رقم واتساب المتجر (أرقام فقط مع رمز الدولة) — يُستخدم في روابط wa.me
def _digits(value):
    return "".join(c for c in str(value or "") if c.isdigit())


def _float_env(name, default):
    try:
        return float(os.environ.get(name, "") or default)
    except ValueError:
        return float(default)


WHATSAPP_NUMBER = _digits(os.environ.get("STORE_WHATSAPP") or "963944221889")
TAX_RATE = _float_env("TAX_RATE", "0")            # نسبة الضريبة (0.05 = 5%)
DELIVERY_FEE = _float_env("DELIVERY_FEE", "0")    # رسوم التوصيل الثابتة
DISCOUNT_RATE = _float_env("DISCOUNT_RATE", "0")  # نسبة الخصم (0.10 = 10%)

# معلومات المطعم (مرجعية)
RESTAURANT = {
    "name": "مطعم الذوق",
    "city": "اللاذقية",
    "phone": "+963 41 552 3344",
    "email": "info@al-thawq.com",
    "whatsapp": "+" + WHATSAPP_NUMBER,
}
