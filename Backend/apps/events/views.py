from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.user_management.models import Event
from .serializers import RatingSerializer
from .services import (
    get_event_detail,
    rate_event,
    toggle_favourite,
    toggle_wishlist,
)


# ─────────────────────────────────────────────
# EVENT DETAIL  (public — no login required)
# ─────────────────────────────────────────────

class EventDetailView(APIView):
    """
    GET /events/{event_id}/
    Returns all data for the Event detail page.
    Works for unauthenticated users too (user-specific flags will be False/null).
    """

    def get(self, request, event_id):
        try:
            data = get_event_detail(event_id, user=request.app_user)
            return Response(data, status=status.HTTP_200_OK)
        except Event.DoesNotExist:
            return Response(
                {'detail': 'Event not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


# ─────────────────────────────────────────────
# RATE EVENT  (login required)
# ─────────────────────────────────────────────

class RateEventView(APIView):
    """
    POST /events/{event_id}/rate/
    Body: { "rating": 4 }   (integer 1–5)

    Submits or updates the logged-in user's rating for this event.
    Returns the updated average and total reviews count.
    """

    def post(self, request, event_id):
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
            result = rate_event(user, event_id, serializer.validated_data['rating'])
            return Response(result, status=status.HTTP_200_OK)
        except Event.DoesNotExist:
            return Response(
                {'detail': 'Event not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


# ─────────────────────────────────────────────
# FAVOURITE  (login required, toggle)
# ─────────────────────────────────────────────

class FavouriteEventView(APIView):
    """
    POST /events/{event_id}/favourite/
    No body needed.

    Toggles this event in the user's favourites list.
    Returns { "favourited": true/false, "detail": "..." }
    """

    def post(self, request, event_id):
        user = request.app_user
        if not user:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            result = toggle_favourite(user, event_id)
            return Response(result, status=status.HTTP_200_OK)
        except Event.DoesNotExist:
            return Response(
                {'detail': 'Event not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )


# ─────────────────────────────────────────────
# WISHLIST  (login required, toggle)
# ─────────────────────────────────────────────

class WishlistEventView(APIView):
    """
    POST /events/{event_id}/wishlist/
    No body needed.

    Toggles this event in the user's wishlist.
    Returns { "wishlisted": true/false, "detail": "..." }
    """

    def post(self, request, event_id):
        user = request.app_user
        if not user:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            result = toggle_wishlist(user, event_id)
            return Response(result, status=status.HTTP_200_OK)
        except Event.DoesNotExist:
            return Response(
                {'detail': 'Event not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )
