"""Pure functions that turn graded answers into a progress report."""

from collections import Counter, defaultdict

from app.models import GradedAnswer, Report, TopicStats

WEAK_SPOT_THRESHOLD = 6.0


def build_report(answers: list[GradedAnswer], top_gaps: int = 5) -> Report:
    if not answers:
        return Report(overall_score=0.0, topics=[], weak_spots=[], recurring_gaps=[])

    scores_by_topic: dict[str, list[int]] = defaultdict(list)
    gap_counter: Counter[str] = Counter()
    for item in answers:
        scores_by_topic[item.question.topic].append(item.evaluation.score)
        gap_counter.update(g.strip() for g in item.evaluation.gaps if g.strip())

    topics = []
    for topic, scores in scores_by_topic.items():
        avg = round(sum(scores) / len(scores), 1)
        topics.append(
            TopicStats(
                topic=topic,
                answered=len(scores),
                average_score=avg,
                is_weak_spot=avg < WEAK_SPOT_THRESHOLD,
            )
        )
    topics.sort(key=lambda t: t.average_score)

    all_scores = [a.evaluation.score for a in answers]
    return Report(
        overall_score=round(sum(all_scores) / len(all_scores), 1),
        topics=topics,
        weak_spots=[t.topic for t in topics if t.is_weak_spot],
        recurring_gaps=[gap for gap, _ in gap_counter.most_common(top_gaps)],
    )
