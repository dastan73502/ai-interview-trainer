import copy
from types import SimpleNamespace

import pytest
import solutions

from app.coach import RUN_TASK, without_solution
from app.interviewer import ClaudeInterviewer
from app.models import CoachRequest
from app.problems import PROBLEMS

ASK = {"speaker": "candidate", "text": "Give me a hint", "kind": "answer"}


@pytest.mark.parametrize("problem_id", PROBLEMS)
def test_reference_solution_passes_and_arguments_are_json(problem_id, client):
    problem = PROBLEMS[problem_id]
    assert len(problem.tests) >= 6 and len(problem.hints) == 3
    for args, expected in problem.tests:
        assert getattr(solutions, problem.function)(*copy.deepcopy(args)) == expected
    sent = next(item for item in client.get("/api/coding/problems").json() if item["id"] == problem_id)
    assert [(test["args"], test["expected"]) for test in sent["tests"]] == problem.tests
    assert "hints" not in sent and sent["function"] in sent["starter"]


def test_problem_mix():
    levels = [problem.difficulty for problem in PROBLEMS.values()]
    assert [levels.count(name) for name in ("Easy", "Medium", "Hard")] == [6, 6, 3]


def test_demo_hints_get_more_direct_and_stop(client):
    messages, replies = [], []
    for _ in range(4):
        messages.append(ASK)
        body = {"problem_id": "win-streak", "code": "", "messages": messages}
        replies.append(client.post("/api/coding/coach", json=body).json()["message"])
        messages.append({"speaker": "interviewer", "text": replies[-1]})
    assert replies[:3] == PROBLEMS["win-streak"].hints and "all my hints" in replies[3]


def test_demo_talks_about_complexity_only_when_every_test_passed(client):
    body = {"problem_id": "win-streak", "code": "x", "messages": [ASK], "results": {"passed": 7, "total": 7}}
    assert "All tests pass" in client.post("/api/coding/coach", json=body).json()["message"]
    body["results"]["passed"] = 6
    assert "All tests pass" not in client.post("/api/coding/coach", json=body).json()["message"]


def test_demo_comment_after_a_run_names_the_failure_and_uses_no_hint(client):
    ran = {"speaker": "candidate", "text": "I ran the tests: 1 of 7 passed.", "kind": "answer"}
    results = {"passed": 1, "total": 7, "first_failure": "expected 3, got 5"}
    body = {"problem_id": "win-streak", "code": "x", "messages": [ran], "results": results, "after_run": True}
    comment = client.post("/api/coding/coach", json=body).json()["message"]
    assert "expected 3, got 5" in comment
    body |= {"after_run": False, "messages": [ran, {"speaker": "interviewer", "text": comment}, ASK]}
    assert client.post("/api/coding/coach", json=body).json()["message"] == PROBLEMS["win-streak"].hints[0]


@pytest.mark.parametrize("change", [{"problem_id": "nope"}, {"messages": []}, {"code": "x" * 10_001}])
def test_bad_coach_requests_are_rejected(client, change):
    body = {"problem_id": "win-streak", "code": "", "messages": [ASK]} | change
    assert client.post("/api/coding/coach", json=body).status_code == 422


def test_solutions_are_removed_from_replies():
    block = "Look:\n```python\nbest = 0\nfor r in results:\n    best += 1\nreturn best\n```\nOk?"
    assert without_solution(block, "win-streak") == "Look:\n(try to write this part yourself)\nOk?"
    assert without_solution("Try this:\ndef longest_streak(results):\n    return 3", "win-streak") == "Try this:"
    assert without_solution("What does `best` hold after 'L'?", "win-streak") == "What does `best` hold after 'L'?"


def test_claude_coach_sees_code_results_and_language():
    calls = []

    def parse(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(parsed_output=SimpleNamespace(message="What about 'L'?"), stop_reason="end_turn")

    coach = ClaudeInterviewer(client=SimpleNamespace(messages=SimpleNamespace(parse=parse)), model="test-model")
    request = CoachRequest(
        problem_id="win-streak",
        code="best = 0",
        results={"passed": 1, "total": 7, "first_failure": "expected 3, got 0"},
        messages=[ASK],
        language="ru",
    )
    assert coach.coach(request).message == "What about 'L'?"
    prompt = calls[0]["messages"][0]["content"]
    for expected in ("best = 0", "expected 3, got 0", "Russian", "Longest win streak"):
        assert expected in prompt
    assert RUN_TASK not in prompt
    coach.coach(request.model_copy(update={"after_run": True}))
    assert RUN_TASK in calls[1]["messages"][0]["content"]
