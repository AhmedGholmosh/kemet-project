from decimal import Decimal
import pytest
from journey_planner.ranking.models import RankedPlace, RankingRequest, ScoreComponent
from journey_planner.ranking.selector import select_within_budget

def create_ranked_place(place_id, price_egp):
    return RankedPlace(
        place_id=place_id,
        name=f"Place {place_id}",
        rank_position=0,
        total_score=0.0,
        category_score=0.0,
        ticket_price_egp=Decimal(price_egp),
        components=[],
        cumulative_cost_egp=Decimal('0.00'),
        reason_summary=""
    )

@pytest.fixture
def mock_request():
    return RankingRequest(
        journey_id=1,
        governorate_id=1,
        journey_days=2,
        places_per_day=2, # total 4 places requested
        total_budget_egp=Decimal('1000.00'),
        interest_category_ids=frozenset([1])
    )

def test_select_within_budget_skips_expensive(mock_request):
    candidates = [
        create_ranked_place(1, '300.00'),
        create_ranked_place(2, '400.00'),
        create_ranked_place(3, '500.00'), # Would exceed budget (300+400+500=1200 > 1000)
        create_ranked_place(4, '200.00'), # Fits in remaining (300+400+200=900 <= 1000)
        create_ranked_place(5, '100.00')  # Fits in remaining (900+100=1000)
    ]
    
    result = select_within_budget(candidates, mock_request)
    
    assert result.selected_count == 4
    assert result.has_shortage is False
    assert result.shortage_count == 0
    assert result.total_selected_ticket_cost_egp == Decimal('1000.00')
    
    # Place 3 should be skipped
    selected_ids = [p.place_id for p in result.selected_places]
    assert selected_ids == [1, 2, 4, 5]
    
    # Ranks should be 1, 2, 3, 4
    assert [p.rank_position for p in result.selected_places] == [1, 2, 3, 4]
    
    # Cumulative cost check
    assert result.selected_places[0].cumulative_cost_egp == Decimal('300.00')
    assert result.selected_places[1].cumulative_cost_egp == Decimal('700.00')
    assert result.selected_places[2].cumulative_cost_egp == Decimal('900.00')
    assert result.selected_places[3].cumulative_cost_egp == Decimal('1000.00')

def test_select_within_budget_all_over_budget(mock_request):
    candidates = [
        create_ranked_place(1, '1100.00')
    ]
    result = select_within_budget(candidates, mock_request)
    assert result.selected_count == 0
    assert result.has_shortage is True
    assert result.shortage_count == 4
