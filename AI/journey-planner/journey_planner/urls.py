from django.urls import path
from .views import assemble_journey_view, api_root_view
from .recommendation.views import recommend_places_view
from .lookup.views import list_governorates_view, list_categories_view

urlpatterns = [
    path('', api_root_view, name='api-root'),
    path('journey/assemble/', assemble_journey_view, name='journey-assemble'),
    path('recommendations/', recommend_places_view, name='recommendations'),
    path('governorates/', list_governorates_view, name='governorates-list'),
    path('categories/', list_categories_view, name='categories-list'),
]

