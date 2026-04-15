# 🚀 دليل تثبيت وتشغيل Nafsety API مع PostgreSQL

## الطريقة 1️⃣: التثبيت المحلي (بدون Docker)

### المتطلبات:
- Python 3.11+
- PostgreSQL 12+

### خطوات التثبيت:

#### 1. تثبيت PostgreSQL

**على Windows:**
```bash
# حمل من هنا: https://www.postgresql.org/download/windows/
# ثم اتبع خطوات التثبيت
```

**على Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo service postgresql start
```

**على macOS:**
```bash
brew install postgresql
brew services start postgresql
```

#### 2. إنشاء قاعدة البيانات والمستخدم

```bash
# فتح PostgreSQL
psql -U postgres

# داخل PostgreSQL CLI:
CREATE DATABASE nafsety_db;
CREATE USER postgres WITH PASSWORD 'your_password_here';
ALTER ROLE postgres SET client_encoding TO 'utf8';
ALTER ROLE postgres SET default_transaction_isolation TO 'read committed';
ALTER ROLE postgres SET default_transaction_deferrable TO on;
ALTER ROLE postgres SET default_transaction_read_only TO off;
GRANT ALL PRIVILEGES ON DATABASE nafsety_db TO postgres;
\q
```

#### 3. تثبيت مكتبات Python

```bash
# في مجلد المشروع
pip install -r requirements.txt
```

#### 4. تحديث ملف .env

```bash
# افتح .env وحدث البيانات:
DB_USER=postgres
DB_PASSWORD=your_password_here  # استخدم نفس كلمة المرور اللي حددتها
DB_HOST=localhost
DB_PORT=5432
DB_NAME=nafsety_db
GROQ_API_KEY=your_groq_key_here
```

#### 5. تشغيل الـ API

```bash
python main.py
```

✅ الـ API سيشتغل على: `http://localhost:8000`

---

## الطريقة 2️⃣: التشغيل مع Docker (الموصى به)

### المتطلبات:
- Docker
- Docker Compose

### خطوات التشغيل:

#### 1. تحديث docker-compose.yml

```bash
# غير كلمة المرور في docker-compose.yml:
POSTGRES_PASSWORD: your_secure_password_here
```

#### 2. تشغيل الخدمات

```bash
docker-compose up -d
```

✅ سيتم تشغيل:
- PostgreSQL على port 5432
- FastAPI على port 8000

#### 3. التحقق من الحالة

```bash
docker-compose ps
docker-compose logs nafsety_api
```

#### 4. إيقاف الخدمات

```bash
docker-compose down
```

---

## اختبار الـ API

### 1. التحقق من أن الـ API يعمل

```bash
curl http://localhost:8000/
```

### 2. اختبار /models

```bash
curl http://localhost:8000/models
```

### 3. اختبار التسجيل

```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "أحمد",
    "email": "ahmed@example.com",
    "password": "password123"
  }'
```

### 4. اختبار التنبؤ (Predict)

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "quiz_type": "gad7",
    "answers": [3,2,2,1,1,0,2]
  }'
```

---

## حل المشاكل الشائعة

### ❌ خطأ: "connection refused"

**السبب:** PostgreSQL لم يتم تشغيله

**الحل:**
```bash
# على Linux
sudo service postgresql start

# على macOS
brew services start postgresql

# على Windows - افتح PostgreSQL من Control Panel
```

### ❌ خطأ: "FATAL: password authentication failed"

**السبب:** كلمة المرور غير صحيحة

**الحل:** تأكد من أن كلمة المرور في .env تطابق كلمة المرور في PostgreSQL

### ❌ خطأ: "database does not exist"

**السبب:** لم تنشئ قاعدة البيانات

**الحل:**
```bash
psql -U postgres -c "CREATE DATABASE nafsety_db;"
```

### ❌ خطأ: "Docker containers not starting"

**الحل:**
```bash
docker-compose down -v  # حذف الـ volumes القديمة
docker-compose up -d --build
```

---

## متغيرات البيئة المهمة

| المتغير | الوصف | المثال |
|--------|-------|--------|
| `DB_USER` | اسم مستخدم قاعدة البيانات | postgres |
| `DB_PASSWORD` | كلمة مرور قاعدة البيانات | strong_password |
| `DB_HOST` | عنوان السيرفر | localhost أو db |
| `DB_PORT` | منفذ PostgreSQL | 5432 |
| `DB_NAME` | اسم قاعدة البيانات | nafsety_db |
| `GROQ_API_KEY` | مفتاح Groq API | gsk_... |

---

## الملفات المهمة

```
nafsety_project/
├── main.py                 # الكود الرئيسي
├── .env                    # متغيرات البيئة
├── requirements.txt        # المكتبات المطلوبة
├── docker-compose.yml      # تكوين Docker
├── Dockerfile             # صورة Docker
├── models/                # مجلد الموديلات
│   ├── GAD-7_model.pkl
│   ├── GAD-7_map.json
│   └── ...
└── README.md              # هذا الملف
```

---

## نصائح الأمان 🔒

1. **غير كلمة المرور الافتراضية** في .env قبل النشر
2. **لا تضع .env في git** - أضفه لـ .gitignore
3. **استخدم متغيرات البيئة** بدل الـ hardcoding
4. **استخدم HTTPS** في Production
5. **قيّد CORS** بدلاً من السماح للجميع

---

## الدعم والمساعدة

- 📚 API Docs: `http://localhost:8000/docs`
- 📖 Swagger UI: `http://localhost:8000/swagger`
- 🐛 لتقارير الأخطاء: تحقق من السجلات (logs)

---

**آخر تحديث:** أبريل 2026
