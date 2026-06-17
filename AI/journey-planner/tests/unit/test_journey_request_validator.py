from decimal import Decimal
import datetime
from unittest.mock import patch
import pytest

from journey_planner.assembly.validators import validate_journey_request
from journey_planner.assembly.models import JourneyRequest

def test_validator_valid_payload():
    payload = {
        "budget_journey": 6000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2, 5],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True) as mock_gov, \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True) as mock_cat:
        
        request, errors = validate_journey_request(payload)
        
        assert errors == {}
        assert request is not None
        assert isinstance(request, JourneyRequest)
        assert request.budget_journey == Decimal('6000.00')
        assert request.start_date == datetime.date(2026, 6, 1)
        assert request.end_date == datetime.date(2026, 6, 4)
        assert request.journey_days == 4
        assert request.governorate_id == 1
        assert request.interest_category_ids == [2, 5]
        assert request.places_per_day == 3
        
        mock_gov.assert_called_once_with(1)
        assert mock_cat.call_count == 2

def test_validator_missing_fields():
    payload = {}
    request, errors = validate_journey_request(payload)
    assert request is None
    assert "budget_journey" in errors
    assert "start_date" in errors
    assert "end_date" in errors
    assert "governorate_id" in errors
    assert "interest_category_ids" in errors
    assert "places_per_day" in errors

def test_validator_invalid_budget():
    payload = {
        "budget_journey": 0,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "budget_journey" in errors
        assert errors["budget_journey"] == ["Must be greater than zero."]

def test_validator_negative_budget():
    payload = {
        "budget_journey": -100.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "budget_journey" in errors
        assert errors["budget_journey"] == ["Must be greater than zero."]

def test_validator_inverted_dates():
    payload = {
        "budget_journey": 1000.00,
        "start_date": "2026-06-04",
        "end_date": "2026-06-01",
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "start_date" in errors
        assert errors["start_date"] == ["start_date must not be after end_date."]

def test_validator_span_exceeds_7_days():
    payload = {
        "budget_journey": 1000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-09", # 9 days span
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "journey_days" in errors
        assert "Journey duration must be between 1 and 7 days. Got 9 days." in errors["journey_days"][0]

def test_validator_places_per_day_zero():
    payload = {
        "budget_journey": 1000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2],
        "places_per_day": 0
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "places_per_day" in errors
        assert errors["places_per_day"] == ["Must be greater than zero."]

def test_validator_governorate_not_exists():
    payload = {
        "budget_journey": 1000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 99,
        "interest_category_ids": [2],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=False), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "governorate_id" in errors
        assert errors["governorate_id"] == ["Governorate with id 99 does not exist."]

def test_validator_categories_empty_or_too_many():
    # Empty categories
    payload = {
        "budget_journey": 1000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [],
        "places_per_day": 3
    }
    
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "interest_category_ids" in errors
        assert errors["interest_category_ids"] == ["Must contain between 1 and 3 categories."]

    # Too many categories
    payload["interest_category_ids"] = [1, 2, 3, 4]
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', return_value=True):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "interest_category_ids" in errors
        assert errors["interest_category_ids"] == ["Must contain between 1 and 3 categories."]

def test_validator_category_not_exists():
    payload = {
        "budget_journey": 1000.00,
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "governorate_id": 1,
        "interest_category_ids": [2, 99],
        "places_per_day": 3
    }
    
    def exists_side_effect(cid):
        return cid == 2
        
    with patch('journey_planner.repositories.GovernorateRepository.exists', return_value=True), \
         patch('journey_planner.repositories.CategoryRepository.exists', side_effect=exists_side_effect):
        request, errors = validate_journey_request(payload)
        assert request is None
        assert "interest_category_ids" in errors
        assert errors["interest_category_ids"] == ["Category with id 99 does not exist."]
