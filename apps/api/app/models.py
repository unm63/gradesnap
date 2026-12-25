import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def uid() -> str:
    return str(uuid.uuid4())


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String)
    password_hash: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    classes = relationship("ClassRoom", back_populates="teacher")
    assignments = relationship("Assignment", back_populates="teacher")
    jobs = relationship("GradingJob", back_populates="teacher")


class ClassRoom(Base):
    __tablename__ = "classes"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    teacher_id: Mapped[str] = mapped_column(ForeignKey("teachers.id"), index=True)
    name: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    teacher = relationship("Teacher", back_populates="classes")
    students = relationship("Student", back_populates="classroom", cascade="all, delete-orphan")


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (UniqueConstraint("class_id", "display_name", name="uq_class_student_name"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    class_id: Mapped[str] = mapped_column(ForeignKey("classes.id"), index=True)
    display_name: Mapped[str] = mapped_column(String)

    classroom = relationship("ClassRoom", back_populates="students")


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    teacher_id: Mapped[str] = mapped_column(ForeignKey("teachers.id"), index=True)
    class_id: Mapped[str] = mapped_column(ForeignKey("classes.id"), nullable=True)
    title: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    teacher = relationship("Teacher", back_populates="assignments")
    problems = relationship("Problem", back_populates="assignment", cascade="all, delete-orphan", order_by="Problem.number")
    jobs = relationship("GradingJob", back_populates="assignment")


class Problem(Base):
    __tablename__ = "problems"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    assignment_id: Mapped[str] = mapped_column(ForeignKey("assignments.id"), index=True)
    number: Mapped[int] = mapped_column(Integer)
    prompt: Mapped[str] = mapped_column(Text, default="")
    answer_key: Mapped[str] = mapped_column(Text)
    points: Mapped[int] = mapped_column(Integer, default=5)
    rubric_json: Mapped[str] = mapped_column(Text, default="{}")
    allow_fraction_decimal: Mapped[bool] = mapped_column(Boolean, default=True)
    allow_symbolic: Mapped[bool] = mapped_column(Boolean, default=False)

    assignment = relationship("Assignment", back_populates="problems")


class GradingJob(Base):
    __tablename__ = "grading_jobs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    teacher_id: Mapped[str] = mapped_column(ForeignKey("teachers.id"), index=True)
    assignment_id: Mapped[str] = mapped_column(ForeignKey("assignments.id"), index=True)
    label: Mapped[str] = mapped_column(String, default="")
    status: Mapped[str] = mapped_column(String, default="created")
    stage: Mapped[str] = mapped_column(String, nullable=True)
    percent_complete: Mapped[int] = mapped_column(Integer, default=0)
    pages_processed: Mapped[int] = mapped_column(Integer, default=0)
    pages_total: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_by: Mapped[str] = mapped_column(String, nullable=True)

    teacher = relationship("Teacher", back_populates="jobs")
    assignment = relationship("Assignment", back_populates="jobs")
    uploads = relationship("Upload", back_populates="job", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="job", cascade="all, delete-orphan")
    audit_events = relationship("AuditEvent", back_populates="job", cascade="all, delete-orphan")
    exports = relationship("Export", back_populates="job", cascade="all, delete-orphan")


class Upload(Base):
    __tablename__ = "uploads"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    job_id: Mapped[str] = mapped_column(ForeignKey("grading_jobs.id"), index=True)
    filename: Mapped[str] = mapped_column(String)
    content_type: Mapped[str] = mapped_column(String)
    size_bytes: Mapped[int] = mapped_column(Integer)
    storage_path: Mapped[str] = mapped_column(String)
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    job = relationship("GradingJob", back_populates="uploads")


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    job_id: Mapped[str] = mapped_column(ForeignKey("grading_jobs.id"), index=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.id"), nullable=True)
    display_name: Mapped[str] = mapped_column(String, nullable=True)
    mapping_source: Mapped[str] = mapped_column(String, default="unmapped")
    page_image_path: Mapped[str] = mapped_column(String, nullable=True)
    review_status: Mapped[str] = mapped_column(String, default="pending")
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("GradingJob", back_populates="submissions")
    grades = relationship("Grade", back_populates="submission", cascade="all, delete-orphan")


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    submission_id: Mapped[str] = mapped_column(ForeignKey("submissions.id"), index=True)
    problem_id: Mapped[str] = mapped_column(ForeignKey("problems.id"))
    extracted_math: Mapped[str] = mapped_column(Text, default="")
    extracted_math_latex: Mapped[str] = mapped_column(Text, default="")
    ocr_confidence: Mapped[float] = mapped_column(Float, default=1.0)
    score: Mapped[int] = mapped_column(Integer, default=0)
    max_score: Mapped[int] = mapped_column(Integer, default=0)
    rubric_tier_id: Mapped[str] = mapped_column(String, default="zero")
    feedback: Mapped[str] = mapped_column(Text, default="")
    rationale: Mapped[str] = mapped_column(Text, default="")
    teacher_override_json: Mapped[str] = mapped_column(Text, nullable=True)

    submission = relationship("Submission", back_populates="grades")
    flags = relationship("Flag", back_populates="grade", cascade="all, delete-orphan")


class Flag(Base):
    __tablename__ = "flags"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    grade_id: Mapped[str] = mapped_column(ForeignKey("grades.id"), index=True)
    type: Mapped[str] = mapped_column(String)
    message: Mapped[str] = mapped_column(Text)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    resolution: Mapped[str] = mapped_column(String, nullable=True)
    resolved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by: Mapped[str] = mapped_column(String, nullable=True)

    grade = relationship("Grade", back_populates="flags")


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    job_id: Mapped[str] = mapped_column(ForeignKey("grading_jobs.id"), index=True)
    event_type: Mapped[str] = mapped_column(String)
    actor_id: Mapped[str] = mapped_column(String)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    metadata_json: Mapped[str] = mapped_column(Text, default="{}")

    job = relationship("GradingJob", back_populates="audit_events")


class Export(Base):
    __tablename__ = "exports"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    job_id: Mapped[str] = mapped_column(ForeignKey("grading_jobs.id"), index=True)
    format: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="ready")
    storage_path: Mapped[str] = mapped_column(String)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    job = relationship("GradingJob", back_populates="exports")
