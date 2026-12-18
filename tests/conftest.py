import pytest
from fastapi.testclient import TestClient

from app.llm import OfflineTrainer
from app.main import app, get_trainer
from app.models import Difficulty, Evaluation


class FakeTrainer:
    """Deterministic stand-in for the LLM so tests never call the network."""

    def __init__(self):
        self.calls = []

    def generate_questions(self, topic: str, difficulty: Difficulty, count: int) -> list[str]:
        self.calls.append(("generate", topic, difficulty, count))
        return [f"{topic} question {i + 1}" for i in range(count)]

    def evaluate(self, question: str, answer: str, difficulty: Difficulty) -> Evaluation:
        self.calls.append(("evaluate", question, answer, difficulty))
        score = 9 if "gradient" in answer.lower() else 3
        return Evaluation(
            score=score,
            strengths=["Clear structure"],
            gaps=[] if score > 5 else ["Missing key concept"],
            model_answer="An ideal answer.",
        )


@pytest.fixture
def fake_trainer():
    return FakeTrainer()


@pytest.fixture
def client(fake_trainer):
    app.dependency_overrides[get_trainer] = lambda: fake_trainer
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def offline_client():
    app.dependency_overrides[get_trainer] = OfflineTrainer
    yield TestClient(app)
    app.dependency_overrides.clear()
