import joblib
import httpx
import numpy as np
import os
import json
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from datetime import date, datetime
import hashlib
import uvicorn

# تحميل متغيرات البيئة من .env
load_dotenv()

# ================== 1. إعداد قاعدة البيانات ==================
# استخدام متغيرات البيئة للاتصال بـ PostgreSQL
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "nafsety_db")

SQLALCHEMY_DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ================== 2. جداول قاعدة البيانات ==================

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    points = Column(Integer, default=0)
    phone = Column(String, nullable=True)
    created_at = Column(String, default=lambda: datetime.now().isoformat())
    
    results = relationship("QuizResult", back_populates="owner")
    moods = relationship("UserMood", back_populates="owner")
    settings = relationship("UserSettings", back_populates="owner", uselist=False)

class QuizResult(Base):
    __tablename__ = "results"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    quiz_type = Column(String)
    score = Column(Integer)
    diagnosis = Column(String)
    created_at = Column(String, default=lambda: datetime.now().isoformat())
    
    owner = relationship("User", back_populates="results")

class UserMood(Base):
    __tablename__ = "user_moods"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    mood_score = Column(Integer)
    mood_date = Column(String)
    notes = Column(String, nullable=True)
    created_at = Column(String, default=lambda: datetime.now().isoformat())
    
    owner = relationship("User", back_populates="moods")

class UserSettings(Base):
    __tablename__ = "user_settings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    push_notifications = Column(Integer, default=1)
    daily_reminder = Column(Integer, default=1)
    dark_mode = Column(Integer, default=0)
    language = Column(String, default="en")
    reminder_time = Column(String, default="09:00")
    
    owner = relationship("User", back_populates="settings")

# إنشاء جميع الجداول
Base.metadata.create_all(bind=engine)

# ================== 3. الإعدادات والـ Schemas ==================
GROQ_API_KEY = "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"
GROQ_MODEL = "llama-3.3-70b-versatile"

# ================== مسارات مهمة ==================
MODELS_DIR = "models"  # مجلد الموديلات
if not os.path.exists(MODELS_DIR):
    os.makedirs(MODELS_DIR)

app = FastAPI(title="Nafsety API")

# إضافة CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Schemas ---
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ProfileUpdate(BaseModel):
    name: str
    phone: Optional[str] = None

class ChangePasswordRequest(BaseModel):
    user_id: int
    old_password: str
    new_password: str

class ChatInput(BaseModel):
    user_id: int
    message: str

class PredictInput(BaseModel):
    user_id: int
    quiz_type: str 
    answers: List[int]

class AddMoodRequest(BaseModel):
    user_id: int
    mood_score: int

class UpdateSettingsRequest(BaseModel):
    user_id: int
    push_notifications: Optional[bool] = None
    daily_reminder: Optional[bool] = None
    dark_mode: Optional[bool] = None
    language: Optional[str] = None
    reminder_time: Optional[str] = None

# ================== 4. دوال مساعدة ==================
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed

def get_db():
    db = SessionLocal()
    try: 
        yield db
    finally: 
        db.close()

# ================== 5. Endpoints المصادقة ==================

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user: 
        raise HTTPException(status_code=400, detail="الإيميل موجود بالفعل")
    
    new_user = User(
        name=user.name, 
        email=user.email, 
        password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    default_settings = UserSettings(user_id=new_user.id)
    db.add(default_settings)
    db.commit()
    
    return {
        "user_id": new_user.id, 
        "full_name": new_user.name,
        "email": new_user.email,
        "status": "success"
    }

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="الإيميل أو كلمة المرور غير صحيحة")
    
    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="الإيميل أو كلمة المرور غير صحيحة")
    
    return {
        "user_id": db_user.id,
        "full_name": db_user.name,
        "email": db_user.email,
        "points": db_user.points,
        "status": "success"
    }

# ================== 6. Endpoints البروفايل ==================

@app.get("/profile/{user_id}")
def get_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: 
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    return {
        "full_name": user.name,
        "email": user.email,
        "phone": user.phone or "",
        "points": user.points
    }

