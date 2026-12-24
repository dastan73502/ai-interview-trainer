import pytest

from app.catalog import PLANS, ROLES, demo_questions, stage_at, total_answers


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("format_id", PLANS)
def test_demo_has_one_distinct_question_per_slot(role, format_id):
    questions = demo_questions(role, format_id)
    assert len(questions) == total_answers(format_id)
    assert len(set(questions)) == len(questions)
    assert not any("{" in q for q in questions)


def test_stages_advance_with_answers():
    assert [stage_at("technical", n) for n in range(10)] == [0, 1, 1, 1, 2, 2, 2, 3, 4, 4]
