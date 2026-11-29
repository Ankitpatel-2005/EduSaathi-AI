
import asyncio
import json
import urllib.request
import urllib.error

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.user import User
from app.models.chat_history import ChatHistory
from app.utils.token import decode_access_token

router = APIRouter(
    prefix="/api/tutor",
    tags=["AI Tutor"]
)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

bearer_scheme = HTTPBearer()


class TutorQuestion(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    payload = decode_access_token(credentials.credentials)

    if not payload or not payload.get("sub"):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


def generate_answer(question: str):
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are EduSaathi AI, a friendly and helpful "
                    "personal study tutor. Explain concepts in simple "
                    "English with examples. Help students understand "
                    "their subjects, coding and exam topics."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["message"]["content"]


@router.post("/ask")
async def ask_tutor(
    data: TutorQuestion,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    question = data.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:
        answer = await asyncio.to_thread(
            generate_answer,
            question
        )

        # Automatically save question and answer
        chat = ChatHistory(
            user_id=current_user.id,
            question=question,
            answer=answer,
            assistant_type="AI Tutor"
        )

        db.add(chat)
        db.commit()
        db.refresh(chat)

        return {
            "success": True,
            "question": question,
            "answer": answer,
            "chat_id": chat.id,
            "mode": "Local AI",
            "model": MODEL_NAME,
            "history_saved": True
        }

    except urllib.error.URLError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Ollama is not running. Please start Ollama."
        )

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"AI Tutor error: {str(error)}"
        )
