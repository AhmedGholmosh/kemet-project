import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock

from journey_planner.ranking.models import RankingRequest, RankedSelectionResult, RankedPlace, CandidatePlace
from journey_planner.geo.models import GovernorateCentroid, GovernorateDistance
from journey_planner.services import rank_candidates_with_expansion

@pytest.fixture
def mock_request():
    return RankingRequest(
        journey_id=1,
        governorate_id=1,
        total_budget_egp=Decimal('1000.00'),
        interest_category_ids=[1, 2],
        journey_days=2,
        places_per_day=3
    )

def test_expansion_nearest_neighbour(mock_request):
    # Selected governorate has 2 places. Need 4 more.
    # Nearest neighbour has 3 places.
    
    with patch('journey_planner.services.rank_candidates') as mock_rank_base, \
         patch('journey_planner.repositories.GovernorateRepository.get_all_centroids') as mock_get_centroids, \
         patch('journey_planner.geo.ranking.nearest_governorates') as mock_nearest, \
         patch('journey_planner.repositories.PlaceRepository.get_candidates') as mock_get_candidates, \
         patch('journey_planner.services.select_within_budget') as mock_select:
         
        # Mock base result
        base_result = RankedSelectionResult(
            journey_id=1,
            governorate_id=1,
            requested_count=6,
            selected_count=2,
            shortage_count=4,
            total_selected_ticket_cost_egp=Decimal('100.00'),
            selected_places=[
                RankedPlace(1, "Place 1", 1, 10.0, 5.0, Decimal('50.00'), [], Decimal('50.00'), "Base"),
                RankedPlace(2, "Place 2", 2, 8.0, 4.0, Decimal('50.00'), [], Decimal('100.00'), "Base")
            ],
            has_shortage=True,
            fallback_governorates_used=[]
        )
        mock_rank_base.return_value = base_result
        
        # Mock centroids
        mock_get_centroids.return_value = [
            GovernorateCentroid(1, "Gov 1", 30.0, 31.0),
            GovernorateCentroid(2, "Gov 2", 30.1, 31.1)
        ]
        
        # Mock nearest
        mock_nearest.return_value = [
            GovernorateDistance(2, "Gov 2", 15.5, GovernorateCentroid(2, "Gov 2", 30.1, 31.1))
        ]
        
        # Mock candidates in Gov 2
        cand1 = CandidatePlace(3, "Place 3", 2, frozenset([1]), Decimal('50'), None, None, 1.0)
        cand2 = CandidatePlace(4, "Place 4", 2, frozenset([2]), Decimal('50'), None, None, 1.0)
        cand3 = CandidatePlace(5, "Place 5", 2, frozenset([1]), Decimal('50'), None, None, 1.0)
        mock_get_candidates.return_value = [cand1, cand2, cand3]
        
        # Mock select_within_budget
        mock_select.return_value = RankedSelectionResult(
            journey_id=1,
            governorate_id=2,
            requested_count=6,
            selected_count=3,
            shortage_count=3,
            total_selected_ticket_cost_egp=Decimal('150.00'),
            selected_places=[
                RankedPlace(3, "Place 3", 1, 10.0, 5.0, Decimal('50.00'), [], Decimal('50.00'), "Neighbour"),
                RankedPlace(4, "Place 4", 2, 8.0, 4.0, Decimal('50.00'), [], Decimal('100.00'), "Neighbour"),
                RankedPlace(5, "Place 5", 3, 7.0, 3.0, Decimal('50.00'), [], Decimal('150.00'), "Neighbour")
            ],
            has_shortage=True,
            fallback_governorates_used=[]
        )
        
        result = rank_candidates_with_expansion(mock_request)
        
        assert result.selected_count == 5
        assert len(result.fallback_governorates_used) == 1
        assert result.fallback_governorates_used[0].places_contributed == 3
        # Ensure no duplicates
        place_ids = [p.place_id for p in result.selected_places]
        assert len(place_ids) == len(set(place_ids))

def test_expansion_no_fallback_needed(mock_request):
    with patch('journey_planner.services.rank_candidates') as mock_rank_base, \
         patch('journey_planner.repositories.GovernorateRepository.get_all_centroids') as mock_get_centroids:
        
        # Base result has no shortage
        base_result = RankedSelectionResult(
            journey_id=1, governorate_id=1, requested_count=6, selected_count=6,
            shortage_count=0, total_selected_ticket_cost_egp=Decimal('300.00'),
            selected_places=[MagicMock() for _ in range(6)],
            has_shortage=False, fallback_governorates_used=[]
        )
        mock_rank_base.return_value = base_result
        
        result = rank_candidates_with_expansion(mock_request)
        
        assert result.selected_count == 6
        assert len(result.fallback_governorates_used) == 0
        mock_get_centroids.assert_not_called()

