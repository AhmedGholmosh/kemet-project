from decimal import Decimal
from unittest.mock import patch, MagicMock
import pytest

from journey_planner.recommendation.models import RecommendationRequest, RecommendationResponse, RecommendedPlaceDTO
from journey_planner.recommendation.service import get_recommendations
from journey_planner.models import Category

# Mock category objects
cat_hist = Category(category_id=1, name="Historical")
cat_cult = Category(category_id=2, name="Cultural")
cat_arts = Category(category_id=3, name="Arts")
cat_nature = Category(category_id=4, name="Nature")

def test_overlap_scoring_and_ranking():
    # US1: User with 3 interests and mixed overlap places
    req = RecommendationRequest(user_id=1, governorate_id=1)
    
    # User interests: Historical, Cultural, Arts
    user_interests = [cat_hist, cat_cult, cat_arts]
    
    # Mock candidate places from DB:
    # Place A: Matches all 3 interests (Historical, Cultural, Arts). Price = 200.00
    # Place B: Matches 2 interests (Historical, Cultural). Price = 100.00
    # Place C: Matches 2 interests (Historical, Arts). Price = 50.00
    # Place D: Matches 1 interest (Cultural). Price = 0.00
    # Place E: Matches 0 interests. Price = 0.00
    mock_places = [
        {
            "place_id": 101,
            "name": "Place A",
            "governorate_name": "Cairo",
            "duration": 3,
            "ticket_price_egp": Decimal("200.00"),
            "categories": [cat_hist, cat_cult, cat_arts]
        },
        {
            "place_id": 102,
            "name": "Place B",
            "governorate_name": "Cairo",
            "duration": 2,
            "ticket_price_egp": Decimal("100.00"),
            "categories": [cat_hist, cat_cult]
        },
        {
            "place_id": 103,
            "name": "Place C",
            "governorate_name": "Cairo",
            "duration": 2,
            "ticket_price_egp": Decimal("50.00"),
            "categories": [cat_hist, cat_arts]
        },
        {
            "place_id": 104,
            "name": "Place D",
            "governorate_name": "Cairo",
            "duration": 1,
            "ticket_price_egp": Decimal("0.00"),
            "categories": [cat_cult]
        },
        {
            "place_id": 105,
            "name": "Place E",
            "governorate_name": "Cairo",
            "duration": 4,
            "ticket_price_egp": Decimal("0.00"),
            "categories": []
        }
    ]
    
    with patch("journey_planner.recommendation.repositories.UserInterestRepository.get_user_interests", return_value=user_interests), \
         patch("journey_planner.recommendation.repositories.RecommendationPlaceRepository.get_places_with_categories", return_value=mock_places), \
         patch("journey_planner.repositories.GovernorateRepository.get_by_id") as mock_gov_repo:
        
        mock_gov = MagicMock()
        mock_gov.name = "Cairo"
        mock_gov_repo.return_value = mock_gov
        
        response = get_recommendations(req)
        
        assert isinstance(response, RecommendationResponse)
        assert response.user_id == 1
        assert response.governorate_id == 1
        assert response.governorate_name == "Cairo"
        assert set(response.user_interests) == {"Historical", "Cultural", "Arts"}
        assert response.total_places == 5
        
        # Verify ranking order:
        # 1. Place A: score=3, price=200.00
        # 2. Place C: score=2, price=50.00 (cheapest score=2)
        # 3. Place B: score=2, price=100.00
        # 4. Place D: score=1, price=0.00
        # 5. Place E: score=0, price=0.00
        places = response.places
        assert places[0].place_id == 101
        assert places[0].overlap_score == 3
        assert set(places[0].matched_categories) == {"Historical", "Cultural", "Arts"}
        
        assert places[1].place_id == 103
        assert places[1].overlap_score == 2
        assert set(places[1].matched_categories) == {"Historical", "Arts"}
        
        assert places[2].place_id == 102
        assert places[2].overlap_score == 2
        assert set(places[2].matched_categories) == {"Historical", "Cultural"}
        
        assert places[3].place_id == 104
        assert places[3].overlap_score == 1
        assert set(places[3].matched_categories) == {"Cultural"}
        
        assert places[4].place_id == 105
        assert places[4].overlap_score == 0
        assert places[4].matched_categories == []

def test_tie_breaking_by_place_id():
    # US1: Tie-breaking on equal overlap AND equal price -> sort by place_id ascending
    req = RecommendationRequest(user_id=1, governorate_id=1)
    
    user_interests = [cat_hist, cat_cult]
    mock_places = [
        {
            "place_id": 200,
            "name": "Place ID 200",
            "governorate_name": "Cairo",
            "duration": 2,
            "ticket_price_egp": Decimal("100.00"),
            "categories": [cat_hist]
        },
        {
            "place_id": 100,
            "name": "Place ID 100",
            "governorate_name": "Cairo",
            "duration": 2,
            "ticket_price_egp": Decimal("100.00"),
            "categories": [cat_hist]
        }
    ]
    
    with patch("journey_planner.recommendation.repositories.UserInterestRepository.get_user_interests", return_value=user_interests), \
         patch("journey_planner.recommendation.repositories.RecommendationPlaceRepository.get_places_with_categories", return_value=mock_places), \
         patch("journey_planner.repositories.GovernorateRepository.get_by_id") as mock_gov_repo:
        
        mock_gov = MagicMock()
        mock_gov.name = "Cairo"
        mock_gov_repo.return_value = mock_gov
        
        response = get_recommendations(req)
        
        # Expected order: Place ID 100 (place_id 100) first, then Place ID 200 (place_id 200)
        assert response.places[0].place_id == 100
        assert response.places[1].place_id == 200

def test_empty_places_list():
    # US1: Governorate with zero places
    req = RecommendationRequest(user_id=1, governorate_id=2)
    user_interests = [cat_hist]
    
    with patch("journey_planner.recommendation.repositories.UserInterestRepository.get_user_interests", return_value=user_interests), \
         patch("journey_planner.recommendation.repositories.RecommendationPlaceRepository.get_places_with_categories", return_value=[]), \
         patch("journey_planner.repositories.GovernorateRepository.get_by_id") as mock_gov_repo:
        
        mock_gov = MagicMock()
        mock_gov.name = "Giza"
        mock_gov_repo.return_value = mock_gov
        
        response = get_recommendations(req)
        assert response.total_places == 0
        assert response.places == []

def test_user_interests_deduplication():
    # Edge case: duplicate user interests are deduplicated
    req = RecommendationRequest(user_id=1, governorate_id=1)
    
    # Duplicate interest categories
    user_interests = [cat_hist, cat_hist, cat_cult]
    
    mock_places = [
        {
            "place_id": 101,
            "name": "Place A",
            "governorate_name": "Cairo",
            "duration": 2,
            "ticket_price_egp": Decimal("100.00"),
            "categories": [cat_hist, cat_cult]
        }
    ]
    
    with patch("journey_planner.recommendation.repositories.UserInterestRepository.get_user_interests", return_value=user_interests), \
         patch("journey_planner.recommendation.repositories.RecommendationPlaceRepository.get_places_with_categories", return_value=mock_places), \
         patch("journey_planner.repositories.GovernorateRepository.get_by_id") as mock_gov_repo:
        
        mock_gov = MagicMock()
        mock_gov.name = "Cairo"
        mock_gov_repo.return_value = mock_gov
        
        response = get_recommendations(req)
        assert response.places[0].overlap_score == 2  # Not 3 (historical counted once)
        assert set(response.places[0].matched_categories) == {"Historical", "Cultural"}
