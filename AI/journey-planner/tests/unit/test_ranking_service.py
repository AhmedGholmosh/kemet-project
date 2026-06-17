from decimal import Decimal
import datetime
from unittest.mock import patch
import pytest

from journey_planner.ranking.models import RankingRequest, CandidatePlace
from journey_planner.services import rank_candidates

def test_rank_candidates_orchestration():
    request = RankingRequest(
        journey_id=1,
        governorate_id=1,
        journey_days=2,
        places_per_day=2,
        total_budget_egp=Decimal('1000.00'),
        interest_category_ids=frozenset([1, 2])
    )

    candidates = [
        CandidatePlace(1, "Place A", 1, frozenset([1]), Decimal('100'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(2, "Place B", 1, frozenset([2]), Decimal('150'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(3, "Place C", 1, frozenset([1, 2]), Decimal('200'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(4, "Place D", 1, frozenset([3]), Decimal('50'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(5, "Place E", 1, frozenset([1]), Decimal('100'), datetime.time(9), datetime.time(17), 2),
    ]

    with patch('journey_planner.repositories.PlaceRepository.get_candidates', return_value=candidates):
        result = rank_candidates(request)
        
        assert result.journey_id == 1
        assert result.requested_count == 4
        assert result.selected_count == 4
        assert result.has_shortage is False
        assert len(result.selected_places) == 4
        
        # Place C has both interests, should be first
        assert result.selected_places[0].place_id == 3

def test_rank_candidates_all_over_budget():
    request = RankingRequest(
        journey_id=1,
        governorate_id=1,
        journey_days=1,
        places_per_day=2,
        total_budget_egp=Decimal('100.00'),
        interest_category_ids=frozenset([1])
    )
    candidates = [
        CandidatePlace(1, "Expensive", 1, frozenset([1]), Decimal('150'), datetime.time(9), datetime.time(17), 2)
    ]
    with patch('journey_planner.repositories.PlaceRepository.get_candidates', return_value=candidates):
        result = rank_candidates(request)
        assert result.selected_count == 0
        assert result.has_shortage is True
        assert result.shortage_count == 2

def test_rank_candidates_greedy_skip():
    request = RankingRequest(
        journey_id=1,
        governorate_id=1,
        journey_days=1,
        places_per_day=3,
        total_budget_egp=Decimal('100.00'),
        interest_category_ids=frozenset([1])
    )
    candidates = [
        CandidatePlace(1, "First", 1, frozenset([1]), Decimal('80'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(2, "Second", 1, frozenset([1]), Decimal('30'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(3, "Best", 1, frozenset([1]), Decimal('20'), datetime.time(9), datetime.time(17), 2),
    ]
    
    with patch('journey_planner.repositories.PlaceRepository.get_candidates', return_value=candidates):
        result = rank_candidates(request)
        assert result.selected_count == 2
        assert result.shortage_count == 1
        assert result.has_shortage is True
        selected_ids = [p.place_id for p in result.selected_places]
        assert selected_ids == [3, 2] # Best(20) then Second(30)

def test_rank_candidates_explainability():
    request = RankingRequest(
        journey_id=1,
        governorate_id=1,
        journey_days=1,
        places_per_day=2,
        total_budget_egp=Decimal('1000.00'),
        interest_category_ids=frozenset([1])
    )
    candidates = [
        CandidatePlace(1, "Place 1", 1, frozenset([1]), Decimal('100'), datetime.time(9), datetime.time(17), 2),
        CandidatePlace(2, "Place 2", 1, frozenset([1]), Decimal('100'), datetime.time(9), datetime.time(17), 2)
    ]
    with patch('journey_planner.repositories.PlaceRepository.get_candidates', return_value=candidates):
        result = rank_candidates(request)
        
        for place in result.selected_places:
            assert len(place.components) == 4
            component_names = {c.name for c in place.components}
            assert component_names == {'category', 'budget', 'hours', 'duration'}
            assert place.reason_summary != ""
            
        assert result.selected_places[0].place_id == 1
        assert result.selected_places[1].place_id == 2
