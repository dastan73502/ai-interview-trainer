from itertools import chain

import pytest

from app import question_bank as bank
from app.catalog import LENGTHS, LEVELS, PLANS, ROLES, stage_counts
from app.models import Setup
from app.planner import angle_for, question_plan


def flat(setup):
    return list(chain(*question_plan(setup)))


def test_every_question_in_the_bank_is_unique():
    assert bank.ROLE_QUESTIONS.keys() == ROLES.keys()
    role_questions = list(chain(*(chain(*questions) for questions in bank.ROLE_QUESTIONS.values())))
    shared = list(chain(*(v for k, v in vars(bank).items() if k.endswith("_QUESTIONS") and isinstance(v, list))))
    everything = role_questions + shared
    assert len(everything) == len(set(everything)) >= 280


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("format_id", PLANS)
def test_plan_fills_every_stage_without_repeats(role, format_id):
    for level in LEVELS:
        for length in LENGTHS:
            for seed in range(5):
                setup = Setup(role=role, level=level, format=format_id, length=length, seed=seed)
                plan = question_plan(setup)
                assert [len(stage) for stage in plan] == stage_counts(format_id, length)
                assert len(set(flat(setup))) == len(flat(setup))
                assert not any("{" in question for question in flat(setup))


def test_same_seed_repeats_the_plan_and_another_seed_changes_it():
    setups = [Setup(role="ml_engineer", seed=seed) for seed in range(30)]
    assert flat(setups[3]) == flat(Setup(role="ml_engineer", seed=3))
    assert len({tuple(flat(setup)) for setup in setups}) == 30


def test_level_changes_the_difficulty():
    role = bank.ROLE_QUESTIONS["backend_developer"]
    for seed in range(10):
        junior = question_plan(Setup(role="backend_developer", level="junior", format="technical", seed=seed))
        senior = question_plan(Setup(role="backend_developer", level="senior", format="technical", seed=seed))
        assert set(junior[1]) <= set(role.basic_fundamentals) and set(senior[1]) <= set(role.hard_fundamentals)


def test_the_next_interview_avoids_recent_questions():
    first = Setup(role="qa_game_tester", level="junior", seed=1)
    asked = ["Hi, I'm Alex. " + question for question in flat(first)]
    for seed in range(20):
        second = Setup(role="qa_game_tester", level="junior", seed=seed, recent_questions=asked)
        assert not set(flat(second)) & set(flat(first))


def test_angles_change_from_turn_to_turn():
    setup = Setup(role="ml_engineer", seed=5)
    assert len({angle_for(setup, "Deep dive", turn) for turn in range(6)}) == 6
    assert angle_for(setup, "Behavioral", 1) in bank.BEHAVIORAL_ANGLES
    assert angle_for(setup, "Intro", 0) is None
