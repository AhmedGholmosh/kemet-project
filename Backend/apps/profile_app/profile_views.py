from django.db import IntegrityError
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .profile_models import ProfilePicture, ViewedHistory
from ..user_management.models import (
    UserInterest, Favorite, WishList,
    Nationality, 
)
from ..user_management.permissions import IsAuthenticatedAppUser
from .profile_schemas import (
    ProfileSchema, ProfileUpdateSchema,
    NationalitySchema,
    InterestSchema,
    FavoritePlaceSchema, FavoriteEventSchema,
    WishListPlaceSchema, WishListEventSchema,
    ViewedHistorySchema, ProfilePictureSchema,
)


# ─────────────────────────────────────────────
# PROFILE
# ─────────────────────────────────────────────

class ProfileView(APIView):
    """
    GET   /profile/
    PATCH /profile/
    """
    permission_classes = [IsAuthenticatedAppUser]

    def get(self, request):
        user = request.app_user.__class__.objects.select_related(
            'Nationality', 'profile_picture'
        ).get(pk=request.app_user.pk)
        return Response(ProfileSchema(user, context={'request': request}).data, status=status.HTTP_200_OK)

    def patch(self, request):
        schema = ProfileUpdateSchema(request.app_user, data=request.data, partial=True)
        if not schema.is_valid():
            print("Validation Errors:", schema.errors)
            return Response(schema.errors, status=status.HTTP_400_BAD_REQUEST)
        updated_user = schema.save()
        updated_user = updated_user.__class__.objects.select_related(
            'Nationality', 'profile_picture'
        ).get(pk=updated_user.pk)
        return Response(
            {"detail": "Profile updated successfully.",
             "profile": ProfileSchema(updated_user, context={'request': request}).data},
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# NATIONALITIES  (dropdown data — public endpoint)
# ─────────────────────────────────────────────

class NationalitiesView(APIView):
    """
    GET /profile/nationalities/
    Returns all nationalities sorted alphabetically for the dropdown.
    No authentication required.
    """

    def get(self, request):
        nationalities = Nationality.objects.all().order_by('Nationality_Name')
        return Response(
            NationalitySchema(nationalities, many=True).data,
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# INTERESTS
# ─────────────────────────────────────────────

class ProfileInterestsView(APIView):
    """
    GET /profile/interests/
    """
    permission_classes = [IsAuthenticatedAppUser]

    def get(self, request):
        interests = (
            UserInterest.objects
            .filter(User=request.app_user)
            .select_related('Category')
        )
        return Response(InterestSchema(interests, many=True).data, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────
# FAVORITES
# ─────────────────────────────────────────────

class ProfileFavoritesView(APIView):
    """
    GET    /profile/favorites/?type=place|event   (default: place)
    POST   /profile/favorites/                    body: { "place_id": <int> } or { "event_id": <int> }
    DELETE /profile/favorites/<int:item_id>/
    """
    permission_classes = [IsAuthenticatedAppUser]

    def get(self, request):
        entity_type = request.query_params.get('type', 'all')  # default changed to 'all'
        data = {}

        if entity_type in ('all', 'place'):
            place_qs = (
                Favorite.objects
                .filter(User=request.app_user, Place__isnull=False)
                .select_related('Place', 'Place__Location')
                .prefetch_related(
                    'Place__photoplace_set',
                    'Place__placecategory_set__Category',
                )
            )
            data['places'] = FavoritePlaceSchema(place_qs, many=True).data

        if entity_type in ('all', 'event'):
            event_qs = (
                Favorite.objects
                .filter(User=request.app_user, Event__isnull=False)
                .select_related('Event', 'Event__Location')
                .prefetch_related(
                    'Event__photoevent_set',
                    'Event__eventcategory_set__Category',
                )
            )
            data['events'] = FavoriteEventSchema(event_qs, many=True).data

        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):
        place_id = request.data.get('place_id')
        event_id = request.data.get('event_id')

        if not place_id and not event_id:
            return Response(
                {"detail": "place_id or event_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            _, created = Favorite.objects.get_or_create(
                User=request.app_user,
                Place_id=place_id if place_id else None,
                Event_id=event_id if event_id else None,
            )
        except IntegrityError:
            return Response({"detail": "Already in favorites."}, status=status.HTTP_200_OK)

        if not created:
            return Response({"detail": "Already in favorites."}, status=status.HTTP_200_OK)
        return Response({"detail": "Added to favorites."}, status=status.HTTP_201_CREATED)

    def delete(self, request, item_id=None):
        if not item_id:
            return Response({"detail": "item_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        deleted, _ = Favorite.objects.filter(
            User=request.app_user, FavoriteID=item_id
        ).delete()
        if not deleted:
            return Response({"detail": "Entry not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "Removed from favorites."}, status=status.HTTP_204_NO_CONTENT)


# ─────────────────────────────────────────────
# WISH LIST
# ─────────────────────────────────────────────

class ProfileWishListView(APIView):
    """
    GET    /profile/wishlist/?type=place|event   (default: place)
    POST   /profile/wishlist/                    body: { "place_id": <int> } or { "event_id": <int> }
    DELETE /profile/wishlist/<int:item_id>/
    """
    permission_classes = [IsAuthenticatedAppUser]

    def get(self, request):
        entity_type = request.query_params.get('type', 'all')  # default changed to 'all'
        data = {}

        if entity_type in ('all', 'place'):
            place_qs = (
                WishList.objects
                .filter(User=request.app_user, Place__isnull=False)
                .select_related('Place', 'Place__Location')
                .prefetch_related(
                    'Place__photoplace_set',
                    'Place__placecategory_set__Category',
                )
            )
            data['places'] = WishListPlaceSchema(place_qs, many=True).data

        if entity_type in ('all', 'event'):
            event_qs = (
                WishList.objects
                .filter(User=request.app_user, Event__isnull=False)
                .select_related('Event', 'Event__Location')
                .prefetch_related(
                    'Event__photoevent_set',
                    'Event__eventcategory_set__Category',
                )
            )
            data['events'] = WishListEventSchema(event_qs, many=True).data

        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):
        place_id = request.data.get('place_id')
        event_id = request.data.get('event_id')

        if not place_id and not event_id:
            return Response(
                {"detail": "place_id or event_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            _, created = WishList.objects.get_or_create(
                User=request.app_user,
                Place_id=place_id if place_id else None,
                Event_id=event_id if event_id else None,
            )
        except IntegrityError:
            return Response({"detail": "Already in wish list."}, status=status.HTTP_200_OK)

        if not created:
            return Response({"detail": "Already in wish list."}, status=status.HTTP_200_OK)
        return Response({"detail": "Added to wish list."}, status=status.HTTP_201_CREATED)

    def delete(self, request, item_id=None):
        if not item_id:
            return Response({"detail": "item_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        deleted, _ = WishList.objects.filter(
            User=request.app_user, ListID=item_id
        ).delete()
        if not deleted:
            return Response({"detail": "Entry not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "Removed from wish list."}, status=status.HTTP_204_NO_CONTENT)


# ─────────────────────────────────────────────
# VIEWED HISTORY
# ─────────────────────────────────────────────

class ProfileViewedHistoryView(APIView):
    """
    GET    /profile/history/              — last 20 viewed places
    POST   /profile/history/              — record a view  { "place_id": <int> }
    DELETE /profile/history/<place_id>/   — remove one entry
    """
    permission_classes = [IsAuthenticatedAppUser]

    def get(self, request, place_id=None):
        history = (
            ViewedHistory.objects
            .filter(User=request.app_user)
            .select_related('Place', 'Place__Location')
            .prefetch_related(
                'Place__photoplace_set',
                'Place__placecategory_set__Category',
            )
            .order_by('-ViewedAt')[:20]
        )
        return Response(ViewedHistorySchema(history, many=True).data, status=status.HTTP_200_OK)

    def post(self, request, place_id=None):
        pid = request.data.get('place_id')
        if not pid:
            return Response({"detail": "place_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        records = list(ViewedHistory.objects.filter(
            User=request.app_user, 
            Place_id=pid
        ).order_by('-ViewedAt'))

        if records:
            first_record = records[0]
            if len(records) > 1:
                duplicate_ids = [r.pk for r in records[1:]]
                ViewedHistory.objects.filter(pk__in=duplicate_ids).delete()
            
            first_record.ViewedAt = timezone.now()
            first_record.save(update_fields=['ViewedAt'])
        else:
            ViewedHistory.objects.create(
                User=request.app_user,
                Place_id=pid,
                ViewedAt=timezone.now()
            )

        return Response({"detail": "View recorded."}, status=status.HTTP_200_OK)

    def delete(self, request, place_id=None):
        if not place_id:
            return Response({"detail": "place_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        deleted, _ = ViewedHistory.objects.filter(
            User=request.app_user, Place_id=place_id
        ).delete()
        if not deleted:
            return Response({"detail": "Entry not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "Entry removed."}, status=status.HTTP_204_NO_CONTENT)


# ─────────────────────────────────────────────
# PROFILE PICTURE
# ─────────────────────────────────────────────

class ProfilePictureView(APIView):
    """
    POST   /profile/picture/   multipart/form-data  field name: "image"
    DELETE /profile/picture/
    """
    permission_classes = [IsAuthenticatedAppUser]

    ALLOWED_TYPES = {'image/jpeg', 'image/png', 'image/gif', 'image/webp'}
    MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

    def post(self, request):
        image_file = request.FILES.get('image')

        if not image_file:
            return Response(
                {"detail": "No image file provided. Send a file under the field name 'image'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if image_file.content_type not in self.ALLOWED_TYPES:
            return Response(
                {"detail": "Invalid file type. Allowed types: JPEG, PNG, GIF, WEBP."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if image_file.size > self.MAX_SIZE_BYTES:
            return Response(
                {"detail": "File too large. Maximum allowed size is 5 MB."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # If a picture already exists, delete the old file from disk first
        try:
            existing = ProfilePicture.objects.get(User=request.app_user)
            if existing.ImageURL:
                existing.ImageURL.delete(save=False)   # removes file from disk
            existing.ImageURL = image_file
            existing.save()
            pic     = existing
            created = False
        except ProfilePicture.DoesNotExist:
            pic     = ProfilePicture.objects.create(User=request.app_user, ImageURL=image_file)
            created = True

        image_url = request.build_absolute_uri(pic.ImageURL.url)
        return Response(
            {"detail": "Picture updated successfully.", "image_url": image_url},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request):
        try:
            pic = ProfilePicture.objects.get(User=request.app_user)
            if pic.ImageURL:
                pic.ImageURL.delete(save=False)   # removes file from disk
            pic.delete()                          # removes DB row
            return Response({"detail": "Picture deleted."}, status=status.HTTP_204_NO_CONTENT)
        except ProfilePicture.DoesNotExist:
            return Response({"detail": "No picture to delete."}, status=status.HTTP_404_NOT_FOUND)
