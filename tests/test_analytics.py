from app.analytics import build_report
from app.models import Difficulty, Evaluation, GradedAnswer, Question


def graded(topic: str, score: int, gaps: list[str] | None = None) -> GradedAnswer:
    return GradedAnswer(
        question=Question(id="q", topic=topic, difficulty=Difficulty.junior, text="?"),
        answer="a",
        evaluation=Evaluation(score=score, strengths=[], gaps=gaps or [], model_answer=""),
    )


def test_empty_report():
    report = build_report([])
    assert report.overall_score == 0
    assert report.topics == [] and report.weak_spots == []


def test_weak_spots_and_sorting():
    report = build_report(
        [graded("Deep learning", 9), graded("Statistics", 3), graded("Statistics", 5), graded("Deep learning", 7)]
    )
    assert report.overall_score == 6.0
    assert [t.topic for t in report.topics] == ["Statistics", "Deep learning"]
    assert report.topics[0].average_score == 4.0
    assert report.weak_spots == ["Statistics"]


def test_threshold_is_exclusive():
    report = build_report([graded("MLOps", 6)])
    assert report.weak_spots == []


def test_recurring_gaps_ranked_by_frequency():
    report = build_report(
        [
            graded("NLP", 4, ["attention", "tokenization"]),
            graded("NLP", 4, ["attention "]),
            graded("NLP", 4, ["  "]),
        ]
    )
    assert report.recurring_gaps == ["attention", "tokenization"]
