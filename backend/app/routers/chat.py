
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.user import User
from app.models.chat_history import ChatHistory
from app.utils.token import decode_access_token

router = APIRouter(
    prefix="/api/chat",
    tags=["Chat History"]
)

bearer_scheme = HTTPBearer()


# Verify logged-in user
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


# Save chat request
class SaveChatRequest(BaseModel):
    question: str
    answer: str
    assistant_type: Optional[str] = "AI Tutor"


# Save a chat
@router.post("/save")
def save_chat(
    data: SaveChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = ChatHistory(
        user_id=current_user.id,
        question=data.question,
        answer=data.answer,
        assistant_type=data.assistant_type or "AI Tutor"
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return {
        "success": True,
        "message": "Chat saved successfully",
        "chat_id": chat.id
    }


# Get logged-in student's own history
@router.get("/my-history")
def my_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chats = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == current_user.id)
        .order_by(ChatHistory.created_at.desc())
        .all()
    )

    return {
        "success": True,
        "total": len(chats),
        "history": [
            {
                "id": chat.id,
                "question": chat.question,
                "answer": chat.answer,
                "assistant_type": chat.assistant_type,
                "created_at": chat.created_at
            }
            for chat in chats
        ]
    }


# Admin: View all students' chat history
@router.get("/admin/all-history")
def admin_all_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    chats = (
        db.query(ChatHistory, User)
        .join(User, ChatHistory.user_id == User.id)
        .order_by(ChatHistory.created_at.desc())
        .all()
    )

    return {
        "success": True,
        "total": len(chats),
        "history": [
            {
                "id": chat.id,
                "user_id": user.id,
                "student_name": user.full_name,
                "student_email": user.email,
                "question": chat.question,
                "answer": chat.answer,
                "assistant_type": chat.assistant_type,
                "created_at": chat.created_at
            }
            for chat, user in chats
        ]
    }


# Delete one chat (owner or admin)
@router.delete("/{chat_id}")
def delete_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = db.query(ChatHistory).filter(
        ChatHistory.id == chat_id
    ).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    if chat.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")

    db.delete(chat)
    db.commit()

    return {
        "success": True,
        "message": "Chat deleted successfully"
    }


# Clear all chats of logged-in student
@router.delete("/clear/my-history")
def clear_my_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db.query(ChatHistory).filter(
        ChatHistory.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "success": True,
        "message": "Your chat history has been cleared"
    }
