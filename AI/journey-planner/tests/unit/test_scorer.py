from decimal import Decimal
import datetime
import pytest

from journey_planner.ranking.models import RankingRequest, CandidatePlace, ScoreComponent
from journey_planner.ranking.scorer import score_candidate

@pytest.fixture
def mock_request():
    return RankingRequest(
        journey_id=1,
        governorate_id=1,
        journey_days=2,
        places_per_day=2,
        total_budget_egp=Decimal('1000.00'),
        interest_category_ids=frozenset([1, 2, 3])
    )

def create_candidate(category_ids, price_egp):
    return CandidatePlace(
        place_id=1,
        name="Test",
        governorate_id=1,
        category_ids=frozenset(category_ids),
        ticket_price_egp=Decimal(price_egp),
        opening_time=datetime.time(9, 0),
        closing_time=datetime.time(17, 0),
        duration_hours=2
    )

def test_perfect_interest_match(mock_request):
    candidate = create_candidate([1, 2, 3], '100.00')
    components = score_candidate(candidate, mock_request)
    cat_comp = next(c for c in components if c.name == 'category')
    assert cat_comp.raw_score == 1.0
    assert cat_comp.weighted_score == 0.50

def test_partial_interest_match(mock_request):
    candidate = create_candidate([1], '100.00')
    components = score_candidate(candidate, mock_request)
    cat_comp = next(c for c in components if c.name == 'category')
    assert round(cat_comp.raw_score, 5) == round(1/3, 5)

def test_zero_interest_match(mock_request):
    candidate = create_candidate([4, 5], '100.00')
    components = score_candidate(candidate, mock_request)
    cat_comp = next(c for c in components if c.name == 'category')
    assert cat_comp.raw_score == 0.0

def test_four_components_present(mock_request):
    candidate = create_candidate([1], '100.00')
    components = score_candidate(candidate, mock_request)
    names = {c.name for c in components}
    assert names == {'category', 'budget', 'hours', 'duration'}

def test_budget_score(mock_request):
    candidate = create_candidate([1], '250.00')
    components = score_candidate(candidate, mock_request)
    budget_comp = next(c for c in components if c.name == 'budget')
    assert budget_comp.raw_score == 0.75 # max(0, 1 - 250/1000)
    assert budget_comp.weighted_score == 0.75 * 0.25
