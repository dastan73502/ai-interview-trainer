"""Request/response schemas shared by the API and the LLM layer."""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints, field_validator, model_validator

from app.catalog import CUSTOM_ROLE, ROLES
from app.problems import PROBLEMS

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


class RoleRequest(BaseModel):
    """A job that is not in the catalog, described by a title, a posting or both."""

    title: ShortText = ""
    posting: str = Field(default="", max_length=6_000)
    level: Level = Level.middle

    @model_validator(mode="after")
    def something_is_given(self) -> "RoleRequest":
        if not self.title and not self.posting.strip():
            raise ValueError("Enter a job title or paste a job posting")
        return self


class RoleDraft(BaseModel):
    """Shape the LLM must return for a role that is not in the catalog."""

    is_real_job: bool = Field(description="False for random text, jokes and illegal work")
    title: str = Field(description="Short job title in English, without the level")
    is_it: bool = Field(description="True for software, data and other IT jobs")
    competencies: list[str] = Field(description="4 skills to score, 1 to 3 words each, without Communication")
    fundamentals: list[str] = Field(description="10 questions about core knowledge")
    deep_dive: list[str] = Field(description="10 questions about realistic situations")
    cases: list[str] = Field(description="3 larger tasks as noun phrases, such as 'a menu for a new cafe'")


class CustomRole(BaseModel):
    title: ShortText = Field(min_length=1)
    group: Literal["it", "other"] = "other"
    posting: str = Field(default="", max_length=6_000)
    competencies: list[ShortText] = Field(min_length=3, max_length=6)
    # A long interview needs four questions in one stage.
    fundamentals: list[QuestionText] = Field(min_length=4, max_length=15)
    deep_dive: list[QuestionText] = Field(min_length=4, max_length=15)
    cases: list[QuestionText] = Field(min_length=1, max_length=5)


class Setup(BaseModel):
    role: str
    mode: Literal["chat", "call"] = "chat"
    coding: bool = Field(default=False, description="Include a coding task. Only calls have one")
    custom: CustomRole | None = None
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
    recent_problems: list[ShortText] = Field(default_factory=list, max_length=60)

    @field_validator("role")
    @classmethod
    def role_must_exist(cls, value: str) -> str:
        if value not in ROLES and value != CUSTOM_ROLE:
            raise ValueError("Unknown role")
        return value

    @model_validator(mode="after")
    def custom_role_needs_details(self) -> "Setup":
        if self.role == CUSTOM_ROLE and self.custom is None:
            raise ValueError("A custom role needs its details")
        return self


TurnKind = Literal["question", "follow_up", "harder", "redirect", "closing", "answer"]


def _known_problem(value: str) -> str:
    if value not in PROBLEMS:
        raise ValueError("Unknown problem")
    return value


ProblemId = Annotated[str, AfterValidator(_known_problem)]


class CodingLine(BaseModel):
    speaker: Literal["interviewer", "candidate"]
    text: str = Field(min_length=1, max_length=MAX_ANSWER_CHARS)


class CodingWork(BaseModel):
    """What happened during the coding task of a call."""

    problem_id: ProblemId
    code: str = Field(max_length=10_000)
    passed: int = Field(default=0, ge=0)
    total: int = Field(default=0, ge=0)
    runs: int = Field(default=0, ge=0)
    talk: list[CodingLine] = Field(default_factory=list, max_length=60)


class Turn(BaseModel):
    speaker: Literal["interviewer", "candidate"]
    text: str = Field(min_length=1, max_length=MAX_ANSWER_CHARS)
    kind: TurnKind = "question"
    coding: CodingWork | None = None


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


class CallDraft(BaseModel):
    """The same for a call. It is short, because the candidate waits for the voice."""

    message: str = Field(description="What the interviewer says next, 1 to 3 short spoken sentences")
    kind: Literal["question", "follow_up", "harder", "redirect", "closing"]


class InterviewerTurn(InterviewerDraft):
    stage: int
    finished: bool
    problem_id: str | None = None  # set when this message starts the coding task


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


class CodeResults(BaseModel):
    """Test results from the browser. Only the first failure is needed to talk about it."""

    passed: int = Field(ge=0)
    total: int = Field(ge=0)
    first_failure: str = Field(default="", max_length=2_000)


class CoachRequest(BaseModel):
    problem_id: ProblemId
    code: str = Field(max_length=10_000)
    results: CodeResults | None = None
    messages: list[Turn] = Field(min_length=1, max_length=40)
    after_run: bool = False  # the tests just finished and Alex comments without being asked
    call: bool = False  # spoken: Alex may stay silent while the candidate thinks aloud
    language: Language = Language.en

    @field_validator("messages")
    @classmethod
    def candidate_speaks_last(cls, turns: list[Turn]) -> list[Turn]:
        if turns[-1].speaker != "candidate":
            raise ValueError("The last message must come from the candidate")
        return turns


class CoachReply(BaseModel):
    message: str = Field(description="What Alex says next, 1 to 4 sentences of plain text")


class CallCoachDraft(BaseModel):
    should_reply: bool = Field(description="False when the candidate only thinks aloud and needs no answer")
    message: str = Field(description="What Alex says, 1 to 3 short spoken sentences, or empty")


class ResumeText(BaseModel):
    text: str
    truncated: bool
