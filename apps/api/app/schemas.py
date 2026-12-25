from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    field: str
    message: str


class RegisterIn(BaseModel):
    email: str
    password: str = Field(min_length=8)
    display_name: str = Field(min_length=1)


class LoginIn(BaseModel):
    email: str
    password: str


class RefreshIn(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: str
    email: str
    display_name: str
    created_at: datetime | None = None


class AuthOut(BaseModel):
    user: UserOut
    access_token: str
    refresh_token: str
    expires_in: int


class StudentIn(BaseModel):
    display_name: str


class StudentOut(BaseModel):
    id: str
    display_name: str


class ClassCreateIn(BaseModel):
    name: str = Field(min_length=1)
    students: list[StudentIn] = []


class StudentsAddIn(BaseModel):
    students: list[StudentIn]


class RubricTier(BaseModel):
    id: str
    label: str
    points: int
    criteria: str = ""


class Rubric(BaseModel):
    type: str = "tiered"
    tiers: list[RubricTier]


class EquivalenceRules(BaseModel):
    allow_fraction_decimal: bool = True
    allow_symbolic: bool = False


class ProblemIn(BaseModel):
    number: int
    prompt: str = ""
    answer_key: str
    points: int = 5
    rubric: Rubric | None = None
    equivalence_rules: EquivalenceRules = EquivalenceRules()


class AssignmentCreateIn(BaseModel):
    title: str
    class_id: str | None = None
    problems: list[ProblemIn]


class JobCreateIn(BaseModel):
    assignment_id: str | None = None
    label: str = ""
    grade_mode: str = "ai_solve"


class MappingIn(BaseModel):
    student_id: str | None = None
    display_name: str | None = None


class GradePatchIn(BaseModel):
    score: int
    rubric_tier_id: str | None = None
    feedback: str | None = None
    note: str | None = None


class FlagResolveIn(BaseModel):
    resolution: str
    note: str | None = None


class ReviewIn(BaseModel):
    review_status: str = "reviewed"


class ApproveIn(BaseModel):
    confirm: bool = True
    note: str | None = None


class ExportIn(BaseModel):
    format: str = "csv"
    options: dict[str, Any] = {}
