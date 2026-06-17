import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from journey_planner.assembly.validators import validate_journey_request
from journey_planner.assembly.service import assemble_itinerary
from journey_planner.assembly.models import ItineraryResponse
import dataclasses
from decimal import Decimal
import datetime

def _serialize_value(val):
    if isinstance(val, Decimal):
        return f"{val:.2f}"
    elif isinstance(val, (datetime.date, datetime.time)):
        return val.isoformat()
    elif isinstance(val, list):
        return [_serialize_value(item) for item in val]
    elif isinstance(val, dict):
        return {k: _serialize_value(v) for k, v in val.items()}
    elif dataclasses.is_dataclass(val):
        return _serialize_value(dataclasses.asdict(val))
    else:
        return val

def _serialize_itinerary(response: ItineraryResponse) -> dict:
    return _serialize_value(response)

def _cors(response):
    """Add permissive CORS headers for local development."""
    response["Access-Control-Allow-Origin"] = "*"
    response["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    response["Access-Control-Allow-Headers"] = "Content-Type"
    return response

@csrf_exempt
def assemble_journey_view(request):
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

    req_dto, errors = validate_journey_request(data)
    if errors:
        return _cors(JsonResponse({
            "error": "Journey request validation failed",
            "details": errors
        }, status=400))

    itinerary = assemble_itinerary(req_dto)
    serialized = _serialize_itinerary(itinerary)
    return _cors(JsonResponse(serialized))
