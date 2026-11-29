
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db
from app.models.study import StudyTask
from app.utils.token import decode_access_token
from app.models.user import User


router = APIRouter(prefix="/api/study", tags=["Study Planner"])

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    payload = decode_access_token(credentials.credentials)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")

    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


class StudyTaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    subject: str = Field(min_length=1, max_length=150)
    description: Optional[str] = None
    study_date: date
    start_time: Optional[str] = None
    duration_minutes: int = Field(default=60, ge=1, le=1440)
    priority: str = "Medium"


@router.post("/tasks")
def create_task(
    task_data: StudyTaskCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if task_data.priority not in ["Low", "Medium", "High"]:
        raise HTTPException(status_code=400, detail="Invalid priority")

    task = StudyTask(
        user_id=user.id,
        title=task_data.title,
        subject=task_data.subject,
        description=task_data.description,
        study_date=task_data.study_date.isoformat(),
        start_time=task_data.start_time,
        duration_minutes=task_data.duration_minutes,
        priority=task_data.priority
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return {"success": True, "task": task_to_dict(task)}


@router.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tasks = (
        db.query(StudyTask)
        .filter(StudyTask.user_id == user.id)
        .order_by(StudyTask.study_date, StudyTask.start_time)
        .all()
    )

    return {"tasks": [task_to_dict(task) for task in tasks]}


@router.patch("/tasks/{task_id}/complete")
def complete_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    task = db.query(StudyTask).filter(
        StudyTask.id == task_id,
        StudyTask.user_id == user.id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.completed = not task.completed
    db.commit()
    db.refresh(task)

    return {"success": True, "task": task_to_dict(task)}


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    task = db.query(StudyTask).filter(
        StudyTask.id == task_id,
        StudyTask.user_id == user.id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"success": True, "message": "Task deleted successfully"}


def task_to_dict(task):
    return {
        "id": task.id,
        "title": task.title,
        "subject": task.subject,
        "description": task.description,
        "study_date": task.study_date,
        "start_time": task.start_time,
        "duration_minutes": task.duration_minutes,
        "priority": task.priority,
        "completed": task.completed,
        "created_at": task.created_at.isoformat() if task.created_at else None
    }
