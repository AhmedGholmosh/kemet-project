from typing import List
from .models import CandidatePlace, RankingRequest, ScoreComponent, SCORE_WEIGHTS, RankedPlace

def score_candidate(candidate: CandidatePlace, request: RankingRequest) -> List[ScoreComponent]:
    components = []

    # Category score
    if not request.interest_category_ids:
        cat_raw = 0.0
    else:
        overlap = len(candidate.category_ids.intersection(request.interest_category_ids))
        cat_raw = overlap / len(request.interest_category_ids)
    components.append(ScoreComponent(
        name='category',
        weight=SCORE_WEIGHTS['category'],
        raw_score=cat_raw,
        weighted_score=cat_raw * SCORE_WEIGHTS['category']
    ))

    # Budget score
    if request.total_budget_egp <= 0:
        budget_raw = 0.0
    else:
        ratio = float(candidate.ticket_price_egp / request.total_budget_egp)
        budget_raw = max(0.0, 1.0 - ratio)
    components.append(ScoreComponent(
        name='budget',
        weight=SCORE_WEIGHTS['budget'],
        raw_score=budget_raw,
        weighted_score=budget_raw * SCORE_WEIGHTS['budget']
    ))

    # Hours score
    hours_raw = 1.0
    components.append(ScoreComponent(
        name='hours',
        weight=SCORE_WEIGHTS['hours'],
        raw_score=hours_raw,
        weighted_score=hours_raw * SCORE_WEIGHTS['hours']
    ))

    # Duration score
    duration_raw = 1.0
    components.append(ScoreComponent(
        name='duration',
        weight=SCORE_WEIGHTS['duration'],
        raw_score=duration_raw,
        weighted_score=duration_raw * SCORE_WEIGHTS['duration']
    ))

    return components

def build_reason_summary(place: RankedPlace) -> str:
    return (
        f"Rank {place.rank_position}: {place.name} scored {place.total_score:.3f} "
        f"(Cat: {place.category_score:.2f}, Price: {place.ticket_price_egp} EGP)"
    )

