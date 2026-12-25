"""Roles, levels, interview plans and the question bank used in demo mode."""

from typing import NamedTuple


class Role(NamedTuple):
    name: str
    blurb: str
    competencies: list[str]
    fundamentals: list[str]
    deep_dive: list[str]
    case: str


ROLES: dict[str, Role] = {
    "ml_engineer": Role(
        "ML Engineer",
        "ML theory, deep learning, MLOps",
        ["ML fundamentals", "Evaluation & metrics", "Deep learning", "MLOps", "Communication"],
        [
            "How do you tell whether a model is overfitting, and what do you do about it?",
            "Fraud is 0.3% of transactions. How would you evaluate a fraud detection model?",
            "What is the difference between L1 and L2 regularization in practice?",
        ],
        [
            "Explain self-attention step by step, as if I had never seen a transformer.",
            "Your validation score is great but production results are poor. How do you investigate?",
            "When would you choose retrieval-augmented generation over fine-tuning?",
        ],
        "a service that recommends products to a million users in real time",
    ),
    "data_scientist": Role(
        "Data Scientist",
        "Statistics, experiments, modeling",
        ["Statistics", "Experiment design", "Modeling", "Business sense", "Communication"],
        [
            "What does a p-value tell you, and what does it not tell you?",
            "How do you handle missing data, and what can go wrong?",
            "How would you explain a confidence interval to a manager?",
        ],
        [
            "An A/B test shows a lift that disappears after two weeks. What could explain it?",
            "How do you choose between a simple interpretable model and a more accurate black box?",
            "How would you estimate the effect of a feature when you cannot run an experiment?",
        ],
        "a churn prediction system for a subscription business",
    ),
    "data_analyst": Role(
        "Data Analyst",
        "SQL, dashboards, A/B tests",
        ["SQL", "Data quality", "Product metrics", "Visualization", "Communication"],
        [
            "Explain the difference between INNER JOIN and LEFT JOIN, with an example where it matters.",
            "How would you find duplicate records in a large table, and decide which one to keep?",
            "Which chart would you use to show retention, and why?",
        ],
        [
            "Daily active users dropped 15% yesterday. Walk me through your investigation.",
            "When would you use a window function instead of GROUP BY?",
            "Two dashboards show different revenue for the same day. What do you do?",
        ],
        "a reporting layer that a whole company uses for weekly decisions",
    ),
    "backend_developer": Role(
        "Backend Developer",
        "APIs, databases, system design",
        ["API design", "Databases", "Reliability", "System design", "Communication"],
        [
            "What makes an HTTP endpoint idempotent, and why does it matter?",
            "How does a database index speed up reads, and what does it cost?",
            "What is a database transaction, and when do you need one?",
        ],
        [
            "An endpoint became slow under load. How do you find the cause?",
            "How would you prevent two users from buying the last item in stock?",
            "When would you add a message queue, and what new problems does it bring?",
        ],
        "a URL shortener that handles 10,000 requests per second",
    ),
    "frontend_developer": Role(
        "Frontend Developer",
        "JavaScript, React, performance",
        ["JavaScript", "UI architecture", "Performance", "Accessibility", "Communication"],
        [
            "What happens in the browser between typing a URL and seeing the page?",
            "Explain closures in JavaScript with an example you have used.",
            "When does a React component re-render, and how do you control it?",
        ],
        [
            "A page feels slow on a mid-range phone. How do you diagnose it?",
            "How do you decide where state should live in a large application?",
            "How would you make a custom dropdown accessible?",
        ],
        "a collaborative document editor in the browser",
    ),
    "qa_game_tester": Role(
        "QA / Game Tester",
        "Test design, bug reports, playtesting",
        ["Test design", "Bug reporting", "Prioritization", "Player perspective", "Communication"],
        [
            "What does a good bug report contain, and why each part?",
            "What is the difference between severity and priority? Give an example where they differ.",
            "How would you test a login screen if you had only 15 minutes?",
        ],
        [
            "A crash happens about once in fifty sessions. How do you reproduce it?",
            "A developer closes your bug as 'works as designed' and you disagree. What do you do?",
            "How do you give useful feedback on whether a game level is fun?",
        ],
        "a test plan for an online multiplayer game before launch",
    ),
    "devops_engineer": Role(
        "DevOps Engineer",
        "CI/CD, containers, cloud",
        ["CI/CD", "Containers", "Cloud & networking", "Observability", "Communication"],
        [
            "What is the difference between a container and a virtual machine?",
            "What should a good CI pipeline check before a merge?",
            "How do you manage secrets for an application?",
        ],
        [
            "A deployment caused errors for some users. Walk me through your response.",
            "Compare blue-green and canary deployments. When would you use each?",
            "Which signals would you alert on for a web service, and which would you not?",
        ],
        "a deployment platform for twenty small services",
    ),
    "product_manager": Role(
        "Product Manager",
        "Product sense, metrics, prioritization",
        ["Product sense", "Metrics", "Prioritization", "Stakeholders", "Communication"],
        [
            "Pick a product you use every day. What would you improve first, and why?",
            "How do you choose the main metric for a new feature?",
            "How do you decide what not to build?",
        ],
        [
            "Engineering says your top feature takes three months. What do you do?",
            "A feature raised engagement but lowered revenue. How do you decide its future?",
            "How do you learn whether a problem is real before building anything?",
        ],
        "a study app for university students, from idea to first release",
    ),
}

