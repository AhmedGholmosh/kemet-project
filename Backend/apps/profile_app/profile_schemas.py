from rest_framework import serializers
from .profile_models import ProfilePicture, ViewedHistory
# pyrefly: ignore [missing-import]
from ..user_management.models import (
    User, Favorite, WishList, UserInterest,
    Nationality,  
)


# ─────────────────────────────────────────────
# NATIONALITY  (for dropdown list)
# ─────────────────────────────────────────────

class NationalitySchema(serializers.ModelSerializer):
    class Meta:
        model  = Nationality
        fields = ['NationalityID', 'Nationality_Name']


# ─────────────────────────────────────────────
# PROFILE
# ─────────────────────────────────────────────

class ProfileSchema(serializers.ModelSerializer):
    age              = serializers.SerializerMethodField()
    picture_url      = serializers.SerializerMethodField()
    username         = serializers.CharField(source='Username', read_only=True)
    first_name       = serializers.CharField(source='First_Name', read_only=True)
    last_name        = serializers.CharField(source='Last_Name', read_only=True)
    email            = serializers.EmailField(source='Email', read_only=True)
    birth_date       = serializers.CharField(source='BirthDate', read_only=True)
    nationality_id   = serializers.IntegerField(source='Nationality_id', read_only=True)
    nationality_name = serializers.SerializerMethodField()

    class Meta:
        model  = User
        fields = [
            'pk', 'username', 'first_name', 'last_name',
            'email', 'birth_date', 'nationality_id', 'nationality_name',
            'age', 'picture_url',
        ]

    def get_age(self, obj):
        return obj.age

    def get_picture_url(self, obj):
        pic = getattr(obj, 'profile_picture', None)
        if not pic or not pic.ImageURL:
            return None
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(pic.ImageURL.url)
        return pic.ImageURL.url

    def get_nationality_name(self, obj):
        """Return nationality name via FK — no extra query if select_related used."""
        if obj.Nationality_id is None:
            return None
        try:
            return obj.Nationality.Nationality_Name
        except Exception:
            return None


