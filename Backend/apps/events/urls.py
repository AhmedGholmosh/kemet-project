from django.urls import path
from .views import (
    EventDetailView,
    RateEventView,
    FavouriteEventView,
    WishlistEventView,
)

urlpatterns = [
    path('<int:event_id>/',           EventDetailView.as_view(),   name='event-detail'),
    path('<int:event_id>/rate/',      RateEventView.as_view(),     name='event-rate'),
    path('<int:event_id>/favourite/', FavouriteEventView.as_view(), name='event-favourite'),
    path('<int:event_id>/wishlist/',  WishlistEventView.as_view(),  name='event-wishlist'),
]
