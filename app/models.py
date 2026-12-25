"""Request/response schemas shared by the API and the LLM layer."""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

from app.catalog import ROLES

MAX_RESUME_CHARS = 20_000
MAX_ANSWER_CHARS = 8_000

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)]
QuestionText = Annotated[str, StringConstraints(max_length=500)]


class Level(StrEnum):
    intern = "intern"
    junior = "junior"
    middle = "middle"
    senior = "senior"
    lead = "lead"


class InterviewFormat(StrEnum):
    technical = "technical"
    behavioral = "behavioral"
    mixed = "mixed"
    system_design = "system_design"


class InterviewLength(StrEnum):
    short = "short"
    standard = "standard"
    long = "long"


class Language(StrEnum):
    en = "en"
    ru = "ru"
    pl = "pl"
    kk = "kk"


class Style(StrEnum):
    friendly = "friendly"
    neutral = "neutral"
    strict = "strict"


class Profile(BaseModel):
    """What the candidate says about themselves. Every field is optional."""

    skills: list[ShortText] = Field(default_factory=list, max_length=30)
    education: str = Field(default="", max_length=500)
    experience: str = Field(default="", max_length=2_000)
    projects: str = Field(default="", max_length=2_000)
    resume_text: str = Field(default="", max_length=MAX_RESUME_CHARS)

    def is_empty(self) -> bool:
        return not any([self.skills, self.education, self.experience, self.projects, self.resume_text])


class Setup(BaseModel):
    role: str
    level: Level = Level.middle
    format: InterviewFormat = InterviewFormat.mixed
    length: InterviewLength = InterviewLength.standard
    language: Language = Language.en
    style: Style = Style.neutral
    profile: Profile = Field(default_factory=Profile)
    seed: int = Field(default=0, ge=0, lt=2**31, description="Picks the questions. Keep it for a whole interview")
    recent_questions: list[QuestionText] = Field(
        default_factory=list, max_length=20, description="Asked in earlier interviews, so avoid them"
    )

    @field_validator("role")
    @classmethod
    def role_must_exist(cls, value: str) -> str:
        if value not in ROLES:
            raise ValueError("Unknown role")
        return value


TurnKind = Literal["question", "follow_up", "harder", "redirect", "closing", "answer"]


class Turn(BaseModel):
    speaker: Literal["interviewer", "candidate"]
    text: str = Field(min_length=1, max_length=MAX_ANSWER_CHARS)
    kind: TurnKind = "question"


class InterviewRequest(BaseModel):
    setup: Setup
    transcript: list[Turn] = Field(default_factory=list, max_length=40)

    @field_validator("transcript")
    @classmethod
    def speakers_must_alternate(cls, turns: list[Turn]) -> list[Turn]:
        for i, turn in enumerate(turns):
            if turn.speaker != ("interviewer" if i % 2 == 0 else "candidate"):
                raise ValueError("The transcript must alternate, starting with the interviewer")
        return turns


class CompetencyScore(BaseModel):
    name: str
    score: float | None = Field(description="0 to 10, or null if there is no evidence yet")


class InterviewerDraft(BaseModel):
    """Shape the LLM must return for each interviewer turn."""

    message: str = Field(description="What the interviewer says next, 1 to 4 sentences")
    kind: Literal["question", "follow_up", "harder", "redirect", "closing"]
    competencies: list[CompetencyScore]
    notes: list[str] = Field(description="Up to 3 short notes on what to check next and why. The candidate sees them, so give no hints")


class InterviewerTurn(InterviewerDraft):
    stage: int
    finished: bool


class ScorecardItem(BaseModel):
    name: str
    score: float | None = Field(description="0 to 10, or null if it was not assessed")
    comment: str = Field(description="One sentence of evidence")


class KeyMoment(BaseModel):
    kind: Literal["strong", "concern"]
    summary: str
    quote: str = Field(description="Exact words copied from a candidate answer, under 200 characters")
    better_answer: str = Field(description="For a concern: what a strong answer would say. Otherwise empty")


class ClaimedSkill(BaseModel):
    skill: str
    status: Literal["confirmed", "partly", "not_shown", "not_tested"]
    evidence: str


class ReportDraft(BaseModel):
    """Shape the LLM must return for the final report."""

    verdict: Literal["strong_hire", "hire", "lean_hire", "lean_no_hire", "no_hire", "not_assessed"]
    summary: str
    scorecard: list[ScorecardItem]
    key_moments: list[KeyMoment]
    claimed_skills: list[ClaimedSkill]
    practice_plan: list[str]


class HiringReport(ReportDraft):
    overall_score: float | None


class ResumeText(BaseModel):
    text: str
    truncated: bool
