
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    func
)

from app.database import Base


class StudyTask(Base):
    __tablename__ = "study_tasks"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    title = Column(String(200), nullable=False)
    subject = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)

    study_date = Column(String(20), nullable=False)
    start_time = Column(String(20), nullable=True)
    duration_minutes = Column(Integer, default=60)

    priority = Column(String(20), default="Medium")
    completed = Column(Boolean, default=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
