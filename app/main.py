"""FastAPI app: interview setup, resume upload, live interview and hiring report."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

import anthropic
from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.catalog import (
    CODING_FORMATS,
    LANGUAGES,
    LENGTHS,
    LEVELS,
    PLANS,
    ROLES,
    STYLES,
    can_code,
    format_labels,
    level_name,
    total_answers,
)
from app.interviewer import DemoInterviewer, Interviewer, LLMError, RoleError, default_interviewer
from app.models import (
    CoachReply,
    CoachRequest,
    CustomRole,
    HiringReport,
    InterviewerTurn,
    InterviewRequest,
    ResumeText,
    RoleRequest,
)
from app.problems import PROBLEMS
from app.resume import MAX_FILE_BYTES, ResumeError, extract_resume

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="AI Interview Trainer", version="0.2.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@lru_cache
def get_interviewer() -> Interviewer:
    return default_interviewer()


CurrentInterviewer = Annotated[Interviewer, Depends(get_interviewer)]


def _llm_call(fn, *args):
    try:
        return fn(*args)
    except RoleError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except anthropic.AuthenticationError as exc:
        raise HTTPException(status_code=502, detail="The Anthropic API key was not accepted.") from exc
    except anthropic.RateLimitError as exc:
        raise HTTPException(status_code=503, detail="The AI service is busy. Try again in a minute.") from exc
    except anthropic.APIStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI service error ({exc.status_code}).") from exc
    except anthropic.APIConnectionError as exc:
        raise HTTPException(status_code=503, detail="Could not reach the AI service.") from exc


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health(interviewer: CurrentInterviewer) -> dict:
    return {"status": "ok", "mode": "demo" if isinstance(interviewer, DemoInterviewer) else "claude"}


@app.get("/api/options")
def options() -> dict:
    return {
        "roles": [
            {"id": key, "name": role.name, "blurb": role.blurb, "group": role.group, "coding": can_code(key, role.group)}
            for key, role in ROLES.items()
        ],
        "levels": [
            {"id": key, "blurb": blurb} | {group: {"name": level_name(key, group)} for group in ("it", "other")}
            for key, (_, blurb) in LEVELS.items()
        ],
        "formats": [
            {"id": key, "coding": key in CODING_FORMATS}
            | {group: dict(zip(("name", "stages"), format_labels(key, group), strict=True)) for group in ("it", "other")}
            for key in PLANS
        ],
        # Every format has the same number of answers, which a test checks.
        "lengths": [
            {"id": key, "name": name, "answers": total_answers("mixed", key)} for key, name in LENGTHS.items()
        ],
        "languages": [{"id": key, "name": name} for key, name in LANGUAGES.items()],
        "styles": [{"id": key, "name": name, "blurb": blurb} for key, (name, blurb, _) in STYLES.items()],
    }


@app.post("/api/resume")
def upload_resume(file: UploadFile) -> ResumeText:
    try:
        return extract_resume(file.filename or "", file.file.read(MAX_FILE_BYTES + 1))
    except ResumeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/role")
def prepare_role(req: RoleRequest, interviewer: CurrentInterviewer) -> CustomRole:
    return _llm_call(interviewer.prepare_role, req)


@app.post("/api/interview/turn")
def next_turn(req: InterviewRequest, interviewer: CurrentInterviewer) -> InterviewerTurn:
    if req.transcript and req.transcript[-1].speaker != "candidate":
        raise HTTPException(status_code=422, detail="Answer the last question first.")
    return _llm_call(interviewer.next_turn, req.setup, req.transcript)


@app.post("/api/interview/report")
def report(req: InterviewRequest, interviewer: CurrentInterviewer) -> HiringReport:
    if len(req.transcript) < 2:
        raise HTTPException(status_code=422, detail="Answer at least one question to get a report.")
    return _llm_call(interviewer.report, req.setup, req.transcript)


@app.get("/api/coding/problems")
def coding_problems() -> list[dict]:
    """Everything the page needs to run a problem in the browser. Hints stay on the server."""
    return [
        {
            "id": key,
            "title": problem.title,
            "difficulty": problem.difficulty,
            "topic": problem.topic,
            "statement": problem.statement,
            "function": problem.function,
            "starter": f"{problem.signature}\n    # Write your solution here\n    pass\n",
            "examples": problem.examples,
            "tests": [{"args": args, "expected": expected} for args, expected in problem.tests],
        }
        for key, problem in PROBLEMS.items()
    ]


@app.post("/api/coding/coach")
def coach(req: CoachRequest, interviewer: CurrentInterviewer) -> CoachReply:
    return _llm_call(interviewer.coach, req)