class ProfileUpdateSchema(serializers.ModelSerializer):
    """PATCH /profile/ — partial update."""

    username       = serializers.CharField(source='Username', required=False)
    first_name     = serializers.CharField(source='First_Name', required=False)
    last_name      = serializers.CharField(source='Last_Name', required=False)
    birth_date     = serializers.CharField(source='BirthDate', required=False)
    nationality_id = serializers.IntegerField(
        source='Nationality_id', required=False, allow_null=True
    )

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'birth_date', 'nationality_id']

    def validate_first_name(self, value):
        if len(value) < 2:
            raise serializers.ValidationError("First name must be at least 2 characters.")
        return value

    def validate_last_name(self, value):
        if len(value) < 2:
            raise serializers.ValidationError("Last name must be at least 2 characters.")
        return value

    def validate_username(self, value):
        from ..user_management.validators import validate_username
        from ..user_management.models import User
        from django.core.exceptions import ValidationError as DjangoValidationError

        # Apply the same rules as signup: min 6 chars, 1 uppercase, no spaces
        try:
            validate_username(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message)

        # Check uniqueness but exclude the current user so they can keep their own username
        qs = User.objects.filter(Username=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This username is already taken.")

        return value

    def validate_nationality_id(self, value):
        if value is not None:
            from ..user_management.models import Nationality
            if not Nationality.objects.filter(pk=value).exists():
                raise serializers.ValidationError("Invalid nationality selected.")
        return value

    def update(self, instance, validated_data):
        nat_id = validated_data.pop('Nationality_id', ...)
        if nat_id is not ...:
            instance.Nationality_id = nat_id
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        return instance


# ─────────────────────────────────────────────
# INTERESTS
# ─────────────────────────────────────────────

class InterestSchema(serializers.ModelSerializer):
    CategoryID = serializers.IntegerField(source='Category_id', read_only=True)
    Name       = serializers.CharField(source='Category.Name',  read_only=True)

    class Meta:
        model  = UserInterest
        fields = ['CategoryID', 'Name']


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _get_place_categories(place_obj):
    """Return list of category names for a Place."""
    return list(
        place_obj.placecategory_set
        .select_related('Category')
        .values_list('Category__Name', flat=True)
    )


def _get_event_categories(event_obj):
    """Return list of category names for an Event."""
    return list(
        event_obj.eventcategory_set
        .select_related('Category')
        .values_list('Category__Name', flat=True)
    )


# ─────────────────────────────────────────────
# FAVORITES  (FAVORITE table — PlaceID + EventID)
# ─────────────────────────────────────────────

class FavoritePlaceSchema(serializers.ModelSerializer):
    place_id         = serializers.IntegerField(source='Place.PlaceID',       read_only=True)
    place_name       = serializers.CharField(source='Place.Name',             read_only=True)
    place_rating     = serializers.DecimalField(source='Place.AverageRating',
                                                max_digits=3, decimal_places=2,
                                                read_only=True)
    place_address    = serializers.CharField(source='Place.Location.Address', read_only=True)
    place_thumbnail  = serializers.SerializerMethodField()
    place_categories = serializers.SerializerMethodField()

    class Meta:
        model  = Favorite
        fields = [
            'FavoriteID', 'place_id', 'place_name',
            'place_rating', 'place_address',
            'place_thumbnail', 'place_categories',
        ]

    def get_place_thumbnail(self, obj):
        photo = obj.Place.photoplace_set.first()
        return photo.ImageURL if photo else None

    def get_place_categories(self, obj):
        return _get_place_categories(obj.Place)


class FavoriteEventSchema(serializers.ModelSerializer):
    event_id         = serializers.IntegerField(source='Event.EventID',        read_only=True)
    event_name       = serializers.CharField(source='Event.Name',              read_only=True)
    event_type       = serializers.CharField(source='Event.EventType',         read_only=True)
    event_rating     = serializers.DecimalField(source='Event.AverageRating',
                                                max_digits=3, decimal_places=2,
                                                read_only=True)
    event_address    = serializers.CharField(source='Event.Location.Address',  read_only=True)
    event_thumbnail  = serializers.SerializerMethodField()
    event_categories = serializers.SerializerMethodField()

    class Meta:
        model  = Favorite
        fields = [
            'FavoriteID', 'event_id', 'event_name', 'event_type',
            'event_rating', 'event_address',
            'event_thumbnail', 'event_categories',
        ]

    def get_event_thumbnail(self, obj):
        photo = obj.Event.photoevent_set.first()
        return photo.ImageURL if photo else None

    def get_event_categories(self, obj):
        return _get_event_categories(obj.Event)


# ─────────────────────────────────────────────
# WISH LIST  (WISH_LIST table — PlaceID + EventID)
# ─────────────────────────────────────────────

class WishListPlaceSchema(serializers.ModelSerializer):
    place_id         = serializers.IntegerField(source='Place.PlaceID',       read_only=True)
    place_name       = serializers.CharField(source='Place.Name',             read_only=True)
    place_rating     = serializers.DecimalField(source='Place.AverageRating',
                                                max_digits=3, decimal_places=2,
                                                read_only=True)
    place_address    = serializers.CharField(source='Place.Location.Address', read_only=True)
    place_thumbnail  = serializers.SerializerMethodField()
    place_categories = serializers.SerializerMethodField()

    class Meta:
        model  = WishList
        fields = [
            'ListID', 'place_id', 'place_name',
            'place_rating', 'place_address',
            'place_thumbnail', 'place_categories',
        ]

    def get_place_thumbnail(self, obj):
        photo = obj.Place.photoplace_set.first()
        return photo.ImageURL if photo else None

    def get_place_categories(self, obj):
        return _get_place_categories(obj.Place)


class WishListEventSchema(serializers.ModelSerializer):
    event_id         = serializers.IntegerField(source='Event.EventID',        read_only=True)
    event_name       = serializers.CharField(source='Event.Name',              read_only=True)
    event_type       = serializers.CharField(source='Event.EventType',         read_only=True)
    event_rating     = serializers.DecimalField(source='Event.AverageRating',
                                                max_digits=3, decimal_places=2,
                                                read_only=True)
    event_address    = serializers.CharField(source='Event.Location.Address',  read_only=True)
    event_thumbnail  = serializers.SerializerMethodField()
    event_categories = serializers.SerializerMethodField()

    class Meta:
        model  = WishList
        fields = [
            'ListID', 'event_id', 'event_name', 'event_type',
            'event_rating', 'event_address',
            'event_thumbnail', 'event_categories',
        ]

    def get_event_thumbnail(self, obj):
        photo = obj.Event.photoevent_set.first()
        return photo.ImageURL if photo else None

    def get_event_categories(self, obj):
        return _get_event_categories(obj.Event)


# ─────────────────────────────────────────────
# VIEWED HISTORY
# ─────────────────────────────────────────────

class ViewedHistorySchema(serializers.ModelSerializer):
    place_id         = serializers.IntegerField(source='Place.PlaceID',       read_only=True)
    place_name       = serializers.CharField(source='Place.Name',             read_only=True)
    place_rating     = serializers.DecimalField(source='Place.AverageRating',
                                                max_digits=3, decimal_places=2,
                                                read_only=True)
    place_address    = serializers.CharField(source='Place.Location.Address', read_only=True)
    place_thumbnail  = serializers.SerializerMethodField()
    place_categories = serializers.SerializerMethodField()

    class Meta:
        model  = ViewedHistory
        fields = [
            'place_id', 'place_name', 'place_rating',
            'place_address', 'place_thumbnail',
            'place_categories', 'ViewedAt',
        ]

    def get_place_thumbnail(self, obj):
        photo = obj.Place.photoplace_set.first()
        return photo.ImageURL if photo else None

    def get_place_categories(self, obj):
        return _get_place_categories(obj.Place)


# ─────────────────────────────────────────────
# PROFILE PICTURE
# ─────────────────────────────────────────────

class ProfilePictureSchema(serializers.ModelSerializer):
    class Meta:
        model  = ProfilePicture
        fields = ['ImageURL']
