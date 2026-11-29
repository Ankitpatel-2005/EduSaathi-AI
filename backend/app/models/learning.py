
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)

from app.database import Base


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    category = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    total_lessons = Column(Integer, default=10)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Enrollment(Base):
    __tablename__ = "enrollments"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "course_id",
            name="unique_student_course"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id"),
        nullable=False, index=True
    )
    course_id = Column(
        Integer, ForeignKey("courses.id"),
        nullable=False
    )
    completed_lessons = Column(Integer, default=0)
    enrolled_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class Lesson(Base):
    __tablename__ = "lessons"

    __table_args__ = (
        UniqueConstraint(
            "course_id",
            "lesson_number",
            name="unique_course_lesson"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(
        Integer, ForeignKey("courses.id"),
        nullable=False, index=True
    )
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    lesson_number = Column(Integer, nullable=False)
    duration_minutes = Column(Integer, default=20)


class LessonCompletion(Base):
    __tablename__ = "lesson_completions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "lesson_id",
            name="unique_user_lesson_completion"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id"),
        nullable=False, index=True
    )
    lesson_id = Column(
        Integer, ForeignKey("lessons.id"),
        nullable=False, index=True
    )
    completed_at = Column(DateTime(timezone=True), server_default=func.now())


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id"),
        nullable=False, index=True
    )
    duration_minutes = Column(Integer, nullable=False)
    studied_at = Column(DateTime(timezone=True), server_default=func.now())


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id"),
        nullable=False, index=True
    )
    activity_type = Column(String(50), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
