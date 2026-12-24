from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.interviewer import ClaudeInterviewer, DemoInterviewer, LLMError, default_interviewer
from app.models import (
    ClaimedSkill,
    CompetencyScore,
    InterviewerDraft,
    KeyMoment,
    Profile,
    ReportDraft,
    ScorecardItem,
    Setup,
    Turn,
)

SETUP = Setup(role="backend_developer", level="senior", format="technical", profile=Profile(skills=["Kafka"]))


def transcript(answers: int, text: str = "I would add an index and measure it") -> list[Turn]:
    turns = []
    for _ in range(answers):
        turns += [Turn(speaker="interviewer", text="Why?"), Turn(speaker="candidate", text=text, kind="answer")]
    return turns


def claude_returning(result, stop_reason="end_turn"):
    calls = []

    def parse(**kwargs):
        calls.append(kwargs)
        if isinstance(result, Exception):
            raise result
        return SimpleNamespace(parsed_output=result, stop_reason=stop_reason)

    client = SimpleNamespace(messages=SimpleNamespace(parse=parse))
    return ClaudeInterviewer(client=client, model="test-model"), calls


def draft(kind="question", **kwargs):
    values = {"message": "Next?", "competencies": [], "notes": ["a", "b", "c", "d"]} | kwargs
    return InterviewerDraft(kind=kind, **values)


def report_draft(**kwargs):
    values = {
        "verdict": "hire",
        "summary": "Good.",
        "scorecard": [],
        "key_moments": [],
        "claimed_skills": [],
        "practice_plan": [],
    }
    return ReportDraft(**(values | kwargs))


def test_prompt_contains_setup_profile_and_stage():
    interviewer, calls = claude_returning(draft())
    turn = interviewer.next_turn(SETUP, transcript(4))
    prompt = calls[0]["messages"][0]["content"]
    for expected in ["Backend Developer", "Senior", "Kafka", "add an index", "Current stage: Deep dive"]:
        assert expected in prompt
    assert turn.stage == 2 and not turn.finished and len(turn.notes) == 3


def test_scores_are_limited_to_role_competencies_and_range():
    scores = [CompetencyScore(name="Databases", score=14), CompetencyScore(name="Juggling", score=9)]
    interviewer, _ = claude_returning(draft(competencies=scores))
    result = {c.name: c.score for c in interviewer.next_turn(SETUP, transcript(1)).competencies}
    assert result["Databases"] == 10
    assert result["API design"] is None
    assert "Juggling" not in result


def test_plan_decides_when_the_interview_ends():
    early, _ = claude_returning(draft(kind="closing"))
    assert early.next_turn(SETUP, transcript(2)).kind == "question"
    late, _ = claude_returning(draft(kind="question"))
    last = late.next_turn(SETUP, transcript(9))
    assert last.finished and last.kind == "closing"


def test_report_drops_invented_quotes_and_computes_overall():
    def moment(quote):
        return KeyMoment(kind="strong", summary="s", quote=quote, better_answer="")

    interviewer, _ = claude_returning(
        report_draft(
            scorecard=[
                ScorecardItem(name="Databases", score=8, comment="c"),
                ScorecardItem(name="Reliability", score=5, comment="c"),
            ],
            key_moments=[moment("“add an  INDEX”"), moment("I invented Kafka")],
        )
    )
    report = interviewer.report(SETUP, transcript(1))
    assert [m.quote for m in report.key_moments] == ["add an  INDEX", ""]
    assert report.overall_score == 6.5
    assert len(report.scorecard) == 5


def test_no_claimed_skills_without_a_profile():
    skill = ClaimedSkill(skill="Go", status="confirmed", evidence="e")
    interviewer, _ = claude_returning(report_draft(claimed_skills=[skill]))
    assert interviewer.report(Setup(role="backend_developer"), transcript(1)).claimed_skills == []


def test_unusable_results_raise():
    refused, _ = claude_returning(None, stop_reason="refusal")
    with pytest.raises(LLMError):
        refused.next_turn(SETUP, [])
    with pytest.raises(ValidationError) as bad_json:
        InterviewerDraft.model_validate_json("{")
    cut_off, _ = claude_returning(bad_json.value)
    with pytest.raises(LLMError):
        cut_off.next_turn(SETUP, [])


def test_demo_follows_up_once_on_a_short_answer_and_uses_the_profile():
    demo = DemoInterviewer()
    turns, kinds, messages = [], [], []
    while True:
        turn = demo.next_turn(SETUP, turns)
        kinds.append(turn.kind)
        messages.append(turn.message)
        if turn.finished:
            break
        turns += [
            Turn(speaker="interviewer", text=turn.message, kind=turn.kind),
            Turn(speaker="candidate", text="Short.", kind="answer"),
        ]
    assert kinds[:4] == ["question", "follow_up", "question", "follow_up"]
    assert kinds[-1] == "closing" and len(kinds) == 10
    assert "Kafka" in messages[2]


def test_demo_report_never_invents_scores():
    report = DemoInterviewer().report(SETUP, transcript(3))
    assert report.verdict == "not_assessed" and report.overall_score is None
    assert all(item.score is None for item in report.scorecard)
    assert report.claimed_skills[0].status == "not_tested"


def test_demo_mode_without_a_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    assert isinstance(default_interviewer(), DemoInterviewer)
