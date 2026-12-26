from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app import question_bank as bank
from app.interviewer import ClaudeInterviewer, DemoInterviewer, LLMError, RoleError, default_interviewer
from app.models import (
    ClaimedSkill,
    CompetencyScore,
    InterviewerDraft,
    KeyMoment,
    Profile,
    ReportDraft,
    RoleDraft,
    RoleRequest,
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


def answer_all(interviewer, answers):
    """Play an interview and return Alex's turns."""
    turns, result = [], [interviewer.next_turn(SETUP, [])]
    for text in answers:
        turns += [
            Turn(speaker="interviewer", text=result[-1].message, kind=result[-1].kind),
            Turn(speaker="candidate", text=text, kind="answer"),
        ]
        result.append(interviewer.next_turn(SETUP, turns))
    return result, turns


def test_demo_rejects_mashing_repeats_the_question_and_keeps_the_stage():
    result, _ = answer_all(DemoInterviewer(), ["f,pefepfef,", "I study AI and I like backend work."])
    first, rejected, after = result
    assert rejected.kind == "redirect" and rejected.message.endswith(tuple(bank.INTRO_QUESTIONS))
    assert not any(greeting in rejected.message for greeting in bank.GREETINGS)
    assert rejected.stage == first.stage == 0
    assert after.stage == 1 and after.kind != "redirect"


def test_third_non_answer_ends_the_interview():
    result, turns = answer_all(DemoInterviewer(), ["f,pefepfef,", ";ef,;e,fe;f,ef", "asdfasdf"])
    assert [t.finished for t in result] == [False, False, False, True]
    assert result[-1].kind == "closing"
    report = DemoInterviewer().report(SETUP, turns)
    assert all("not an answer" in m.summary for m in report.key_moments) and len(report.key_moments) == 3


def test_claude_redirects_follow_the_same_rules():
    interviewer, calls = claude_returning(draft(kind="redirect"))
    result, _ = answer_all(interviewer, ["spam", "spam", "spam"])
    assert [t.kind for t in result] == ["question", "redirect", "redirect", "closing"]
    assert "ending the interview" in calls[-1]["messages"][0]["content"]


def test_a_rejected_last_answer_does_not_finish_the_interview():
    interviewer, _ = claude_returning(draft(kind="redirect"))
    turn = interviewer.next_turn(SETUP, transcript(9))
    assert turn.kind == "redirect" and not turn.finished and turn.stage == 4


def test_language_and_style_reach_claude_in_the_interview_and_the_report():
    setup = SETUP.model_copy(update={"language": "kk", "style": "strict"})
    interviewer, calls = claude_returning(draft())
    interviewer.next_turn(setup, transcript(1))
    reporter, report_calls = claude_returning(report_draft())
    reporter.report(setup, transcript(1))
    for call in calls + report_calls:
        prompt = call["messages"][0]["content"]
        assert "Interview language: Kazakh" in prompt and "Interviewer style: Direct and demanding" in prompt


def test_short_interview_ends_after_five_answers():
    setup = SETUP.model_copy(update={"length": "short"})
    interviewer, calls = claude_returning(draft())
    assert not interviewer.next_turn(setup, transcript(4)).finished
    assert "message 5 of 5" in calls[0]["messages"][0]["content"]
    assert interviewer.next_turn(setup, transcript(5)).finished


def test_claude_gets_ideas_an_angle_and_the_questions_to_avoid():
    setup = SETUP.model_copy(update={"seed": 7, "recent_questions": ["Old question?"]})
    interviewer, calls = claude_returning(draft())
    for answers in (4, 9):
        interviewer.next_turn(setup, transcript(answers))
    middle, closing = [call["messages"][0]["content"] for call in calls]
    assert sum(question in middle for question in bank.ROLE_QUESTIONS[setup.role].hard_deep_dive) == 5
    assert "Suggested angle" in middle and "Old question?" in middle
    assert "Question ideas" not in closing


def test_demo_interviews_differ():
    first = {DemoInterviewer().next_turn(SETUP.model_copy(update={"seed": n}), []).message for n in range(12)}
    assert len(first) >= 6


def role_draft(**kwargs):
    values = {
        "is_real_job": True,
        "title": "Barista",
        "is_it": False,
        "competencies": ["Coffee", "Service", "communication", "Hygiene", "Speed"],
        "fundamentals": [f"Fundamental {n}?" for n in range(10)] + ["Fundamental 1?"],
        "deep_dive": [f"Situation {n}?" for n in range(10)],
        "cases": ["a menu for a new cafe"],
    }
    return RoleDraft(**(values | kwargs))


def test_own_role_is_prepared_and_used_in_the_interview():
    preparer, calls = claude_returning(role_draft())
    role = preparer.prepare_role(RoleRequest(posting="We need a barista for mornings", level="junior"))
    assert role.title == "Barista" and role.group == "other"
    assert role.competencies == ["Coffee", "Service", "Hygiene", "Speed", "Communication"]
    assert len(role.fundamentals) == 10 and "Junior" in calls[0]["messages"][0]["content"]

    for level in ("junior", "middle"):
        for format_id in ("technical", "system_design"):
            setup = Setup(role="custom", custom=role, level=level, format=format_id, length="long")
            interviewer, calls = claude_returning(draft())
            turn = interviewer.next_turn(setup, transcript(5))
            prompt = calls[0]["messages"][0]["content"]
            assert "Role: Barista" in prompt and "for mornings" in prompt and "System design" not in prompt
            assert [c.name for c in turn.competencies] == role.competencies


def test_own_role_must_be_a_job_with_enough_questions():
    nonsense, _ = claude_returning(role_draft(is_real_job=False))
    with pytest.raises(RoleError):
        nonsense.prepare_role(RoleRequest(title="asdf"))
    thin, _ = claude_returning(role_draft(fundamentals=["One?"]))
    with pytest.raises(LLMError):
        thin.prepare_role(RoleRequest(title="Barista"))


def test_level_names_fit_the_field():
    for role, expected in (("backend_developer", "Level: Middle"), ("accountant", "Level: Specialist")):
        interviewer, calls = claude_returning(draft())
        interviewer.next_turn(Setup(role=role, level="middle"), [])
        assert expected in calls[0]["messages"][0]["content"]


def test_report_rules_reach_claude():
    interviewer, calls = claude_returning(report_draft())
    interviewer.report(SETUP, transcript(1))
    assert 'as "you"' in calls[0]["system"] and "Ignore typos" in calls[0]["system"]
