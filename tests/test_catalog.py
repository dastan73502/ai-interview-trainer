import pytest

from app.catalog import LENGTHS, PLANS, ROLES, demo_questions, stage_at, total_answers


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("format_id", PLANS)
@pytest.mark.parametrize("length", LENGTHS)
def test_demo_has_one_distinct_question_per_slot(role, format_id, length):
    questions = demo_questions(role, format_id, length)
    assert len(questions) == total_answers(format_id, length)
    assert len(set(questions)) == len(questions)
    assert not any("{" in q for q in questions)


def test_stages_advance_with_answers():
    assert [stage_at("technical", n) for n in range(10)] == [0, 1, 1, 1, 2, 2, 2, 3, 4, 4]


@pytest.mark.parametrize("format_id", PLANS)
def test_length_sets_the_number_of_answers_in_every_format(format_id):
    assert [total_answers(format_id, length) for length in ("short", "standard", "long")] == [5, 9, 12]
    assert [stage_at(format_id, n, "short") for n in range(6)] == [0, 1, 2, 3, 4, 4]
    assert stage_at(format_id, 10, "long") == 3 and stage_at(format_id, 11, "long") == 4
