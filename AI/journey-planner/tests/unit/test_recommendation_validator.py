from unittest.mock import patch
import pytest

from journey_planner.recommendation.validators import validate_recommendation_request

def test_missing_fields():
    data = {}
    errors = validate_recommendation_request(data)
    assert "user_id" in errors
    assert errors["user_id"] == ["This field is required"]
    assert "governorate_id" in errors
    assert errors["governorate_id"] == ["This field is required"]

def test_non_integer_types():
    data = {
        "user_id": "abc",
        "governorate_id": 1.5
    }
    errors = validate_recommendation_request(data)
    assert "user_id" in errors
    assert errors["user_id"] == ["Must be a positive integer"]
    assert "governorate_id" in errors
    assert errors["governorate_id"] == ["Must be a positive integer"]

def test_negative_integers():
    data = {
        "user_id": -5,
        "governorate_id": 0
    }
    errors = validate_recommendation_request(data)
    assert "user_id" in errors
    assert errors["user_id"] == ["Must be a positive integer"]
    assert "governorate_id" in errors
    assert errors["governorate_id"] == ["Must be a positive integer"]

@patch("journey_planner.recommendation.validators.User.objects.filter")
@patch("journey_planner.recommendation.validators.Governorate.objects.filter")
@patch("journey_planner.recommendation.validators.UserInterest.objects.filter")
def test_non_existent_records(mock_interest, mock_gov, mock_user):
    # Mocking exists() calls
    mock_user.return_value.exists.return_value = False
    mock_gov.return_value.exists.return_value = False
    mock_interest.return_value.exists.return_value = False
    
    data = {
        "user_id": 999,
        "governorate_id": 999
    }
    
    errors = validate_recommendation_request(data)
    assert "user_id" in errors
    assert errors["user_id"] == ["User with ID 999 does not exist"]
    assert "governorate_id" in errors
    assert errors["governorate_id"] == ["Governorate with ID 999 does not exist"]

@patch("journey_planner.recommendation.validators.User.objects.filter")
@patch("journey_planner.recommendation.validators.Governorate.objects.filter")
@patch("journey_planner.recommendation.validators.UserInterest.objects.filter")
def test_user_with_no_interests(mock_interest, mock_gov, mock_user):
    mock_user.return_value.exists.return_value = True
    mock_gov.return_value.exists.return_value = True
    mock_interest.return_value.exists.return_value = False
    
    data = {
        "user_id": 1,
        "governorate_id": 1
    }
    
    errors = validate_recommendation_request(data)
    assert "user_id" in errors
    assert errors["user_id"] == ["User has no saved interests. Please add interests before requesting recommendations."]
    assert "governorate_id" not in errors

@patch("journey_planner.recommendation.validators.User.objects.filter")
@patch("journey_planner.recommendation.validators.Governorate.objects.filter")
@patch("journey_planner.recommendation.validators.UserInterest.objects.filter")
def test_valid_request(mock_interest, mock_gov, mock_user):
    mock_user.return_value.exists.return_value = True
    mock_gov.return_value.exists.return_value = True
    mock_interest.return_value.exists.return_value = True
    
    data = {
        "user_id": 1,
        "governorate_id": 1
    }
    
    errors = validate_recommendation_request(data)
    assert errors == {}
