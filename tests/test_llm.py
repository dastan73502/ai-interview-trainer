from types import SimpleNamespace

import pytest

from app.llm import ClaudeTrainer, LLMError, OfflineTrainer, default_trainer
from app.models import Difficulty, Evaluation, GeneratedQuestions


class StubMessages:
    def __init__(self, parsed, stop_reason="end_turn"):
        self.parsed, self.stop_reason, self.kwargs = parsed, stop_reason, None

    def parse(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(parsed_output=self.parsed, stop_reason=self.stop_reason)


def trainer_with(parsed, stop_reason="end_turn"):
    messages = StubMessages(parsed, stop_reason)
    return ClaudeTrainer(client=SimpleNamespace(messages=messages), model="test-model"), messages


def test_generate_questions_trims_and_limits():
    trainer, messages = trainer_with(GeneratedQuestions(questions=[" Q1 ", "", "Q2", "Q3"]))
    assert trainer.generate_questions("NLP", Difficulty.junior, 2) == ["Q1", "Q2"]
    assert messages.kwargs["model"] == "test-model"
    assert messages.kwargs["output_format"] is GeneratedQuestions
    assert "<topic>NLP</topic>" in messages.kwargs["messages"][0]["content"]


def test_evaluate_wraps_answer_as_data():
    ev = Evaluation(score=7, strengths=["a"], gaps=["b"], model_answer="m")
    trainer, messages = trainer_with(ev)
    assert trainer.evaluate("What is X?", "X is Y", Difficulty.senior) == ev
    prompt = messages.kwargs["messages"][0]["content"]
    assert "<candidate_answer>\nX is Y\n</candidate_answer>" in prompt
    assert "senior" in prompt


def test_refusal_raises():
    trainer, _ = trainer_with(None, stop_reason="refusal")
    with pytest.raises(LLMError):
        trainer.evaluate("q", "a", Difficulty.junior)


def test_default_trainer_offline_without_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    assert isinstance(default_trainer(), OfflineTrainer)
