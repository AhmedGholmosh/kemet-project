import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from journey_planner.recommendation.validators import validate_recommendation_request
from journey_planner.recommendation.service import get_recommendations
from journey_planner.recommendation.models import RecommendationRequest
from journey_planner.assembly.views import _serialize_value

def _cors(response):
    """Add permissive CORS headers for local development."""
    response["Access-Control-Allow-Origin"] = "*"
    response["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    response["Access-Control-Allow-Headers"] = "Content-Type"
    return response

@csrf_exempt
def recommend_places_view(request):
    # Handle CORS preflight from browser
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}, status=204))

    if request.method != 'POST':
        return _cors(JsonResponse({"error": "Method Not Allowed"}, status=405))

    content_type = request.META.get('CONTENT_TYPE', '')
    if 'application/json' not in content_type:
        return _cors(JsonResponse({"error": "Content-Type must be application/json"}, status=400))

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return _cors(JsonResponse({"error": "Malformed JSON payload"}, status=400))

    if not isinstance(data, dict):
        return _cors(JsonResponse({"error": "JSON payload must be an object"}, status=400))

    errors = validate_recommendation_request(data)
    if errors:
        return _cors(JsonResponse({
            "error": "Recommendation request validation failed",
            "details": errors
        }, status=400))

    # Construct request DTO
    req_dto = RecommendationRequest(
        user_id=data["user_id"],
        governorate_id=data["governorate_id"]
    )
    
    response_dto = get_recommendations(req_dto)
    serialized = _serialize_value(response_dto)
    return _cors(JsonResponse(serialized))
