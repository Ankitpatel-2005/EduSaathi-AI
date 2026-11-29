
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base

# Database models
from app.models.user import User
from app.models.chat_history import ChatHistory
from app.models.learning import (
    Course,
    Enrollment,
    StudySession,
    Activity,
    Lesson,
    LessonCompletion
)
from app.models.quiz import QuizAttempt
from app.models.study import StudyTask

# API routers
from app.routers.auth import router as auth_router
from app.routers.tutor import router as tutor_router
from app.routers.pdf import router as pdf_router
from app.routers.chat import router as chat_router
from app.routers.learning import router as learning_router
from app.routers.quiz import router as quiz_router
from app.routers.study import router as study_router

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI
app = FastAPI(
    title="EduSaathi AI",
    description="Intelligent Personalized Learning and Student Assistance Platform",
    version="1.0.0"
)

# Frontend connection
frontend_url = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        frontend_url,
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Authentication API
app.include_router(auth_router)

# AI Tutor API
app.include_router(tutor_router)

# PDF Assistant API
app.include_router(pdf_router)

# Chat History API
app.include_router(chat_router)

# My Learning API
app.include_router(learning_router)

# AI Quiz API
app.include_router(quiz_router)

# Study Planner API
app.include_router(study_router)


@app.get("/")
def home():
    return {
        "success": True,
        "project": "EduSaathi AI",
        "message": "Welcome to EduSaathi AI",
        "version": "1.0.0"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "backend": "FastAPI",
        "database": "SQLite",
        "project": "EduSaathi AI"
    }


@app.get("/api/dashboard/summary")
def dashboard_summary():
    return {
        "success": True,
        "data": {
            "courses": 4,
            "completed_lessons": 12,
            "study_hours": 18,
            "quiz_average": 85
        }
    }