LEVELS: dict[str, tuple[str, str]] = {
    "intern": ("Intern", "Basics and motivation, with hints"),
    "junior": ("Junior", "Core concepts and simple tasks"),
    "middle": ("Middle", "Depth, trade-offs and real cases"),
    "senior": ("Senior", "System design, ownership, ambiguity"),
    "lead": ("Lead", "Architecture, people and strategy"),
}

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

BEHAVIORAL_QUESTIONS = [
    "Tell me about a piece of work you are proud of. What was your part in it?",
    "Describe a mistake you made and what you changed afterwards.",
    "Tell me about something you had to learn quickly. How did you go about it?",
    "Tell me about a disagreement with a teammate. How did it end?",
    "How do you ask for help, and when do you decide it is time to ask?",
    "Tell me about a time when you had too much to do. How did you choose?",
    "Describe a time when you received hard feedback. What did you do with it?",
]

DEMO_GREETING = "Hi, I'm Alex. Thanks for joining. "

DESIGN_QUESTIONS = [
    "Let's design {case}. What would you ask me before you start?",
    "Which requirements matter most here, and which would you leave out of a first version?",
    "Describe the main parts and how they work together.",
    "Pick the riskiest part and go one level deeper.",
    "How would you know that it works once real people use it?",
    "What breaks first when usage grows ten times?",
    "What would you simplify if you had half the time?",
]


# One extra demo question for each middle stage of a long interview.
LONG_QUESTIONS = {
    "technical": [
        "Explain one concept from this field to someone who has never heard of it.",
        "Which tool do you use most for this work, and what annoys you about it?",
        "How would you check that your solution to that case really works?",
    ],
    "behavioral": [
        "Which of your past projects taught you the most, and why?",
        "Tell me about a time you helped someone else succeed.",
        "Tell me about a promise or deadline you could not keep. What did you do?",
    ],
    "mixed": [
        "Explain one concept from this field to someone who has never heard of it.",
        "Which tool do you use most for this work, and what annoys you about it?",
        "Tell me about a time you helped someone else succeed.",
    ],
    "system_design": [
        "Who uses this system, and what do they do with it on a normal day?",
        "What data do you store, and where does it live?",
        "Which decision here would be the hardest to change later?",
    ],
}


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


def demo_questions(role_id: str, format_id: str, length: str = "standard") -> list[str]:
    """One question per slot of the plan, for running without an API key."""
    role = ROLES[role_id]
    intro = DEMO_GREETING + "To start, tell me about yourself and why you want this role."
    wrap_up = "We are almost done. Which answer today would you like to improve, and how?"
    middle = {
        "technical": [*role.fundamentals, *role.deep_dive, f"Last big one: how would you approach {role.case}?"],
        "behavioral": BEHAVIORAL_QUESTIONS,
        "mixed": [*role.fundamentals[:2], *role.deep_dive, *BEHAVIORAL_QUESTIONS[:2]],
        "system_design": [q.format(case=role.case) for q in DESIGN_QUESTIONS],
    }[format_id]
    questions, start = [intro], 0
    for i, count in enumerate(stage_counts(format_id)[1:-1]):
        stage = middle[start : start + count]
        start += count
        questions += stage[:1] if length == "short" else stage
        if length == "long":
            questions.append(LONG_QUESTIONS[format_id][i])
    return [*questions, wrap_up]
