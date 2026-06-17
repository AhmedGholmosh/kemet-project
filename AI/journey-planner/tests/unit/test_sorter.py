from decimal import Decimal
import pytest
from journey_planner.ranking.models import RankedPlace
from journey_planner.ranking.sorter import sort_candidates

def create_ranked_place(place_id, total_score, category_score, price_egp):
    return RankedPlace(
        place_id=place_id,
        name=f"Place {place_id}",
        rank_position=0,
        total_score=total_score,
        category_score=category_score,
        ticket_price_egp=Decimal(price_egp),
        components=[],
        cumulative_cost_egp=Decimal('0.00'),
        reason_summary=""
    )

def test_sort_candidates_by_total_score():
    p1 = create_ranked_place(1, 0.8, 0.5, '100.00')
    p2 = create_ranked_place(2, 0.9, 0.5, '100.00')
    result = sort_candidates([p1, p2])
    assert result[0].place_id == 2
    assert result[1].place_id == 1

def test_sort_candidates_tiebreak_category():
    p1 = create_ranked_place(1, 0.8, 0.4, '100.00')
    p2 = create_ranked_place(2, 0.8, 0.6, '100.00')
    result = sort_candidates([p1, p2])
    assert result[0].place_id == 2
    assert result[1].place_id == 1

def test_sort_candidates_tiebreak_price():
    p1 = create_ranked_place(1, 0.8, 0.5, '150.00')
    p2 = create_ranked_place(2, 0.8, 0.5, '100.00')
    result = sort_candidates([p1, p2])
    assert result[0].place_id == 2
    assert result[1].place_id == 1

def test_sort_candidates_tiebreak_place_id():
    p1 = create_ranked_place(2, 0.8, 0.5, '100.00')
    p2 = create_ranked_place(1, 0.8, 0.5, '100.00')
    result = sort_candidates([p1, p2])
    assert result[0].place_id == 1
    assert result[1].place_id == 2
