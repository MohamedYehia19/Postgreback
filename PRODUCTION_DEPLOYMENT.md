# 🚀 دليل نشر Nafsety API في الإنتاج

## 📋 قبل البدء

- [ ] Domain/IP للسيرفر
- [ ] SSL Certificate (لـ HTTPS)
- [ ] PostgreSQL مثبت وآمن
- [ ] Python 3.11+
- [ ] Git (اختياري)

---

## 🏗️ الخطوة 1: إعداد السيرفر

### على DigitalOcean / AWS / Linode

```bash
# 1. تحديث النظام
sudo apt update && sudo apt upgrade -y

# 2. تثبيت المتطلبات
sudo apt install -y python3.11 python3-pip postgresql postgresql-contrib nginx

# 3. إنشاء مستخدم للتطبيق
sudo useradd -m -s /bin/bash nafsety
sudo -i -u nafsety

# 4. نسخ المشروع
git clone <repo-url> ~/nafsety
cd ~/nafsety

# 5. إنشاء بيئة افتراضية
python3.11 -m venv venv
source venv/bin/activate

# 6. تثبيت المكتبات
pip install -r requirements.txt
pip install gunicorn
```

---

## 🗄️ الخطوة 2: إعداد PostgreSQL

```bash
# دخول PostgreSQL
sudo -i -u postgres
psql

# إنشاء قاعدة بيانات آمنة
CREATE DATABASE nafsety_prod;
CREATE USER nafsety WITH PASSWORD 'very_strong_password_here';
ALTER ROLE nafsety SET client_encoding TO 'utf8';
ALTER ROLE nafsety SET default_transaction_isolation TO 'read committed';
ALTER ROLE nafsety SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE nafsety_prod TO nafsety;
\q
exit
```

---

## 🔐 الخطوة 3: إعداد متغيرات البيئة الآمنة

```bash
# انتقل لمستخدم التطبيق
sudo -i -u nafsety
cd ~/nafsety

# أنشئ ملف .env آمن
nano .env
```

أضف هذه المتغيرات:

```env
# قاعدة البيانات
DB_USER=nafsety
DB_PASSWORD=very_strong_password_here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=nafsety_prod

# Groq API
GROQ_API_KEY=your_groq_key

# الإنتاج
ENVIRONMENT=production
WORKERS=4

# الأمان
SECRET_KEY=your_secret_key_here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# السجلات
LOG_LEVEL=INFO
```

---

## 🚀 الخطوة 4: إعداد Gunicorn

```bash
# أنشئ ملف systemd service
sudo nano /etc/systemd/system/nafsety.service
```

أضف هذا:

