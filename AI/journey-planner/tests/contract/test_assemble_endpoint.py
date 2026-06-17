import json
from decimal import Decimal
import datetime
from unittest.mock import patch
import pytest
from django.test import Client

from journey_planner.assembly.models import ItineraryResponse, SummaryDTO, JourneyDayDTO, JourneyPlaceDTO, FallbackTrace, Warning
from journey_planner.ranking.models import ScoreComponent

def test_assemble_endpoint_success():
    client = Client()
    
    # 1. Mock payload
    payload = {
        "budget_journey": 6000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2, 5],
        "places_per_day": 3
    }
    
    # 2. Mock ItineraryResponse to return from service
    mock_score_comps = [
        ScoreComponent(name="category", weight=0.5, raw_score=1.0, weighted_score=0.5),
        ScoreComponent(name="budget", weight=0.25, raw_score=0.96, weighted_score=0.24),
        ScoreComponent(name="hours", weight=0.15, raw_score=1.0, weighted_score=0.15),
        ScoreComponent(name="duration", weight=0.10, raw_score=0.92, weighted_score=0.092)
    ]
    
    mock_place = JourneyPlaceDTO(
        place_id=42,
        name="Egyptian Museum",
        governorate_name="Cairo",
        ticket_price_egp=Decimal('200.00'),
        duration_hours=3,
        total_score=0.882,
        visit_start=datetime.time(9, 0),
        score_components=mock_score_comps,
        reason_summary="Rank 1: Egyptian Museum scored 0.882"
    )
    
    mock_days = [
        JourneyDayDTO(
            day_number=1,
            date=datetime.date(2026, 6, 1),
            places=[mock_place]
        )
    ]
    
    mock_response = ItineraryResponse(
        summary=SummaryDTO(
            total_days=4,
            total_places=1,
            total_ticket_cost_egp=Decimal('200.00'),
            has_shortage=False
        ),
        days=mock_days,
        warnings=[],
        fallback_trace=[]
    )
    
    # 3. Request under patch of service and validator db checks
    with patch('journey_planner.assembly.views.assemble_itinerary', return_value=mock_response) as mock_service, \
         patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
             
        response = client.post(
            '/api/v1/journey/assemble/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        
        res_data = response.json()
        assert "summary" in res_data
        assert res_data["summary"]["total_days"] == 4
        assert res_data["summary"]["total_places"] == 1
        # Decimal must be serialized as string/decimal
        assert res_data["summary"]["total_ticket_cost_egp"] == "200.00"
        assert res_data["summary"]["has_shortage"] is False
        
        assert "days" in res_data
        assert len(res_data["days"]) == 1
        day1 = res_data["days"][0]
        assert day1["day_number"] == 1
        assert day1["date"] == "2026-06-01"
        assert len(day1["places"]) == 1
        
        p1 = day1["places"][0]
        assert p1["place_id"] == 42
        assert p1["name"] == "Egyptian Museum"
        assert p1["governorate_name"] == "Cairo"
        assert p1["ticket_price_egp"] == "200.00"
        assert p1["duration_hours"] == 3
        assert p1["total_score"] == 0.882
        assert p1["visit_start"] == "09:00:00"
        assert p1["reason_summary"] == "Rank 1: Egyptian Museum scored 0.882"
        
        assert "warnings" in res_data
        assert res_data["warnings"] == []
        
        assert "fallback_trace" in res_data
        assert res_data["fallback_trace"] == []
        
        # Verify the service was called
        mock_service.assert_called_once()
        called_req = mock_service.call_args[0][0]
        assert called_req.budget_journey == Decimal('6000.00')
        assert called_req.governorate_id == 1

def test_assemble_endpoint_shortage():
    client = Client()
    
    payload = {
        "budget_journey": 100.00, # low budget
        "start_date": "2026-06-01",
        "end_date": "2026-06-02",
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    mock_response = ItineraryResponse(
        summary=SummaryDTO(
            total_days=2,
            total_places=1,
            total_ticket_cost_egp=Decimal('100.00'),
            has_shortage=True
        ),
        days=[
            JourneyDayDTO(
                day_number=1,
                date=datetime.date(2026, 6, 1),
                places=[
                    JourneyPlaceDTO(
                        place_id=1,
                        name="Cheap Place",
                        governorate_name="Cairo",
                        ticket_price_egp=Decimal('100.00'),
                        duration_hours=2,
                        total_score=0.9,
                        score_components=[],
                        reason_summary="Cheap",
                        visit_start=datetime.time(9, 0)
                    )
                ]
            ),
            JourneyDayDTO(
                day_number=2,
                date=datetime.date(2026, 6, 2),
                places=[]
            )
        ],
        warnings=[
            Warning(type='shortage', day_number=1, place_name=None, deficit=2),
            Warning(type='shortage', day_number=2, place_name=None, deficit=3)
        ],
        fallback_trace=[]
    )
    
    with patch('journey_planner.assembly.views.assemble_itinerary', return_value=mock_response) as mock_service, \
         patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
             
        response = client.post(
            '/api/v1/journey/assemble/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        res_data = response.json()
        
        assert res_data["summary"]["has_shortage"] is True
        assert len(res_data["warnings"]) == 2
        assert res_data["warnings"][0]["type"] == "shortage"
        assert res_data["warnings"][0]["day_number"] == 1
        assert res_data["warnings"][0]["deficit"] == 2
        assert res_data["warnings"][0]["place_name"] is None
        
        assert res_data["warnings"][1]["type"] == "shortage"
        assert res_data["warnings"][1]["day_number"] == 2
        assert res_data["warnings"][1]["deficit"] == 3
        assert res_data["warnings"][1]["place_name"] is None

def test_assemble_endpoint_missing_fields():
    client = Client()
    # Missing budget_journey, start_date, end_date
    payload = {
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        response = client.post(
            '/api/v1/journey/assemble/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        assert response.status_code == 400
        res_data = response.json()
        assert "error" in res_data
        assert "details" in res_data
        assert "budget_journey" in res_data["details"]
        assert "start_date" in res_data["details"]
        assert "end_date" in res_data["details"]

def test_assemble_endpoint_extra_fields_ignored():
    client = Client()
    # Extra field "extra_option" should be ignored
    payload = {
        "budget_journey": 6000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2, 5],
        "places_per_day": 3,
        "extra_option": "should_be_ignored"
    }
    
    mock_response = ItineraryResponse(
        summary=SummaryDTO(
            total_days=4,
            total_places=0,
            total_ticket_cost_egp=Decimal('0.00'),
            has_shortage=True
        ),
        days=[],
        warnings=[],
        fallback_trace=[]
    )
    
    with patch('journey_planner.assembly.views.assemble_itinerary', return_value=mock_response), \
         patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        response = client.post(
            '/api/v1/journey/assemble/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        # Should succeed because extra field is ignored by validator/view
        assert response.status_code == 200

def test_assemble_endpoint_malformed_json():
    client = Client()
    # Sending malformed JSON string (unclosed brace)
    payload_str = '{"budget_journey": 6000.00'
    
    response = client.post(
        '/api/v1/journey/assemble/',
        data=payload_str,
        content_type='application/json'
    )
    assert response.status_code == 400
    res_data = response.json()
    assert res_data["error"] == "Malformed JSON payload"

def test_assemble_endpoint_too_many_categories():
    client = Client()
    # Enforce: 1 <= len(interest_category_ids) <= 3. 4 elements should be rejected
    payload = {
        "budget_journey": 6000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [1, 2, 3, 4], # 4 categories
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        response = client.post(
            '/api/v1/journey/assemble/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        assert response.status_code == 400
        res_data = response.json()
        assert "error" in res_data
        assert "interest_category_ids" in res_data["details"]


