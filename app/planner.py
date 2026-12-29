"""Choose the questions for one interview. The same setup always gives the same plan, so the server stays stateless."""

from random import Random

from app import question_bank as bank
from app.catalog import CODING_FORMATS, CODING_STAGE, PLANS, ROLES, Role, can_code, stage_counts
from app.models import Setup
from app.problems import PROBLEMS

BASIC_LEVELS = ("intern", "junior")
HARD_LEVELS = ("senior", "lead")
BEHAVIORAL_STAGES = ("Experience", "Teamwork", "Hard situations", "Behavioral")


def role_for(setup: Setup) -> Role:
    if setup.role in ROLES:
        return ROLES[setup.role]
    custom = setup.custom
    return Role(custom.title, "described by the candidate", custom.competencies, custom.group)


def _role_questions(setup: Setup) -> bank.RoleQuestions:
    if setup.role in ROLES:
        return bank.ROLE_QUESTIONS[setup.role]
    custom = setup.custom  # already written for the chosen level
    return bank.RoleQuestions(
        custom.fundamentals, custom.fundamentals, custom.deep_dive, custom.deep_dive, custom.cases
    )


def _for_level(setup: Setup, basic: list[str], hard: list[str]) -> list[str]:
    if setup.level in BASIC_LEVELS:
        return basic
    return hard if setup.level in HARD_LEVELS else list(dict.fromkeys(basic + hard))


def _pool(setup: Setup, stage: str, case: str) -> tuple[list[str], list[str]]:
    """Questions that must open the stage, and the ones to draw from."""
    role = _role_questions(setup)
    design = "design" if role_for(setup).group == "it" else "work on"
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
            [f"Let's {design} {case}. What would you ask me before you start?"],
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

    case = fresh_first(_role_questions(setup).cases)[0]
    plan = []
    for (stage, _), count in zip(PLANS[setup.format][1], stage_counts(setup.format, setup.length), strict=True):
        opening, pool = _pool(setup, stage, case)
        plan.append([*opening, *fresh_first(pool)][: count + extra])
    return plan


def coding_at(setup: Setup) -> int | None:
    """How many answers come before the coding task, or None if this interview has no such task."""
    if not (setup.coding and setup.mode == "call" and setup.format in CODING_FORMATS):
        return None
    if not can_code(setup.role, role_for(setup).group):
        return None
    before = 0
    for (stage, _), count in zip(PLANS[setup.format][1], stage_counts(setup.format, setup.length), strict=True):
        before += count
        if stage == CODING_STAGE:
            return before - 1
    return None


def problem_for(setup: Setup) -> str:
    """A problem that fits the level, and a new one if any is left."""
    wanted = ("Easy",) if setup.level in BASIC_LEVELS else ("Medium",)
    if setup.level in HARD_LEVELS:
        wanted = ("Medium", "Hard")
    ids = [key for key, problem in PROBLEMS.items() if problem.difficulty in wanted]
    fresh = [key for key in ids if key not in setup.recent_problems]
    return Random(setup.seed).choice(fresh or ids)


def pick(setup: Setup, turn: int, items: list[str]) -> str:
    """A phrase that varies between interviews and between turns."""
    return items[(setup.seed + turn) % len(items)]


def angle_for(setup: Setup, stage: str, turn: int) -> str | None:
    if stage in ("Intro", "Wrap-up"):
        return None
    angles = bank.BEHAVIORAL_ANGLES if stage in BEHAVIORAL_STAGES else bank.TECHNICAL_ANGLES
    order = Random(setup.seed).sample(angles, len(angles))
    return order[turn % len(order)]
