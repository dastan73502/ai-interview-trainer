"""Roles, levels and interview plans."""

from typing import NamedTuple


class Role(NamedTuple):
    name: str
    blurb: str
    competencies: list[str]
    group: str = "it"  # "it" or "other"


ROLES: dict[str, Role] = {
    "ml_engineer": Role(
        "ML Engineer",
        "ML theory, deep learning, MLOps",
        ["ML fundamentals", "Evaluation & metrics", "Deep learning", "MLOps", "Communication"],
    ),
    "data_scientist": Role(
        "Data Scientist",
        "Statistics, experiments, modeling",
        ["Statistics", "Experiment design", "Modeling", "Business sense", "Communication"],
    ),
    "data_analyst": Role(
        "Data Analyst",
        "SQL, dashboards, A/B tests",
        ["SQL", "Data quality", "Product metrics", "Visualization", "Communication"],
    ),
    "backend_developer": Role(
        "Backend Developer",
        "APIs, databases, system design",
        ["API design", "Databases", "Reliability", "System design", "Communication"],
    ),
    "frontend_developer": Role(
        "Frontend Developer",
        "JavaScript, React, performance",
        ["JavaScript", "UI architecture", "Performance", "Accessibility", "Communication"],
    ),
    "qa_game_tester": Role(
        "QA / Game Tester",
        "Test design, bug reports, playtesting",
        ["Test design", "Bug reporting", "Prioritization", "Player perspective", "Communication"],
    ),
    "devops_engineer": Role(
        "DevOps Engineer",
        "CI/CD, containers, cloud",
        ["CI/CD", "Containers", "Cloud & networking", "Observability", "Communication"],
    ),
    "product_manager": Role(
        "Product Manager",
        "Product sense, metrics, prioritization",
        ["Product sense", "Metrics", "Prioritization", "Stakeholders", "Communication"],
    ),
    "sales_manager": Role(
        "Sales",
        "Customer needs, objections, negotiation",
        ["Customer needs", "Objection handling", "Negotiation", "Planning", "Communication"],
        "other",
    ),
    "marketing_specialist": Role(
        "Marketing",
        "Audience, campaigns, results",
        ["Audience insight", "Campaign planning", "Analytics", "Creativity", "Communication"],
        "other",
    ),
    "customer_support": Role(
        "Customer Support",
        "Empathy, problem solving, difficult customers",
        ["Empathy", "Problem solving", "Handling conflict", "Prioritization", "Communication"],
        "other",
    ),
    "accountant": Role(
        "Accounting",
        "Bookkeeping, reporting, controls",
        ["Accounting basics", "Accuracy", "Reporting", "Ethics & controls", "Communication"],
        "other",
    ),
    "hr_recruiter": Role(
        "HR and Recruiting",
        "Hiring, onboarding, people issues",
        ["Hiring", "Fairness & confidentiality", "People issues", "Planning", "Communication"],
        "other",
    ),
    "office_administrator": Role(
        "Office Administration",
        "Organization, documents, suppliers",
        ["Organization", "Accuracy", "Problem solving", "Service", "Communication"],
        "other",
    ),
}
CUSTOM_ROLE = "custom"
CODING_FORMATS = ("technical", "mixed")
CODING_STAGE = "Fundamentals"  # the coding task takes the last question of this stage


def can_code(role_id: str, group: str) -> bool:
    """Roles where a short Python task makes sense."""
    return group == "it" and role_id != "product_manager"

LEVELS: dict[str, tuple[str, str]] = {
    "intern": ("Intern", "Basics and motivation, with hints"),
    "junior": ("Junior", "Core concepts and simple tasks"),
    "middle": ("Middle", "Depth, trade-offs and real cases"),
    "senior": ("Senior", "Ownership, ambiguity, hard decisions"),
    "lead": ("Lead", "Strategy, people and big decisions"),
}

# Level names used outside IT, where "Middle" means little.
OTHER_LEVELS = {
    "intern": "Trainee",
    "junior": "Assistant",
    "middle": "Specialist",
    "senior": "Senior specialist",
    "lead": "Head / Manager",
}


def level_name(level_id: str, group: str) -> str:
    return OTHER_LEVELS[level_id] if group == "other" else LEVELS[level_id][0]


LENGTHS: dict[str, str] = {"short": "Short", "standard": "Standard", "long": "Long"}

LANGUAGES: dict[str, str] = {"en": "English", "ru": "Russian", "pl": "Polish", "kk": "Kazakh"}

# (name, what the candidate sees, what Claude is told)
STYLES: dict[str, tuple[str, str, str]] = {
    "friendly": (
        "Friendly",
        "Warm and encouraging",
        "Warm and encouraging. Put the candidate at ease and acknowledge what was good before you go on.",
    ),
    "neutral": (
        "Neutral",
        "Calm and professional",
        "Calm and professional. Keep reactions short and do not reveal how well it is going.",
    ),
    "strict": (
        "Strict",
        "Direct, with pressure and no hints",
        "Direct and demanding, but never rude. Challenge claims, ask for proof and numbers, and give no hints or praise.",
    ),
}

# Each stage is (name, number of candidate answers) at the standard length. Every plan adds up to the same total.
PLANS: dict[str, tuple[str, list[tuple[str, int]]]] = {
    "technical": (
        "Technical",
        [("Intro", 1), ("Fundamentals", 3), ("Deep dive", 3), ("Case", 1), ("Wrap-up", 1)],
    ),
    "behavioral": (
        "Behavioral",
        [("Intro", 1), ("Experience", 3), ("Teamwork", 2), ("Hard situations", 2), ("Wrap-up", 1)],
    ),
    "mixed": (
        "Mixed",
        [("Intro", 1), ("Fundamentals", 2), ("Deep dive", 3), ("Behavioral", 2), ("Wrap-up", 1)],
    ),
    "system_design": (
        "System design",
        [("Intro", 1), ("Requirements", 2), ("Architecture", 3), ("Trade-offs", 2), ("Wrap-up", 1)],
    ),
}

# Labels that would sound strange outside IT.
OTHER_LABELS = {
    "Technical": "Professional skills",
    "System design": "Planning case",
    "Requirements": "Needs",
    "Architecture": "Plan",
}


def format_labels(format_id: str, group: str) -> tuple[str, list[str]]:
    """The format name and its stage names, worded for the role's group."""
    name, stages = PLANS[format_id]
    labels = [name, *(stage for stage, _ in stages)]
    if group == "other":
        labels = [OTHER_LABELS.get(label, label) for label in labels]
    return labels[0], labels[1:]


def stage_counts(format_id: str, length: str = "standard") -> list[int]:
    """Answers per stage. Short has one each, long adds one to every stage between intro and wrap-up."""
    counts = [count for _, count in PLANS[format_id][1]]
    if length == "short":
        return [1] * len(counts)
    if length == "long":
        return [counts[0], *(count + 1 for count in counts[1:-1]), counts[-1]]
    return counts


def stage_at(format_id: str, answers: int, length: str = "standard") -> int:
    """Index of the stage that the next interviewer message belongs to."""
    counts = stage_counts(format_id, length)
    end = 0
    for i, count in enumerate(counts):
        end += count
        if answers < end:
            return i
    return len(counts) - 1


def total_answers(format_id: str, length: str = "standard") -> int:
    return sum(stage_counts(format_id, length))
