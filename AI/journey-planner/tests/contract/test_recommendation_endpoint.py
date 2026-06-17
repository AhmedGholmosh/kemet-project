import json
from unittest.mock import patch, MagicMock
from django.test import Client
import pytest

from journey_planner.recommendation.models import RecommendationResponse, RecommendedPlaceDTO

def test_recommendation_endpoint_success():
    client = Client()
    payload = {
        "user_id": 1,
        "governorate_id": 1
    }
    
    mock_places = [
        RecommendedPlaceDTO(
            place_id=17,
            name="Egyptian Museum",
            governorate_name="Cairo",
            ticket_price_egp="200.00",
            duration_hours=3,
            overlap_score=3,
            matched_categories=["Historical", "Cultural", "Arts"]
        )
    ]
    
    mock_response = RecommendationResponse(
        user_id=1,
        governorate_id=1,
        governorate_name="Cairo",
        user_interests=["Historical", "Cultural", "Arts"],
        total_places=1,
        places=mock_places
    )
    
    with patch("journey_planner.recommendation.views.get_recommendations", return_value=mock_response) as mock_service, \
         patch("journey_planner.recommendation.views.validate_recommendation_request", return_value={}) as mock_validator:
         
        response = client.post(
            "/api/v1/recommendations/",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        assert response["Access-Control-Allow-Origin"] == "*"
        assert "POST" in response["Access-Control-Allow-Methods"]
        
        res_data = response.json()
        assert res_data["user_id"] == 1
        assert res_data["governorate_id"] == 1
        assert res_data["governorate_name"] == "Cairo"
        assert res_data["user_interests"] == ["Historical", "Cultural", "Arts"]
        assert res_data["total_places"] == 1
        assert len(res_data["places"]) == 1
        
        place = res_data["places"][0]
        assert place["place_id"] == 17
        assert place["name"] == "Egyptian Museum"
        assert place["governorate_name"] == "Cairo"
        assert place["ticket_price_egp"] == "200.00"
        assert place["duration_hours"] == 3
        assert place["overlap_score"] == 3
        assert place["matched_categories"] == ["Historical", "Cultural", "Arts"]

def test_recommendation_endpoint_empty_places():
    client = Client()
    payload = {
        "user_id": 1,
        "governorate_id": 2
    }
    
    mock_response = RecommendationResponse(
        user_id=1,
        governorate_id=2,
        governorate_name="Giza",
        user_interests=["Historical"],
        total_places=0,
        places=[]
    )
    
    with patch("journey_planner.recommendation.views.get_recommendations", return_value=mock_response), \
         patch("journey_planner.recommendation.views.validate_recommendation_request", return_value={}):
         
        response = client.post(
            "/api/v1/recommendations/",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        res_data = response.json()
        assert res_data["total_places"] == 0
        assert res_data["places"] == []

def test_recommendation_endpoint_get_rejected():
    client = Client()
    response = client.get("/api/v1/recommendations/")
    assert response.status_code == 405
    res_data = response.json()
    assert res_data["error"] == "Method Not Allowed"
    assert response["Access-Control-Allow-Origin"] == "*"

def test_recommendation_endpoint_malformed_json():
    client = Client()
    response = client.post(
        "/api/v1/recommendations/",
        data="{'user_id': 1",
        content_type="application/json"
    )
    assert response.status_code == 400
    res_data = response.json()
    assert res_data["error"] == "Malformed JSON payload"
    assert response["Access-Control-Allow-Origin"] == "*"

def test_recommendation_endpoint_wrong_content_type():
    client = Client()
    response = client.post(
        "/api/v1/recommendations/",
        data="user_id=1&governorate_id=1",
        content_type="application/x-www-form-urlencoded"
    )
    assert response.status_code == 400
    res_data = response.json()
    assert res_data["error"] == "Content-Type must be application/json"
    assert response["Access-Control-Allow-Origin"] == "*"

def test_recommendation_endpoint_validation_errors():
    client = Client()
    payload = {
        "user_id": 999,
        "governorate_id": 999
    }
    
    mock_errors = {
        "user_id": ["User with ID 999 does not exist"],
        "governorate_id": ["Governorate with ID 999 does not exist"]
    }
    
    with patch("journey_planner.recommendation.views.validate_recommendation_request", return_value=mock_errors):
        response = client.post(
            "/api/v1/recommendations/",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        assert response["Access-Control-Allow-Origin"] == "*"
        
        res_data = response.json()
        assert res_data["error"] == "Recommendation request validation failed"
        assert "details" in res_data
        assert res_data["details"]["user_id"] == ["User with ID 999 does not exist"]
        assert res_data["details"]["governorate_id"] == ["Governorate with ID 999 does not exist"]