def test_expansion_exhausted(mock_request):
    with patch('journey_planner.services.rank_candidates') as mock_rank_base, \
         patch('journey_planner.repositories.GovernorateRepository.get_all_centroids') as mock_get_centroids, \
         patch('journey_planner.geo.ranking.nearest_governorates') as mock_nearest, \
         patch('journey_planner.repositories.PlaceRepository.get_candidates') as mock_get_candidates:
         
        base_result = RankedSelectionResult(
            journey_id=1, governorate_id=1, requested_count=6, selected_count=2,
            shortage_count=4, total_selected_ticket_cost_egp=Decimal('100.00'),
            selected_places=[MagicMock(), MagicMock()],
            has_shortage=True, fallback_governorates_used=[]
        )
        mock_rank_base.return_value = base_result
        
        mock_get_centroids.return_value = [GovernorateCentroid(1, "G1", 1, 1), GovernorateCentroid(2, "G2", 2, 2)]
        mock_nearest.return_value = [GovernorateDistance(2, "G2", 10.0, GovernorateCentroid(2, "G2", 2, 2))]
        
        # Neighbour returns 0 candidates
        mock_get_candidates.return_value = []
        
        result = rank_candidates_with_expansion(mock_request)
        
        assert result.selected_count == 2
        assert result.has_shortage is True
        assert result.shortage_count == 4
        assert len(result.fallback_governorates_used) == 1
        assert result.fallback_governorates_used[0].places_contributed == 0

def test_expansion_missing_coordinates(mock_request):
    with patch('journey_planner.services.rank_candidates') as mock_rank_base, \
         patch('journey_planner.repositories.GovernorateRepository.get_all_centroids') as mock_get_centroids, \
         patch('journey_planner.geo.ranking.nearest_governorates') as mock_nearest, \
         patch('journey_planner.repositories.PlaceRepository.get_candidates') as mock_get_candidates, \
         patch('journey_planner.services.select_within_budget') as mock_select:
         
        base_result = RankedSelectionResult(
            journey_id=1, governorate_id=1, requested_count=6, selected_count=2,
            shortage_count=4, total_selected_ticket_cost_egp=Decimal('100.00'),
            selected_places=[MagicMock(), MagicMock()],
            has_shortage=True, fallback_governorates_used=[]
        )
        mock_rank_base.return_value = base_result
        
        # G3 has no coordinates so it's not in centroids
        mock_get_centroids.return_value = [GovernorateCentroid(1, "G1", 1, 1), GovernorateCentroid(2, "G2", 2, 2)]
        mock_nearest.return_value = [GovernorateDistance(2, "G2", 10.0, GovernorateCentroid(2, "G2", 2, 2))]
        
        mock_get_candidates.return_value = []
        mock_select.return_value = RankedSelectionResult(
            journey_id=1, governorate_id=2, requested_count=6, selected_count=0,
            shortage_count=6, total_selected_ticket_cost_egp=Decimal('0.00'),
            selected_places=[], has_shortage=True, fallback_governorates_used=[]
        )
        
        result = rank_candidates_with_expansion(mock_request)
        
        # G3 was never queried, so only G2 is in trace
        assert len(result.fallback_governorates_used) == 1
        assert result.fallback_governorates_used[0].governorate_id == 2

