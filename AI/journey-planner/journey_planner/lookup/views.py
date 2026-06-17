from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from journey_planner.models import Governorate, Category


def _cors(response):
    """Add permissive CORS headers for local development."""
    response["Access-Control-Allow-Origin"] = "*"
    response["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@csrf_exempt
def list_governorates_view(request):
    """GET /api/v1/governorates/ — return all governorates ordered by name."""
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}, status=204))

    if request.method != 'GET':
        return _cors(JsonResponse({"error": "Method Not Allowed"}, status=405))

    governorates = Governorate.objects.all().order_by('name')
    data = [
        {"governorate_id": g.governorate_id, "name": g.name}
        for g in governorates
    ]
    return _cors(JsonResponse({"governorates": data}))


@csrf_exempt
def list_categories_view(request):
    """GET /api/v1/categories/ — return all interest categories ordered by name."""
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}, status=204))

    if request.method != 'GET':
        return _cors(JsonResponse({"error": "Method Not Allowed"}, status=405))

    categories = Category.objects.all().order_by('name')
    data = [
        {"category_id": c.category_id, "name": c.name}
        for c in categories
    ]
    return _cors(JsonResponse({"categories": data}))