@app.put("/profile/update/{user_id}")
def update_profile(user_id: int, data: ProfileUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: 
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    user.name = data.name
    if data.phone:
        user.phone = data.phone
    
    db.commit()
    return {"status": "success", "message": "تم تحديث البيانات بنجاح"}

@app.post("/change_password")
def change_password(data: ChangePasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    if not verify_password(data.old_password, user.password):
        raise HTTPException(status_code=401, detail="كلمة المرور القديمة غير صحيحة")
    
    user.password = hash_password(data.new_password)
    db.commit()
    
    return {"status": "success", "message": "تم تغيير كلمة المرور بنجاح"}

@app.post("/logout/{user_id}")
def logout(user_id: int):
    return {"status": "success", "message": "تم تسجيل الخروج"}

# ================== 7. Endpoints المزاج ==================

@app.post("/add_mood")
def add_mood(data: AddMoodRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    today_str = date.today().isoformat()
    
    mood = db.query(UserMood).filter(
        UserMood.user_id == data.user_id,
        UserMood.mood_date == today_str
    ).first()
    
    if mood:
        mood.mood_score = data.mood_score
    else:
        mood = UserMood(
            user_id=data.user_id,
            mood_score=data.mood_score,
            mood_date=today_str
        )
        db.add(mood)
    
    user.points += 5
    db.commit()
    
    return {"status": "success", "points": user.points, "mood_score": data.mood_score}

# ================== 8. Endpoints Dashboard ==================

@app.get("/dashboard/{user_id}")
def get_dashboard(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    sessions_count = db.query(QuizResult).filter(QuizResult.user_id == user_id).count()
    
    today_str = date.today().isoformat()
    today_mood = db.query(UserMood).filter(
        UserMood.user_id == user_id,
        UserMood.mood_date == today_str
    ).first()
    
    recent_results = db.query(QuizResult).filter(
        QuizResult.user_id == user_id
    ).order_by(QuizResult.created_at.desc()).limit(3).all()
    
    return {
        "full_name": user.name,
        "email": user.email,
        "sessions_count": sessions_count,
        "points": user.points,
        "today_mood": today_mood.mood_score if today_mood else None,
        "recent_results": [
            {
                "type": r.quiz_type,
                "score": r.score,
                "diagnosis": r.diagnosis,
                "date": r.created_at
            } for r in recent_results
        ]
    }

@app.get("/profile_stats/{user_id}")
def get_profile_stats(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    sessions_count = db.query(QuizResult).filter(QuizResult.user_id == user_id).count()
    
    return {
        "sessions": sessions_count,
        "points": user.points
    }

# ================== 9. Endpoints الإعدادات ==================

@app.get("/settings/{user_id}")
def get_settings(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    settings = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    if not settings:
        settings = UserSettings(user_id=user_id)
        db.add(settings)
        db.commit()
    
    return {
        "push_notifications": bool(settings.push_notifications),
        "daily_reminder": bool(settings.daily_reminder),
        "dark_mode": bool(settings.dark_mode),
        "language": settings.language,
        "reminder_time": settings.reminder_time
    }

@app.put("/settings/update")
def update_settings(data: UpdateSettingsRequest, db: Session = Depends(get_db)):
    settings = db.query(UserSettings).filter(UserSettings.user_id == data.user_id).first()
    if not settings:
        settings = UserSettings(user_id=data.user_id)
        db.add(settings)
    
    if data.push_notifications is not None:
        settings.push_notifications = 1 if data.push_notifications else 0
    if data.daily_reminder is not None:
        settings.daily_reminder = 1 if data.daily_reminder else 0
    if data.dark_mode is not None:
        settings.dark_mode = 1 if data.dark_mode else 0
    if data.language:
        settings.language = data.language
    if data.reminder_time:
        settings.reminder_time = data.reminder_time
    
    db.commit()
    return {"status": "success"}

# ================== 10. Endpoints الإشعارات ==================

@app.get("/notifications/{user_id}")
def get_notifications(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    notifications = [
        {
            "id": 1, 
            "title": "تذكير يومي", 
            "body": "لا تنسَ تسجيل حالتك المزاجية اليوم!", 
            "is_read": False, 
            "created_at": datetime.now().isoformat()
        }
    ]
    return {"notifications": notifications}

# ================== 11. Endpoints الذكاء الاصطناعي مع Groq فقط ==================

@app.post("/chat")
async def chat_with_ai(data: ChatInput, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user: 
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            json={
                "messages": [
                    {"role": "system", "content": "أنت مساعد نفسي ذكي. تحدث بلغة عربية بسيطة ولطيفة وحنونة. ساعد المستخدم بمشاعره وقدم له نصائح مفيدة."}, 
                    {"role": "user", "content": data.message}
                ],
                "model": GROQ_MODEL,
                "temperature": 0.7,
                "max_tokens": 500
            },
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"}
        )
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=f"خطأ من Groq API: {response.text}")
        
        result = response.json()
        reply = result["choices"][0]["message"]["content"]
        user.points += 10
        db.commit()
        return {"reply": reply, "points": user.points}

# ================== 12. Endpoints التحليل النفسي مع الموديلات ==================

def normalize_quiz_name(quiz_type: str) -> str:
    """
    تطبيع اسم الـ quiz للمطابقة مع أسماء الملفات
    أمثلة:
    - "gad7" -> "GAD-7"
    - "GAD7" -> "GAD-7"
    - "phq9" -> "PHQ-9"
    - "PHQ-9" -> "PHQ-9"
    """
    quiz = quiz_type.upper().replace("_", "-")
    
    # قاموس التحويل
    conversions = {
        "GAD7": "GAD-7",
        "GAD-7": "GAD-7",
        "PHQ9": "PHQ-9",
        "PHQ-9": "PHQ-9",
        "PSS10": "PSS-10",
        "PSS-10": "PSS-10",
        "YBOCS": "Y-BOCS",
        "Y-BOCS": "Y-BOCS",
        "MDQ": "MDQ",
    }
    
    return conversions.get(quiz, quiz)

@app.post("/predict")
def predict(data: PredictInput, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.id == data.user_id).first()
        if not user: 
            raise HTTPException(status_code=404, detail="المستخدم غير موجود")
        
        # تطبيع اسم الـ quiz
        normalized_quiz = normalize_quiz_name(data.quiz_type)
        
        # البحث عن ملف الموديل في مجلد models
        possible_names = [
            os.path.join(MODELS_DIR, f"{normalized_quiz}_model.pkl"),
            os.path.join(MODELS_DIR, f"{normalized_quiz}_model.pkl"),
            os.path.join(MODELS_DIR, f"{data.quiz_type}_model.pkl")
        ]
        
        model_file = None
        for name in possible_names:
            if os.path.exists(name):
                model_file = name
                break
        
        if not model_file:
            # إرجاع رسالة خطأ توضيحية مع قائمة الموديلات المتاحة
            available_models = [f.replace('_model.pkl', '').replace('_map.json', '') for f in os.listdir(MODELS_DIR) if f.endswith('.pkl') and 'model' in f.lower()]
            raise HTTPException(
                status_code=404, 
                detail=f"موديل '{data.quiz_type}' غير موجود. يمكنك استخدام: {', '.join(sorted(set(available_models)))}"
            )
        
        # تحميل الموديل
        model = joblib.load(model_file)
        
        # تحويل الإجابات
        X = np.array(data.answers).reshape(1, -1)
        
        if X.shape[1] != model.n_features_in_:
            if X.shape[1] < model.n_features_in_:
                padding = np.zeros((1, model.n_features_in_ - X.shape[1]))
                X = np.hstack([X, padding])
            else:
                X = X[:, :model.n_features_in_]
        
        prediction = model.predict(X)[0]
        
        # البحث عن الـ map
        diagnosis_text = str(prediction)
        map_file = os.path.join(MODELS_DIR, f"{normalized_quiz}_map.json")
        
        if os.path.exists(map_file):
            with open(map_file, 'r', encoding='utf-8') as f:
                diagnosis_map = json.load(f)
                diagnosis_text = diagnosis_map.get(str(prediction), diagnosis_map.get(str(int(prediction)), str(prediction)))
        
        # حفظ النتيجة
        new_result = QuizResult(
            user_id=user.id,
            quiz_type=data.quiz_type,
            score=sum(data.answers),
            diagnosis=diagnosis_text
        )
        db.add(new_result)
        
        user.points += 50
        db.commit()
        
        return {
            "diagnosis": int(prediction) if isinstance(prediction, (int, np.integer)) else prediction,
            "diagnosis_text": diagnosis_text,
            "score": sum(data.answers),
            "points": user.points
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"خطأ في التنبؤ: {str(e)}")

# ================== 13. Endpoints التاريخ ==================

@app.get("/history/{user_id}")
def get_history(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: 
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    history = []
    for result in user.results:
        history.append({
            "id": result.id,
            "quiz_type": result.quiz_type,
            "score": result.score,
            "diagnosis": result.diagnosis,
            "date": result.created_at
        })
    
    return {"history": history}

# ================== 14. Endpoints إضافية ==================

@app.get("/models")
def list_models():
    models = [f for f in os.listdir(MODELS_DIR) if f.endswith('.pkl') and 'model' in f.lower()]
    model_names = [m.replace('_model.pkl', '') for m in models]
    
    # إضافة صيغ بديلة للأسماء
    aliases = {
        "GAD-7": ["gad7", "GAD7", "gad-7", "GAD-7"],
        "PHQ-9": ["phq9", "PHQ9", "phq-9", "PHQ-9"],
        "PSS-10": ["pss10", "PSS10", "pss-10", "PSS-10"],
        "Y-BOCS": ["ybocs", "YBOCS", "y-bocs", "Y-BOCS"],
        "MDQ": ["mdq", "MDQ"]
    }
    
    return {
        "available_models": sorted(model_names),
        "models_directory": MODELS_DIR,
        "accepted_formats": aliases
    }

@app.get("/")
def root():
    return {
        "message": "Nafsety API is running! 🚀",
        "version": "5.1.0",
        "endpoints": [
            "/register", "/login", "/profile/{user_id}",
            "/dashboard/{user_id}", "/chat", "/predict", "/add_mood", "/models"
        ],
        "example_predict": {
            "user_id": 5,
            "quiz_type": "gad7 أو GAD-7 أو GAD7",
            "answers": [3, 2, 2, 1, 1, 0, 2]
        }
    }

# ================== 15. تشغيل السيرفر ==================
if __name__ == "__main__":
    print("🚀 Starting Nafsety API Server...")
    print("📱 Server will run on: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🤖 Groq API: Enabled")
    print(f"📂 Models Directory: {os.path.abspath(MODELS_DIR)}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
