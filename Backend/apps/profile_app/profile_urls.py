from django.urls import path
from .profile_views import (
    ProfileView,
    NationalitiesView,
    ProfileInterestsView,
    ProfileFavoritesView,
    ProfileWishListView,
    ProfileViewedHistoryView,
    ProfilePictureView,
)

urlpatterns = [
    path('',                            ProfileView.as_view(),              name='profile'),
    path('nationalities/',              NationalitiesView.as_view(),        name='profile-nationalities'),
    path('interests/',                  ProfileInterestsView.as_view(),     name='profile-interests'),

    path('favorites/',                  ProfileFavoritesView.as_view(),     name='profile-favorites'),
    path('favorites/<int:item_id>/',    ProfileFavoritesView.as_view(),     name='profile-favorites-delete'),

    path('wishlist/',                   ProfileWishListView.as_view(),      name='profile-wishlist'),
    path('wishlist/<int:item_id>/',     ProfileWishListView.as_view(),      name='profile-wishlist-delete'),

    path('history/',                    ProfileViewedHistoryView.as_view(), name='profile-history'),
    path('history/<int:place_id>/',     ProfileViewedHistoryView.as_view(), name='profile-history-delete'),

    path('picture/',                    ProfilePictureView.as_view(),       name='profile-picture'),
]
