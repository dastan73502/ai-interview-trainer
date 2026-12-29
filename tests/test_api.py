import pytest

from app.interviewer import LLMError
from app.main import app, get_interviewer

SETUP = {"role": "qa_game_tester", "level": "intern", "format": "mixed"}


def test_pages_and_options(client):
    assert "Interview Trainer" in client.get("/").text
    for name in ["app.js", "style.css", "logo.svg"]:
        assert client.get(f"/static/{name}").status_code == 200
    options = client.get("/api/options").json()
    assert [sum(r["group"] == g for r in options["roles"]) for g in ("it", "other")] == [8, 6]
    design = options["formats"][-1]
    assert design["it"]["name"] == "System design" and design["other"]["name"] == "Planning case"
    assert [level["it"]["name"] for level in options["levels"]] == ["Intern", "Junior", "Middle", "Senior", "Lead"]
    assert [level["other"]["name"] for level in options["levels"]][:3] == ["Trainee", "Assistant", "Specialist"]
    assert [(item["id"], item["minutes"]) for item in options["lengths"]] == [("short", 10), ("standard", 20), ("long", 30)]
    assert [item["id"] for item in options["languages"]] == ["en", "ru", "pl", "kk"]
    assert [item["id"] for item in options["styles"]] == ["friendly", "neutral", "strict"]
    assert client.get("/api/health").json()["mode"] == "demo"


def test_whole_interview(client):
    transcript = []
    while True:
        turn = client.post("/api/interview/turn", json={"setup": SETUP, "transcript": transcript}).json()
        if turn["finished"]:
            break
        transcript += [
            {"speaker": "interviewer", "text": turn["message"], "kind": turn["kind"]},
            {"speaker": "candidate", "text": "Because it depends.", "kind": "answer"},
        ]
    res = client.post("/api/interview/report", json={"setup": SETUP, "transcript": transcript})
    assert res.status_code == 200
    assert res.json()["practice_plan"]


QUESTION = {"speaker": "interviewer", "text": "Why?"}


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("turn", {"setup": SETUP | {"role": "astronaut"}}),
        ("turn", {"setup": SETUP | {"level": "wizard"}}),
        ("turn", {"setup": SETUP, "transcript": [QUESTION]}),
        ("turn", {"setup": SETUP, "transcript": [QUESTION, QUESTION]}),
        ("report", {"setup": SETUP, "transcript": []}),
    ],
)
def test_bad_requests_are_rejected(client, path, body):
    assert client.post(f"/api/interview/{path}", json=body).status_code == 422


def test_resume_upload(client):
    ok = client.post("/api/resume", files={"file": ("cv.txt", b"Python, 2 years")})
    assert ok.json() == {"text": "Python, 2 years", "truncated": False}
    bad = client.post("/api/resume", files={"file": ("cv.png", b"x")})
    assert bad.status_code == 422 and "PDF" in bad.json()["detail"]


def test_llm_error_becomes_502(client):
    class Broken:
        def next_turn(self, *_):
            raise LLMError("no result")

    app.dependency_overrides[get_interviewer] = Broken
    assert client.post("/api/interview/turn", json={"setup": SETUP}).status_code == 502


def test_own_role_needs_a_key_and_a_description(client):
    response = client.post("/api/role", json={"title": "Barista"})
    assert response.status_code == 422 and "API key" in response.json()["detail"]
    assert client.post("/api/role", json={"title": " ", "posting": " "}).status_code == 422
    setup = {"role": "custom"}
    assert client.post("/api/interview/turn", json={"setup": setup, "transcript": []}).status_code == 422
