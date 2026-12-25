"""Choose the questions for one interview. The same setup always gives the same plan, so the server stays stateless."""

from random import Random

from app import question_bank as bank
from app.catalog import PLANS, stage_counts
from app.models import Setup

BASIC_LEVELS = ("intern", "junior")
HARD_LEVELS = ("senior", "lead")
BEHAVIORAL_STAGES = ("Experience", "Teamwork", "Hard situations", "Behavioral")


def _for_level(setup: Setup, basic: list[str], hard: list[str]) -> list[str]:
    if setup.level in BASIC_LEVELS:
        return basic
    return hard if setup.level in HARD_LEVELS else basic + hard


def _pool(setup: Setup, stage: str, case: str) -> tuple[list[str], list[str]]:
    """Questions that must open the stage, and the ones to draw from."""
    role = bank.ROLE_QUESTIONS[setup.role]
    leadership = bank.LEADERSHIP_QUESTIONS if setup.level in HARD_LEVELS else []
    return {
        "Intro": ([], bank.INTRO_QUESTIONS),
        "Fundamentals": ([], _for_level(setup, role.basic_fundamentals, role.hard_fundamentals)),
        "Deep dive": ([], _for_level(setup, role.basic_deep_dive, role.hard_deep_dive)),
        "Case": ([f"Here is a bigger one: how would you approach {case}?"], bank.CASE_QUESTIONS),
        "Experience": ([], bank.EXPERIENCE_QUESTIONS),
        "Teamwork": ([], bank.TEAMWORK_QUESTIONS + leadership),
        "Hard situations": ([], bank.HARD_SITUATION_QUESTIONS),
        "Behavioral": (
            [],
            bank.EXPERIENCE_QUESTIONS + bank.TEAMWORK_QUESTIONS + bank.HARD_SITUATION_QUESTIONS + leadership,
        ),
        "Requirements": (
            [f"Let's design {case}. What would you ask me before you start?"],
            bank.REQUIREMENT_QUESTIONS,
        ),
        "Architecture": ([], bank.ARCHITECTURE_QUESTIONS),
        "Trade-offs": ([], bank.TRADE_OFF_QUESTIONS),
        "Wrap-up": ([], bank.WRAP_UP_QUESTIONS),
    }[stage]


def question_plan(setup: Setup, extra: int = 0) -> list[list[str]]:
    """Questions for every stage, plus `extra` spare ones. Recently asked questions come last."""
    rng = Random(setup.seed)

    def fresh_first(items: list[str]) -> list[str]:
        shuffled = rng.sample(items, len(items))
        return sorted(shuffled, key=lambda item: any(item in asked for asked in setup.recent_questions))

    case = fresh_first(bank.ROLE_QUESTIONS[setup.role].cases)[0]
    plan = []
    for (stage, _), count in zip(PLANS[setup.format][1], stage_counts(setup.format, setup.length), strict=True):
        opening, pool = _pool(setup, stage, case)
        plan.append([*opening, *fresh_first(pool)][: count + extra])
    return plan


def pick(setup: Setup, turn: int, items: list[str]) -> str:
    """A phrase that varies between interviews and between turns."""
    return items[(setup.seed + turn) % len(items)]


def angle_for(setup: Setup, stage: str, turn: int) -> str | None:
    if stage in ("Intro", "Wrap-up"):
        return None
    angles = bank.BEHAVIORAL_ANGLES if stage in BEHAVIORAL_STAGES else bank.TECHNICAL_ANGLES
    order = Random(setup.seed).sample(angles, len(angles))
    return order[turn % len(order)]
