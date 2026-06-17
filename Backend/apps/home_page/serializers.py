from rest_framework import serializers
from apps.user_management.models import (
    Governorate, Area, Category,
    Place, Event,
    TicketPlace, TicketEvent,
    PlaceReview, EventReview,
)


# ─────────────────────────────────────────────
# FILTER DROPDOWNS
# ─────────────────────────────────────────────

class GovernorateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Governorate
        fields = ['GovernorateID', 'GovernorateName']


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Area
        fields = ['AreaID', 'Name']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = ['CategoryID', 'Name']


# ─────────────────────────────────────────────
# REVIEWS  (used in Testimonials section)
# ─────────────────────────────────────────────

class PlaceReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.SerializerMethodField()
    reviewer_pic  = serializers.SerializerMethodField()
    place_name    = serializers.CharField(source='Place.Name', read_only=True)

    class Meta:
        model  = PlaceReview
        fields = ['ReviewID', 'reviewer_name', 'reviewer_pic', 'rating', 'place_name']

    def get_reviewer_name(self, obj):
        u = obj.User
        full = f"{u.First_Name} {u.Last_Name}".strip()
        return full if full else u.Name

    def get_reviewer_pic(self, obj):
        pic = getattr(obj.User, 'profile_picture', None)
        return pic.ImageURL if pic else None


class EventReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.SerializerMethodField()
    reviewer_pic  = serializers.SerializerMethodField()
    event_name    = serializers.CharField(source='Event.Name', read_only=True)

    class Meta:
        model  = EventReview
        fields = ['ReviewID', 'reviewer_name', 'reviewer_pic', 'rating', 'event_name']

    def get_reviewer_name(self, obj):
        u = obj.User
        full = f"{u.First_Name} {u.Last_Name}".strip()
        return full if full else u.Name

    def get_reviewer_pic(self, obj):
        pic = getattr(obj.User, 'profile_picture', None)
        return pic.ImageURL if pic else None


# ─────────────────────────────────────────────
# HELPERS  (shared logic for min_price / currency)
# ─────────────────────────────────────────────

def _cheapest_ticket_from_prefetch(tickets_qs):
    """
    FIX: Works on an already-prefetched related manager (all() is in memory).
    Avoids the N+1 query that a fresh .filter().order_by().first() would cause.
    Returns the ticket with the lowest Price, or None if no priced tickets exist.
    """
    priced = [t for t in tickets_qs.all() if t.Price is not None]
    if not priced:
        return None
    return min(priced, key=lambda t: t.Price)


# ─────────────────────────────────────────────
# PLACE
# ─────────────────────────────────────────────

class PlaceListSerializer(serializers.ModelSerializer):
    governorate_id   = serializers.IntegerField(source='Location.Area.Governorate_id',           read_only=True)
    governorate_name = serializers.CharField(source='Location.Area.Governorate.GovernorateName', read_only=True)
    area_id          = serializers.IntegerField(source='Location.Area_id',                       read_only=True)
    area_name        = serializers.CharField(source='Location.Area.Name',                        read_only=True)
    address          = serializers.CharField(source='Location.Address',                          read_only=True)
    thumbnail        = serializers.SerializerMethodField()
    min_price        = serializers.SerializerMethodField()
    currency         = serializers.SerializerMethodField()
    categories       = serializers.SerializerMethodField()

    class Meta:
        model  = Place
        fields = [
            'PlaceID', 'Name', 'Description',
            'AverageRating', 'TotalReviews',
            'OpeningHours', 'Website',
            'governorate_id', 'governorate_name',
            'area_id', 'area_name', 'address',
            'thumbnail', 'min_price', 'currency', 'categories',
        ]

    def get_thumbnail(self, obj):
        photo = obj.photoplace_set.first()     # ← was photoplaces
        return photo.ImageURL if photo else None

    def get_min_price(self, obj):
       
        ticket = _cheapest_ticket_from_prefetch(obj.ticketplace_set)
        return str(ticket.Price) if ticket else None

    def get_currency(self, obj):
        
        ticket = _cheapest_ticket_from_prefetch(obj.ticketplace_set)
        return ticket.Currency if ticket else None

    def get_categories(self, obj):
        return list(
            obj.placecategory_set
            .select_related('Category')
            .values_list('Category__Name', flat=True)
        )


