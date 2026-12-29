"""The video call: spoken prompts, the coding task and what the report sees."""

import pytest

from app.coach import CALL_RULES as COACH_CALL_RULES
from app.interviewer import CALL_RULES, DemoInterviewer, build_context, finalize_report, finalize_turn
from app.models import (
    CallCoachDraft,
    CallDraft,
    CoachRequest,
    CodingWork,
    InterviewerDraft,
    KeyMoment,
    Setup,
    Turn,
)
from app.planner import coding_at, problem_for
from app.problems import PROBLEMS
from tests.test_interviewer import claude_returning, report_draft, transcript

CALL = Setup(role="ml_engineer", level="junior", format="mixed", mode="call", coding=True, seed=5)
LONG = "I would start with a simple baseline, measure it on held out data and compare every change against it " * 2


def with_coding(before: int, **work) -> list[Turn]:
    values = {"problem_id": problem_for(CALL), "code": "def f(): pass", "passed": 3, "total": 7, "runs": 2} | work
    turns = transcript(before + 1, LONG)
    turns[-1] = Turn(speaker="candidate", text="I finished the task.", kind="answer", coding=CodingWork(**values))
    return turns


@pytest.mark.parametrize("length", ["short", "standard", "long"])
@pytest.mark.parametrize("fmt", ["technical", "mixed"])
def test_the_task_comes_once_and_uses_one_question(length, fmt):
    setup = CALL.model_copy(update={"length": length, "format": fmt})
    demo, turns, starts = DemoInterviewer(), [], []
    while True:
        turn = demo.next_turn(setup, turns)
        if turn.finished:
            break
        turns.append(Turn(speaker="interviewer", text=turn.message, kind=turn.kind))
        coding = None
        if turn.problem_id:
            starts.append(len(turns) // 2)
            coding = CodingWork(problem_id=turn.problem_id, code="")
        turns.append(Turn(speaker="candidate", text=LONG, kind="answer", coding=coding))
    assert starts == [coding_at(setup)]
    assert len(turns) // 2 == {"short": 5, "standard": 9, "long": 12}[length]


@pytest.mark.parametrize(
    "change",
    [{"mode": "chat"}, {"coding": False}, {"format": "behavioral"}, {"role": "product_manager"}, {"role": "accountant"}],
)
def test_other_interviews_have_no_task(change):
    assert coding_at(CALL.model_copy(update=change)) is None


def test_problem_fits_the_level_and_avoids_recent_ones():
    easy = [key for key, problem in PROBLEMS.items() if problem.difficulty == "Easy"]
    assert problem_for(CALL) in easy
    assert problem_for(CALL.model_copy(update={"recent_problems": easy[1:]})) == easy[0]
    assert problem_for(CALL.model_copy(update={"recent_problems": easy})) in easy
    senior = CALL.model_copy(update={"level": "senior"})
    assert PROBLEMS[problem_for(senior)].difficulty in ("Medium", "Hard")


def test_a_rejected_answer_does_not_start_the_task():
    turns = transcript(coding_at(CALL), "asdasd")
    redirect = InterviewerDraft(message="Again?", kind="redirect", competencies=[], notes=[])
    assert finalize_turn(redirect, CALL, turns).problem_id is None


def test_the_task_itself_is_never_rejected():
    turns = with_coding(coding_at(CALL))
    redirect = InterviewerDraft(message="Next?", kind="redirect", competencies=[], notes=[])
    result = finalize_turn(redirect, CALL, turns)
    assert result.kind == "question" and result.problem_id is None


def test_claude_speaks_in_calls_and_introduces_the_task():
    claude, calls = claude_returning(CallDraft(message="Here is a task.", kind="question"))
    turn = claude.next_turn(CALL, transcript(coding_at(CALL)))
    assert turn.problem_id == problem_for(CALL)
    assert calls[0]["output_format"] is CallDraft and CALL_RULES in calls[0]["system"]
    assert PROBLEMS[turn.problem_id].statement in calls[0]["messages"][0]["content"]


def test_the_report_sees_the_code_and_may_quote_what_was_said_during_it():
    talk = [{"speaker": "candidate", "text": "I need a set for this"}, {"speaker": "interviewer", "text": "Why a set?"}]
    turns = with_coding(0, code="seen = set()", talk=talk)
    context = build_context(CALL, turns)
    assert "seen = set()" in context and '"passed": 3' in context
    moments = [
        KeyMoment(kind="strong", summary="s", quote=quote, better_answer="")
        for quote in ("i need a set for this", "Why a set?")
    ]
    report = finalize_report(report_draft(key_moments=moments), CALL, turns)
    assert [moment.quote for moment in report.key_moments] == ["i need a set for this", ""]


def coach_request(**change):
    ask = {"speaker": "candidate", "text": "so now I loop over the ids", "kind": "answer"}
    return CoachRequest(**({"problem_id": "win-streak", "code": "x", "messages": [ask], "call": True} | change))


def test_alex_can_stay_silent_while_the_candidate_thinks_aloud():
    claude, calls = claude_returning(CallCoachDraft(should_reply=False, message="Sure."))
    assert claude.coach(coach_request()).message == ""
    assert COACH_CALL_RULES in calls[0]["messages"][0]["content"]
    assert claude.coach(coach_request(after_run=True)).message == "Sure."


def test_demo_coach_answers_only_questions_in_a_call(client):
    body = coach_request().model_dump(mode="json")
    assert client.post("/api/coding/coach", json=body).json()["message"] == ""
    body["messages"][0]["text"] = "can you give me a hint"
    assert client.post("/api/coding/coach", json=body).json()["message"] == PROBLEMS["win-streak"].hints[0]


def test_unknown_problem_in_a_turn_is_rejected(client):
    turns = [turn.model_dump(mode="json") for turn in with_coding(0)]
    body = {"setup": CALL.model_dump(mode="json"), "transcript": turns}
    assert client.post("/api/interview/turn", json=body).status_code == 200
    turns[-1]["coding"]["problem_id"] = "nope"
    assert client.post("/api/interview/turn", json=body).status_code == 422
