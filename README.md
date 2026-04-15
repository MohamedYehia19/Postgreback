# 🧠 Nafsety API - منصة الصحة النفسية

API متقدمة لتقييم الصحة النفسية باستخدام اختبارات نفسية معتمدة مع ذكاء اصطناعي.

## ✨ المميزات الرئيسية

- 🔐 **نظام المصادقة الآمن** - تسجيل وتسجيل دخول آمن
- 🧩 **نماذج التقييم النفسية**:
  - GAD-7: اختبار القلق
  - PHQ-9: اختبار الاكتئاب
  - PSS-10: اختبار الإجهاد
  - Y-BOCS: اختبار الوسواس القهري
  - MDQ: اختبار الاضطراب الثنائي

- 🤖 **مساعد ذكي** باستخدام Groq LLM
- 📊 **تتبع المزاج** يومياً
- 🏆 **نظام النقاط** والمكافآت
- ⚙️ **إعدادات مخصصة** - التنبيهات واللغة والمظهر
- 📈 **سجل النتائج** وتتبع التقدم
- 🗄️ **قاعدة بيانات PostgreSQL** للموثوقية

## 🛠️ المتطلبات التقنية

```
Python 3.11+
PostgreSQL 12+
FastAPI
SQLAlchemy
```

## 📦 التثبيت السريع

### مع Docker (الموصى به):

```bash
# 1. نسخ الملفات
git clone <repo-url>
cd nafsety-api

# 2. تحديث .env بكلمة المرور
nano docker-compose.yml

# 3. تشغيل الخدمات
docker-compose up -d
```

✅ الـ API متاح على: `http://localhost:8000`

### بدون Docker:

```bash
# 1. تثبيت المكتبات
pip install -r requirements.txt

# 2. إنشاء قاعدة البيانات
createdb nafsety_db

# 3. تحديث .env
cp .env.example .env
nano .env

# 4. تشغيل الـ API
python main.py
```

## 🚀 الاستخدام السريع

### 1. تسجيل مستخدم جديد

```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "أحمد محمد",
    "email": "ahmed@example.com",
    "password": "secure_password"
  }'
```

**الاستجابة:**
```json
{
  "user_id": 1,
  "full_name": "أحمد محمد",
  "email": "ahmed@example.com",
  "status": "success"
}
```

### 2. تسجيل الدخول

```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "ahmed@example.com",
    "password": "secure_password"
  }'
```

### 3. إجراء اختبار نفسي (GAD-7)

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "quiz_type": "gad7",
    "answers": [3, 2, 2, 1, 1, 0, 2]
  }'
```

**الاستجابة:**
```json
{
  "diagnosis": 7,
  "diagnosis_text": "القلق البسيط",
  "score": 11,
  "points": 60
}
```

### 4. الحصول على لوحة التحكم

```bash
curl -X GET http://localhost:8000/dashboard/1
```

### 5. محادثة مع المساعد الذكي

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "message": "أشعر بقلق كبير في العمل"
  }'
```

## 📚 قائمة الـ Endpoints

### المصادقة
| Method | Endpoint | الوصف |
|--------|----------|-------|
| POST | `/register` | تسجيل مستخدم جديد |
| POST | `/login` | تسجيل الدخول |
| POST | `/logout/{user_id}` | تسجيل الخروج |

### البروفايل
| Method | Endpoint | الوصف |
|--------|----------|-------|
| GET | `/profile/{user_id}` | الحصول على البيانات الشخصية |
| PUT | `/profile/update/{user_id}` | تحديث البيانات الشخصية |
| POST | `/change_password` | تغيير كلمة المرور |

### التقييم النفسي
| Method | Endpoint | الوصف |
|--------|----------|-------|
| POST | `/predict` | إجراء اختبار نفسي |
| GET | `/history/{user_id}` | الحصول على سجل النتائج |

### المزاج والمتابعة
| Method | Endpoint | الوصف |
|--------|----------|-------|
| POST | `/add_mood` | تسجيل المزاج اليومي |
| GET | `/dashboard/{user_id}` | لوحة التحكم الشاملة |

