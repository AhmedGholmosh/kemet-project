# Thin dispatcher delegating to the assembly sub-package
from journey_planner.assembly.views import assemble_journey_view
from django.http import JsonResponse

def api_root_view(request):
    """GET /api/v1/ — return list of available endpoints."""
    if request.method == 'OPTIONS':
        response = JsonResponse({}, status=204)
    elif request.method != 'GET':
        response = JsonResponse({"error": "Method Not Allowed"}, status=405)
    else:
        response = JsonResponse({
            "message": "Welcome to the Kemet Journey Planner API",
            "version": "v1",
            "endpoints": {
                "governorates": {
                    "url": "/api/v1/governorates/",
                    "method": "GET",
                    "description": "Retrieve list of all available Egyptian governorates"
                },
                "categories": {
                    "url": "/api/v1/categories/",
                    "method": "GET",
                    "description": "Retrieve list of all historical/cultural interest categories"
                },
                "journey_assemble": {
                    "url": "/api/v1/journey/assemble/",
                    "method": "POST",
                    "description": "Assemble a cohesive, multi-day, budget-bound, category-ranked travel itinerary"
                },
                "recommendations": {
                    "url": "/api/v1/recommendations/",
                    "method": "POST",
                    "description": "Get weighted category & budget-matched recommendations for places to visit"
                }
            }
        })
    response["Access-Control-Allow-Origin"] = "*"
    response["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response["Access-Control-Allow-Headers"] = "Content-Type"
    return response


from pathlib import Path
from django.http import HttpResponse

def ui_test_view(request):
    """Serve the ui_test.html file directly at the root path."""
    html_path = Path(__file__).resolve().parent.parent / 'ui_test.html'
    try:
        with open(html_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return HttpResponse(content, content_type='text/html')
    except IOError:
        return HttpResponse("ui_test.html file not found in project root.", status=404)