class PlaceDetailSerializer(PlaceListSerializer):
    photos   = serializers.SerializerMethodField()
    tickets  = serializers.SerializerMethodField()
    map_link = serializers.CharField(source='Location.MapLink',      read_only=True)
    lat      = serializers.DecimalField(source='Location.Latitude',  max_digits=9, decimal_places=6, read_only=True)
    lng      = serializers.DecimalField(source='Location.Longitude', max_digits=9, decimal_places=6, read_only=True)

    class Meta(PlaceListSerializer.Meta):
        fields = PlaceListSerializer.Meta.fields + ['photos', 'tickets', 'map_link', 'lat', 'lng']

    def get_photos(self, obj):
        return [p.ImageURL for p in obj.photoplace_set.all()]  # ← was photoplaces

    def get_tickets(self, obj):
        qs = TicketPlace.objects.filter(Place=obj).select_related(
            'TicketCategory', 'TicketCategory__TicketType'
        )
        return [
            {
                'TicketID': t.TicketID,
                'category': t.TicketCategory.Name,
                'type':     t.TicketCategory.TicketType.Name,
                'price':    str(t.Price),
                'currency': t.Currency,
            }
            for t in qs
        ]


# ─────────────────────────────────────────────
# EVENT
# ─────────────────────────────────────────────

class EventListSerializer(serializers.ModelSerializer):
    governorate_id   = serializers.IntegerField(source='Location.Area.Governorate_id',           read_only=True)
    governorate_name = serializers.CharField(source='Location.Area.Governorate.GovernorateName', read_only=True)
    area_id          = serializers.IntegerField(source='Location.Area_id',                       read_only=True)
    area_name        = serializers.CharField(source='Location.Area.Name',                        read_only=True)
    address          = serializers.CharField(source='Location.Address',                          read_only=True)
    thumbnail        = serializers.SerializerMethodField()
    min_price        = serializers.SerializerMethodField()
    currency         = serializers.SerializerMethodField()
    categories       = serializers.SerializerMethodField()

    class Meta:
        model  = Event
        fields = [
            'EventID', 'Name', 'EventType',
            'StartDate', 'StartTime',
            'AverageRating', 'TotalReviews',
            'governorate_id', 'governorate_name',
            'area_id', 'area_name', 'address',
            'thumbnail', 'min_price', 'currency', 'categories',
        ]

    def get_thumbnail(self, obj):
        photo = obj.photoevent_set.first()     # ← was photoevents
        return photo.ImageURL if photo else None

    def get_min_price(self, obj):
        
        ticket = _cheapest_ticket_from_prefetch(obj.ticketevent_set)
        return str(ticket.Price) if ticket else None

    def get_currency(self, obj):
        
        ticket = _cheapest_ticket_from_prefetch(obj.ticketevent_set)
        return ticket.Currency if ticket else None

    def get_categories(self, obj):
        return list(
            obj.eventcategory_set
            .select_related('Category')
            .values_list('Category__Name', flat=True)
        )


class EventDetailSerializer(EventListSerializer):
    photos   = serializers.SerializerMethodField()
    tickets  = serializers.SerializerMethodField()
    map_link = serializers.CharField(source='Location.MapLink',      read_only=True)
    lat      = serializers.DecimalField(source='Location.Latitude',  max_digits=9, decimal_places=6, read_only=True)
    lng      = serializers.DecimalField(source='Location.Longitude', max_digits=9, decimal_places=6, read_only=True)

    class Meta(EventListSerializer.Meta):
        fields = EventListSerializer.Meta.fields + ['photos', 'tickets', 'map_link', 'lat', 'lng']

    def get_photos(self, obj):
        return [p.ImageURL for p in obj.photoevent_set.all()]  # ← was photoevents

    def get_tickets(self, obj):
        qs = TicketEvent.objects.filter(Event=obj).select_related(
            'TicketCategory', 'TicketCategory__TicketType'
        )
        return [
            {
                'TicketID': t.TicketID,
                'category': t.TicketCategory.Name,
                'type':     t.TicketCategory.TicketType.Name,
                'price':    str(t.Price),
                'currency': t.Currency,
            }
            for t in qs
        ]