### الذكاء الاصطناعي
| Method | Endpoint | الوصف |
|--------|----------|-------|
| POST | `/chat` | محادثة مع المساعد الذكي |

### الإعدادات والإشعارات
| Method | Endpoint | الوصف |
|--------|----------|-------|
| GET | `/settings/{user_id}` | الحصول على الإعدادات |
| PUT | `/settings/update` | تحديث الإعدادات |
| GET | `/notifications/{user_id}` | الإشعارات |

### معلومات
| Method | Endpoint | الوصف |
|--------|----------|-------|
| GET | `/models` | قائمة الموديلات المتاحة |
| GET | `/` | معلومات الـ API |

## 🔍 صيغ أسماء الموديلات المقبولة

جميع هذه الصيغ تعمل بنفس الطريقة:

```
GAD-7:   "gad7" أو "GAD7" أو "gad-7" أو "GAD-7"
PHQ-9:   "phq9" أو "PHQ9" أو "phq-9" أو "PHQ-9"
PSS-10:  "pss10" أو "PSS10" أو "pss-10" أو "PSS-10"
Y-BOCS:  "ybocs" أو "YBOCS" أو "y-bocs" أو "Y-BOCS"
MDQ:     "mdq" أو "MDQ"
```

## 🗄️ هيكل قاعدة البيانات

```
users
├── id (Primary Key)
├── name
├── email (Unique)
├── password (hashed)
├── points
├── phone
└── created_at

quiz_results
├── id
├── user_id (Foreign Key)
├── quiz_type
├── score
├── diagnosis
└── created_at

user_moods
├── id
├── user_id (Foreign Key)
├── mood_score
├── mood_date
├── notes
└── created_at

user_settings
├── id
├── user_id (Foreign Key)
├── push_notifications
├── daily_reminder
├── dark_mode
├── language
└── reminder_time
```

## 🔐 الأمان

- ✅ كلمات المرور مشفرة بـ SHA-256
- ✅ CORS محمي
- ✅ متغيرات البيئة حساسة
- ✅ معالجة آمنة للأخطاء

## 📝 متغيرات البيئة

انظر `.env.example` للحصول على قالب كامل

```env
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=nafsety_db
GROQ_API_KEY=your_groq_key
```

## 📖 التوثيق

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **دليل التثبيت**: انظر `SETUP_GUIDE.md`

## 🐛 حل المشاكل الشامل

انظر `SETUP_GUIDE.md` لحل المشاكل الشائعة والمتقدمة

## 📊 نموذج اختبار GAD-7

**الأسئلة (7 أسئلة):**
1. الشعور بالعصبية أو القلق
2. عدم القدرة على التحكم في القلق
3. القلق من أشياء مختلفة
4. صعوبة الاسترخاء
5. الانزعاج بسبب عدم القدرة على الجلوس
6. الخوف من حدوث شيء سيء
7. عدم الشعور بالهدوء

**الإجابات:**
- 0 = لم تحدث مطلقاً
- 1 = عدة أيام
- 2 = أكثر من نصف الأيام
- 3 = معظم الأيام

**الدرجات:**
- 0-4: لا يوجد قلق
- 5-9: قلق بسيط
- 10-14: قلق متوسط
- 15-21: قلق شديد

## 🤝 المساهمة

نرحب بالمساهمات! يرجى:

1. Fork المشروع
2. إنشاء فرع للميزة (`git checkout -b feature/amazing-feature`)
3. Commit التغييرات (`git commit -m 'Add amazing feature'`)
4. Push للفرع (`git push origin feature/amazing-feature`)
5. فتح Pull Request

## 📄 الترخيص

هذا المشروع مرخص تحت MIT License

## 📧 التواصل

- 📧 البريد الإلكتروني: support@nafsety.com
- 💬 GitHub Issues: للمشاكل الفنية

---

**تم التطوير بـ ❤️ من قبل فريق Nafsety**

آخر تحديث: أبريل 2026
الإصدار: 5.1.0