def test_expansion_duplicate_prevention(mock_request):
    with patch('journey_planner.services.rank_candidates') as mock_rank_base, \
         patch('journey_planner.repositories.GovernorateRepository.get_all_centroids') as mock_get_centroids, \
         patch('journey_planner.geo.ranking.nearest_governorates') as mock_nearest, \
         patch('journey_planner.repositories.PlaceRepository.get_candidates') as mock_get_candidates, \
         patch('journey_planner.services.select_within_budget') as mock_select:
         
        # Base result
        p1 = RankedPlace(1, "Place 1", 1, 10.0, 5.0, Decimal('50.00'), [], Decimal('50.00'), "Base")
        p2 = RankedPlace(2, "Place 2", 2, 8.0, 4.0, Decimal('50.00'), [], Decimal('100.00'), "Base")
        base_result = RankedSelectionResult(
            journey_id=1, governorate_id=1, requested_count=6, selected_count=2,
            shortage_count=4, total_selected_ticket_cost_egp=Decimal('100.00'),
            selected_places=[p1, p2],
            has_shortage=True, fallback_governorates_used=[]
        )
        mock_rank_base.return_value = base_result
        
        mock_get_centroids.return_value = [GovernorateCentroid(1, "G1", 1, 1), GovernorateCentroid(2, "G2", 2, 2)]
        mock_nearest.return_value = [GovernorateDistance(2, "G2", 10.0, GovernorateCentroid(2, "G2", 2, 2))]
        
        # Mock candidates returning same places
        cand1 = CandidatePlace(1, "Place 1", 2, frozenset([1]), Decimal('50'), None, None, 1.0)
        cand2 = CandidatePlace(2, "Place 2", 2, frozenset([2]), Decimal('50'), None, None, 1.0)
        mock_get_candidates.return_value = [cand1, cand2]
        
        # select_within_budget returns 0 places
        mock_select.return_value = RankedSelectionResult(
            journey_id=1, governorate_id=2, requested_count=6, selected_count=0,
            shortage_count=6, total_selected_ticket_cost_egp=Decimal('0.00'),
            selected_places=[], has_shortage=True, fallback_governorates_used=[]
        )
        
        result = rank_candidates_with_expansion(mock_request)
        
        mock_get_candidates.assert_called_once()
        _, kwargs = mock_get_candidates.call_args
        assert kwargs['excluded_place_ids'] == {1, 2}
        
        assert result.selected_count == 2
        assert len(result.fallback_governorates_used) == 1
        assert result.fallback_governorates_used[0].places_contributed == 0

def test_expansion_trace_completeness(mock_request):
    with patch('journey_planner.services.rank_candidates') as mock_rank_base, \
         patch('journey_planner.repositories.GovernorateRepository.get_all_centroids') as mock_get_centroids, \
         patch('journey_planner.geo.ranking.nearest_governorates') as mock_nearest, \
         patch('journey_planner.repositories.PlaceRepository.get_candidates') as mock_get_candidates, \
         patch('journey_planner.services.select_within_budget') as mock_select:
         
        base_result = RankedSelectionResult(
            journey_id=1, governorate_id=1, requested_count=6, selected_count=2,
            shortage_count=4, total_selected_ticket_cost_egp=Decimal('100.00'),
            selected_places=[MagicMock(), MagicMock()],
            has_shortage=True, fallback_governorates_used=[]
        )
        mock_rank_base.return_value = base_result
        
        mock_get_centroids.return_value = [
            GovernorateCentroid(1, "G1", 1, 1), 
            GovernorateCentroid(2, "G2", 2, 2),
            GovernorateCentroid(3, "G3", 3, 3)
        ]
        mock_nearest.return_value = [
            GovernorateDistance(2, "G2", 10.0, GovernorateCentroid(2, "G2", 2, 2)),
            GovernorateDistance(3, "G3", 20.0, GovernorateCentroid(3, "G3", 3, 3))
        ]
        
        # First neighbour returns nothing, second neighbour returns places
        mock_get_candidates.side_effect = [[], [MagicMock()]]
        
        mock_select.side_effect = [
            RankedSelectionResult(
                journey_id=1, governorate_id=2, requested_count=6, selected_count=0,
                shortage_count=6, total_selected_ticket_cost_egp=Decimal('0.00'),
                selected_places=[], has_shortage=True, fallback_governorates_used=[]
            ),
            RankedSelectionResult(
                journey_id=1, governorate_id=3, requested_count=6, selected_count=2,
                shortage_count=4, total_selected_ticket_cost_egp=Decimal('100.00'),
                selected_places=[
                    RankedPlace(3, "P3", 1, 10.0, 5.0, Decimal('50.00'), [], Decimal('50.00'), "N"),
                    RankedPlace(4, "P4", 2, 10.0, 5.0, Decimal('50.00'), [], Decimal('100.00'), "N")
                ], has_shortage=True, fallback_governorates_used=[]
            )
        ]
        
        result = rank_candidates_with_expansion(mock_request)
        
        assert len(result.fallback_governorates_used) == 2
        assert result.fallback_governorates_used[0].governorate_id == 2
        assert result.fallback_governorates_used[0].places_contributed == 0
        assert result.fallback_governorates_used[1].governorate_id == 3
        assert result.fallback_governorates_used[1].places_contributed == 2
