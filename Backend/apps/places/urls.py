from django.urls import path
from .views import (
    PlaceDetailView,
    RatePlaceView,
    FavouritePlaceView,
    WishlistPlaceView,
)

urlpatterns = [
    path('<int:place_id>/',           PlaceDetailView.as_view(),   name='place-detail'),
    path('<int:place_id>/rate/',      RatePlaceView.as_view(),     name='place-rate'),
    path('<int:place_id>/favourite/', FavouritePlaceView.as_view(), name='place-favourite'),
    path('<int:place_id>/wishlist/',  WishlistPlaceView.as_view(),  name='place-wishlist'),
]
