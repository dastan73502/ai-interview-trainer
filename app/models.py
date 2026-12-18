"""Request/response schemas shared by the API and the LLM layer."""

from enum import Enum

from pydantic import BaseModel, Field


class Difficulty(str, Enum):
    junior = "junior"
    middle = "middle"
    senior = "senior"


class Question(BaseModel):
    id: str
    topic: str
    difficulty: Difficulty
    text: str


class QuestionRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=80)
    difficulty: Difficulty = Difficulty.junior
    count: int = Field(default=3, ge=1, le=10)


class QuestionList(BaseModel):
    questions: list[Question]


class GeneratedQuestions(BaseModel):
    """Shape the LLM must return when generating questions."""

    questions: list[str]


class AnswerRequest(BaseModel):
    question: Question
    answer: str = Field(min_length=1, max_length=8000)


class Evaluation(BaseModel):
    """Shape the LLM must return when grading an answer."""

    score: int = Field(ge=0, le=10, description="0 = wrong or empty, 10 = excellent")
    strengths: list[str]
    gaps: list[str]
    model_answer: str = Field(description="A concise ideal answer")


class GradedAnswer(BaseModel):
    question: Question
    answer: str
    evaluation: Evaluation


class TopicStats(BaseModel):
    topic: str
    answered: int
    average_score: float
    is_weak_spot: bool


class Report(BaseModel):
    overall_score: float
    topics: list[TopicStats]
    weak_spots: list[str]
    recurring_gaps: list[str]


class ReportRequest(BaseModel):
    answers: list[GradedAnswer]
