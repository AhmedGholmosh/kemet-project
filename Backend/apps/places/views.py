from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.user_management.models import Place
from .serializers import RatingSerializer
from .services import (
    get_place_detail,
    rate_place,
    toggle_favourite,
    toggle_wishlist,
)


# ─────────────────────────────────────────────
# PLACE DETAIL  (public — no login required)
# ─────────────────────────────────────────────

class PlaceDetailView(APIView):
    """
    GET /places/{place_id}/
    Returns all data for the Place detail page.
    Works for unauthenticated users too (user-specific flags will be False/null).
    """

    def get(self, request, place_id):
        try:
            data = get_place_detail(place_id, user=request.app_user)
            return Response(data, status=status.HTTP_200_OK)
        except Place.DoesNotExist:
            return Response(
                {'detail': 'Place not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


# ─────────────────────────────────────────────
# RATE PLACE  (login required)
# ─────────────────────────────────────────────

class RatePlaceView(APIView):
    """
    POST /places/{place_id}/rate/
    Body: { "rating": 4 }   (integer 1–5)

    Submits or updates the logged-in user's rating for this place.
    Returns the updated average and total reviews count.
    """

    def post(self, request, place_id):
        user = request.app_user
        if not user:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = RatingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            result = rate_place(user, place_id, serializer.validated_data['rating'])
            return Response(result, status=status.HTTP_200_OK)
        except Place.DoesNotExist:
            return Response(
                {'detail': 'Place not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


# ─────────────────────────────────────────────
# FAVOURITE  (login required, toggle)
# ─────────────────────────────────────────────

class FavouritePlaceView(APIView):
    """
    POST /places/{place_id}/favourite/
    No body needed.

    Toggles this place in the user's favourites list.
    Returns { "favourited": true/false, "detail": "..." }
    """

    def post(self, request, place_id):
        user = request.app_user
        if not user:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            result = toggle_favourite(user, place_id)
            return Response(result, status=status.HTTP_200_OK)
        except Place.DoesNotExist:
            return Response(
                {'detail': 'Place not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


# ─────────────────────────────────────────────
# WISHLIST  (login required, toggle)
# ─────────────────────────────────────────────

class WishlistPlaceView(APIView):
    """
    POST /places/{place_id}/wishlist/
    No body needed.

    Toggles this place in the user's wishlist.
    Returns { "wishlisted": true/false, "detail": "..." }
    """

    def post(self, request, place_id):
        user = request.app_user
        if not user:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            result = toggle_wishlist(user, place_id)
            return Response(result, status=status.HTTP_200_OK)
        except Place.DoesNotExist:
            return Response(
                {'detail': 'Place not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )
