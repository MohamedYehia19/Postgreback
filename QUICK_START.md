# ⚡ خطوات البدء السريعة

## 🐳 الطريقة الأسرع: Docker (الموصى بها)

```bash
# 1. انسخ المشروع
git clone <repo-url>
cd nafsety-api

# 2. شغل الخدمات
docker-compose up -d

# 3. تحقق من أن كل شيء يعمل
curl http://localhost:8000/

# 4. شغل API Documentation
# افتح المتصفح على: http://localhost:8000/docs
```

✅ **تمام! الـ API جاهز على `http://localhost:8000`**

---

## 🛠️ الطريقة اليدوية (بدون Docker)

### Windows

```batch
# 1. تثبيت PostgreSQL من هنا:
# https://www.postgresql.org/download/windows/

# 2. فتح PowerShell
# 3. تثبيت المكتبات
pip install -r requirements.txt

# 4. إنشاء قاعدة البيانات
psql -U postgres -c "CREATE DATABASE nafsety_db;"

# 5. تحديث .env
notepad .env

# 6. تشغيل الـ API
python main.py
```

### Linux (Ubuntu/Debian)

```bash
# 1. تثبيت PostgreSQL
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# 2. تثبيت المكتبات
pip3 install -r requirements.txt

# 3. إنشاء قاعدة البيانات
sudo -u postgres psql -c "CREATE DATABASE nafsety_db;"

# 4. تحديث .env
nano .env

# 5. تشغيل الـ API
python3 main.py
```

### macOS

```bash
# 1. تثبيت PostgreSQL
brew install postgresql
brew services start postgresql

# 2. تثبيت المكتبات
pip3 install -r requirements.txt

# 3. إنشاء قاعدة البيانات
createdb nafsety_db

# 4. تحديث .env
nano .env

# 5. تشغيل الـ API
python3 main.py
```

---

## ✅ التحقق من التثبيت

### 1. اختبر الـ API

```bash
curl http://localhost:8000/
```

يجب أن ترى:
```json
{
  "message": "Nafsety API is running! 🚀",
  "version": "5.1.0",
  ...
}
```

### 2. شغل اختبار سريع

```bash
# احصل على قائمة الموديلات
curl http://localhost:8000/models
```

### 3. فتح التوثيق التفاعلي

افتح المتصفح على:
```
http://localhost:8000/docs
```

---

## 🔧 تحديث .env المهم

**لا تنسى تغيير كلمة المرور:**

```env
# من هنا
DB_PASSWORD=your_password_here

# إلى هنا (اختر كلمة قوية)
DB_PASSWORD=MyStr0ng!P@ssw0rd
```

---

## 🚀 أول استخدام

### تسجيل حساب جديد

```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "أحمد",
    "email": "ahmed@example.com",
    "password": "password123"
  }'
```

### إجراء اختبار نفسي

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "quiz_type": "gad7",
    "answers": [3,2,2,1,1,0,2]
  }'
```

### محادثة مع الذكاء الاصطناعي

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "message": "أشعر بقلق شديد"
  }'
```

---

## 🆘 إذا حدث خطأ

### خطأ: "Connection refused"

```bash
# تحقق من PostgreSQL
# على Linux:
sudo service postgresql status

# على Mac:
brew services list
```

### خطأ: "Database does not exist"

```bash
# أنشئ قاعدة البيانات:
psql -U postgres -c "CREATE DATABASE nafsety_db;"
```

### خطأ: "ModuleNotFoundError"

```bash
# أعد تثبيت المكتبات
pip install -r requirements.txt
```

---

## 📚 الملفات المهمة

| الملف | الوصف |
|------|-------|
| `main.py` | الكود الرئيسي للـ API |
| `.env` | متغيرات البيئة (لا تشاركها!) |
| `requirements.txt` | المكتبات المطلوبة |
| `docker-compose.yml` | تكوين Docker |
| `README.md` | التوثيق الكامل |
| `SETUP_GUIDE.md` | دليل التثبيت المفصل |

---

## 🎯 الخطوات التالية

1. ✅ شغل الـ API
2. ✅ سجل حساب جديد
3. ✅ جرب الاختبارات النفسية
4. ✅ تحدث مع المساعد الذكي
5. ✅ اقرأ التوثيق الكامل

---

**🎉 مبروك! الـ API جاهز للاستخدام**

هل تحتاج إلى مساعدة؟ اقرأ `SETUP_GUIDE.md`
