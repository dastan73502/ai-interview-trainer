"""FastAPI app: question generation, answer grading and weak-spot reports."""

import uuid
from functools import lru_cache
from pathlib import Path
from typing import Annotated

import anthropic
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.analytics import build_report
from app.llm import LLMError, OfflineTrainer, TrainerLLM, default_trainer
from app.models import (
    AnswerRequest,
    GradedAnswer,
    Question,
    QuestionList,
    QuestionRequest,
    Report,
    ReportRequest,
)
from app.question_bank import TOPICS

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="AI/ML Interview Trainer", version="0.1.0")


@lru_cache
def get_trainer() -> TrainerLLM:
    return default_trainer()


Trainer = Annotated[TrainerLLM, Depends(get_trainer)]


def _llm_call(fn, *args):
    try:
        return fn(*args)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except anthropic.APIStatusError as exc:
        raise HTTPException(status_code=502, detail=f"LLM API error ({exc.status_code})") from exc
    except anthropic.APIConnectionError as exc:
        raise HTTPException(status_code=503, detail="Could not reach the LLM API") from exc


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health(trainer: Trainer) -> dict:
    mode = "offline" if isinstance(trainer, OfflineTrainer) else "claude"
    return {"status": "ok", "mode": mode}


@app.get("/api/topics")
def topics() -> list[str]:
    return TOPICS


@app.post("/api/questions")
def generate_questions(req: QuestionRequest, trainer: Trainer) -> QuestionList:
    texts = _llm_call(trainer.generate_questions, req.topic, req.difficulty, req.count)
    return QuestionList(
        questions=[
            Question(id=uuid.uuid4().hex[:8], topic=req.topic, difficulty=req.difficulty, text=t)
            for t in texts
        ]
    )


@app.post("/api/evaluate")
def evaluate_answer(req: AnswerRequest, trainer: Trainer) -> GradedAnswer:
    evaluation = _llm_call(trainer.evaluate, req.question.text, req.answer, req.question.difficulty)
    return GradedAnswer(question=req.question, answer=req.answer, evaluation=evaluation)


@app.post("/api/report")
def report(req: ReportRequest) -> Report:
    return build_report(req.answers)