```ini
[Unit]
Description=Nafsety API
After=network.target postgresql.service

[Service]
User=nafsety
WorkingDirectory=/home/nafsety/nafsety
Environment="PATH=/home/nafsety/nafsety/venv/bin"
ExecStart=/home/nafsety/nafsety/venv/bin/gunicorn \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8000 \
    main:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

ثم:

```bash
# تفعيل الخدمة
sudo systemctl enable nafsety
sudo systemctl start nafsety
sudo systemctl status nafsety
```

---

## 🔒 الخطوة 5: إعداد Nginx كـ Reverse Proxy

```bash
# أنشئ ملف التكوين
sudo nano /etc/nginx/sites-available/nafsety
```

أضف هذا:

```nginx
upstream nafsety {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    listen [::]:80;
    server_name yourdomain.com www.yourdomain.com;

    # إعادة التوجيه إلى HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # شهادات SSL
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # إعدادات SSL الأمان
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # حدود الحجم
    client_max_body_size 10M;

    # رؤوس الأمان
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;

    # الضغط
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css text/xml text/javascript 
               application/x-javascript application/xml+rss 
               application/json application/javascript;

    location / {
        proxy_pass http://nafsety;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # السجلات
    access_log /var/log/nginx/nafsety_access.log;
    error_log /var/log/nginx/nafsety_error.log;
}
```

ثم:

```bash
# تفعيل الموقع
sudo ln -s /etc/nginx/sites-available/nafsety /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 🔒 الخطوة 6: تثبيت SSL Certificate (مجاني)

```bash
# تثبيت Certbot
sudo apt install -y certbot python3-certbot-nginx

# الحصول على شهادة مجانية
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com

# تجديد تلقائي
sudo systemctl enable certbot.timer
```

---

## 📊 الخطوة 7: المراقبة والسجلات

```bash
# عرض سجلات الـ API
sudo journalctl -u nafsety -f

# عرض سجلات Nginx
sudo tail -f /var/log/nginx/nafsety_error.log

# مراقبة الموارد
htop
```

---

## 🔄 الخطوة 8: Backup والتحديثات

### نسخ احتياطية يومية من قاعدة البيانات

```bash
# أنشئ سكريبت backup
sudo nano /home/nafsety/backup.sh
```

أضف هذا:

```bash
#!/bin/bash

BACKUP_DIR="/home/nafsety/backups"
mkdir -p $BACKUP_DIR

# يومي
pg_dump -U nafsety nafsety_prod | gzip > "$BACKUP_DIR/nafsety_$(date +%Y%m%d_%H%M%S).sql.gz"

# احتفظ بآخر 30 يوم فقط
find $BACKUP_DIR -mtime +30 -delete
```

ثم:

```bash
# اجعله قابل للتنفيذ
chmod +x /home/nafsety/backup.sh

# أضفه للـ Cron (كل يوم في الساعة 2 صباحاً)
crontab -e
0 2 * * * /home/nafsety/backup.sh
```

### تحديث التطبيق

```bash
# سحب أحدث النسخة
sudo -i -u nafsety
cd ~/nafsety
git pull origin main

# تحديث المكتبات
source venv/bin/activate
pip install -r requirements.txt

# إعادة تشغيل الخدمة
sudo systemctl restart nafsety
```

---

## ✅ قائمة التحقق من الأمان

- [ ] تغيير كلمات المرور الافتراضية
- [ ] تفعيل HTTPS/SSL
- [ ] إعداد جدار الحماية (Firewall)
- [ ] إخفاء إصدار Python/Nginx
- [ ] تعطيل Debug Mode
- [ ] إعداد رؤوس الأمان (Security Headers)
- [ ] تفعيل CORS بحذر
- [ ] إعداد نسخ احتياطية منتظمة
- [ ] مراقبة السجلات (Logging)
- [ ] تحديثات أمان منتظمة

---

## 🔧 أوامر مفيدة

```bash
# فحص حالة الخدمة
sudo systemctl status nafsety

# إعادة تشغيل
sudo systemctl restart nafsety

# إيقاف
sudo systemctl stop nafsety

# عرض السجلات
sudo journalctl -u nafsety -n 50

# اختبر الـ API
curl https://yourdomain.com/

# فحص قاعدة البيانات
sudo -u postgres psql nafsety_prod
```

---

## 📈 المراقبة المستقبلية

### استخدم أدوات مثل:
- **Prometheus** للمراقبة
- **ELK Stack** للسجلات
- **Sentry** لتتبع الأخطاء
- **DataDog** للمراقبة الشاملة

---

## 🆘 استكشاف الأخطاء

### الخدمة لا تبدأ

```bash
sudo journalctl -u nafsety -n 50 --no-pager
# ابحث عن الخطأ في السجلات
```

### قاعدة البيانات لا تتصل

```bash
sudo -u postgres psql -c "SELECT version();"
# تأكد من أن PostgreSQL يعمل
```

### Nginx لا يعيد التوجيه

```bash
sudo nginx -t  # فحص التكوين
sudo systemctl reload nginx
```

---

## 📞 الدعم

للمزيد من المساعدة اقرأ:
- README.md
- SETUP_GUIDE.md
- QUICK_START.md

---

**آخر تحديث:** أبريل 2026
