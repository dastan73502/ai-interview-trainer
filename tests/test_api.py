QUESTION = {"id": "abc", "topic": "Deep learning", "difficulty": "middle", "text": "Explain backprop."}


def test_index_serves_ui(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "AI/ML Interview Trainer" in res.text


def test_topics(client):
    res = client.get("/api/topics")
    assert res.status_code == 200
    assert "Deep learning" in res.json()


def test_health_reports_mode(client, offline_client):
    assert offline_client.get("/api/health").json()["mode"] == "offline"


def test_generate_questions(client, fake_trainer):
    res = client.post("/api/questions", json={"topic": "Deep learning", "difficulty": "senior", "count": 2})
    assert res.status_code == 200
    questions = res.json()["questions"]
    assert [q["text"] for q in questions] == ["Deep learning question 1", "Deep learning question 2"]
    assert all(q["difficulty"] == "senior" and len(q["id"]) == 8 for q in questions)
    assert fake_trainer.calls[0][0] == "generate"


def test_generate_questions_validates_count(client):
    res = client.post("/api/questions", json={"topic": "Deep learning", "count": 50})
    assert res.status_code == 422


def test_evaluate_answer(client):
    res = client.post("/api/evaluate", json={"question": QUESTION, "answer": "Gradients flow backwards..."})
    assert res.status_code == 200
    body = res.json()
    assert body["evaluation"]["score"] == 9
    assert body["question"]["id"] == "abc"


def test_evaluate_rejects_empty_answer(client):
    res = client.post("/api/evaluate", json={"question": QUESTION, "answer": ""})
    assert res.status_code == 422


def test_llm_error_becomes_502(client, fake_trainer):
    from app.llm import LLMError

    def boom(*_):
        raise LLMError("no result")

    fake_trainer.evaluate = boom
    res = client.post("/api/evaluate", json={"question": QUESTION, "answer": "x"})
    assert res.status_code == 502


def test_full_session_report(client):
    graded = [
        client.post("/api/evaluate", json={"question": QUESTION, "answer": a}).json()
        for a in ["gradient descent", "no idea"]
    ]
    res = client.post("/api/report", json={"answers": graded})
    assert res.status_code == 200
    report = res.json()
    assert report["overall_score"] == 6.0
    assert report["weak_spots"] == []
    assert report["recurring_gaps"] == ["Missing key concept"]


def test_offline_mode_works_end_to_end(offline_client):
    qs = offline_client.post("/api/questions", json={"topic": "Unknown topic", "count": 4}).json()["questions"]
    assert len(qs) == 4
    res = offline_client.post("/api/evaluate", json={"question": qs[0], "answer": "word " * 120})
    assert res.json()["evaluation"]["score"] == 8
