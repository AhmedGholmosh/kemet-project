from django.urls import path
from .views import (
    GovernorateListView,
    AreaListView,
    CategoryListView,
    TopRatedView,
    SearchView,
    PlaceDetailView,
    EventDetailView,
    EventSliderView,
    TestimonialsView,
)

urlpatterns = [
    # ── Filter dropdowns (hero search bar) ───────────────────────────
    path('governorates/',          GovernorateListView.as_view(), name='explore-governorates'),
    path('areas/',                 AreaListView.as_view(),        name='explore-areas'),
    path('categories/',            CategoryListView.as_view(),    name='explore-categories'),

    # ── Featured Tours slider (with governorate tab filter) ───────────
    path('top-rated/',             TopRatedView.as_view(),        name='explore-top-rated'),

    # ── Search results (hero filter + navbar text search) ─────────────
    path('search/',                SearchView.as_view(),          name='explore-search'),

    # ── Detail pages ──────────────────────────────────────────────────
    path('places/<int:place_id>/', PlaceDetailView.as_view(),     name='explore-place-detail'),
    path('events/slider/',         EventSliderView.as_view(),     name='explore-event-slider'),
    path('events/<int:event_id>/', EventDetailView.as_view(),     name='explore-event-detail'),

    # ── Testimonials — "Love From Our Clients" section ────────────────
    path('testimonials/',          TestimonialsView.as_view(),    name='explore-testimonials'),
]
