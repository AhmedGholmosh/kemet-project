from rest_framework.views      import APIView
from rest_framework.response   import Response
from rest_framework            import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from django.db.models          import Q

from apps.user_management.models import (
    Governorate, Area, Category,
    Place, Event,
    PlaceCategory, EventCategory,
    PlaceReview, EventReview,
    TicketPlace, TicketEvent,
)
from apps.user_management.permissions import IsAuthenticatedAppUser
from .serializers import (
    GovernorateSerializer,
    AreaSerializer,
    CategorySerializer,
    PlaceListSerializer,
    PlaceDetailSerializer,
    EventListSerializer,
    EventDetailSerializer,
    PlaceReviewSerializer,
    EventReviewSerializer,
)


# ─────────────────────────────────────────────
# PAGINATION
# ─────────────────────────────────────────────

class StandardPagination(PageNumberPagination):
    """
    Returns: { count, next, previous, results }
    Default page_size = 10, max = 50.
    Frontend controls with ?page=2&page_size=20
    """
    page_size             = 10
    page_size_query_param = 'page_size'
    max_page_size         = 50


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _place_qs():
    return (
        Place.objects
        .select_related('Location', 'Location__Area', 'Location__Area__Governorate')
        .prefetch_related(
            'photoplace_set',              # ← was 'photoplaces'
            'placecategory_set__Category',
            'ticketplace_set',
        )
    )


def _event_qs():
    return (
        Event.objects
        .select_related('Location', 'Location__Area', 'Location__Area__Governorate')
        .prefetch_related(
            'photoevent_set',              # ← was 'photoevents'
            'eventcategory_set__Category',
            'ticketevent_set',
        )
    )


# ─────────────────────────────────────────────
# FILTER DROPDOWNS
# ─────────────────────────────────────────────

class GovernorateListView(APIView):
    """
    GET /explore/governorates/?type=place|event

    Returns only governorates that actually contain places or events.
    Frontend uses this to populate the first dropdown in the hero search.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        entity_type = request.query_params.get('type', 'place')

        if entity_type == 'event':
            gov_ids = (
                Event.objects
                .select_related('Location__Area')
                .values_list('Location__Area__Governorate_id', flat=True)
                .distinct()
            )
        else:
            gov_ids = (
                Place.objects
                .select_related('Location__Area')
                .values_list('Location__Area__Governorate_id', flat=True)
                .distinct()
            )

        govs = Governorate.objects.filter(GovernorateID__in=gov_ids).order_by('GovernorateName')
        return Response(GovernorateSerializer(govs, many=True).data, status=status.HTTP_200_OK)


class AreaListView(APIView):
    """
    GET /explore/areas/?type=place|event&governorate_id=<int>

    Returns only areas inside the chosen governorate that have
    places or events — so empty options never appear in the dropdown.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        entity_type    = request.query_params.get('type', 'place')
        governorate_id = request.query_params.get('governorate_id')

        if not governorate_id:
            return Response(
                {"detail": "governorate_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if entity_type == 'event':
            area_ids = (
                Event.objects
                .filter(Location__Area__Governorate_id=governorate_id)
                .values_list('Location__Area_id', flat=True)
                .distinct()
            )
        else:
            area_ids = (
                Place.objects
                .filter(Location__Area__Governorate_id=governorate_id)
                .values_list('Location__Area_id', flat=True)
                .distinct()
            )

        areas = Area.objects.filter(AreaID__in=area_ids).order_by('Name')
        return Response(AreaSerializer(areas, many=True).data, status=status.HTTP_200_OK)


class CategoryListView(APIView):
    """
    GET /explore/categories/?type=place|event

    Returns all categories that actually have places or events linked to them.
    Frontend uses this to populate the Category dropdown in the hero search filter.

    Example response:
      [
        {"CategoryID": 1, "Name": "Historical"},
        {"CategoryID": 2, "Name": "Adventure"},
        ...
      ]
    """
    permission_classes = [AllowAny]

    def get(self, request):
        entity_type = request.query_params.get('type', 'place')

        if entity_type == 'event':
            cat_ids = (
                EventCategory.objects
                .values_list('Category_id', flat=True)
                .distinct()
            )
        else:
            cat_ids = (
                PlaceCategory.objects
                .values_list('Category_id', flat=True)
                .distinct()
            )

        categories = Category.objects.filter(CategoryID__in=cat_ids).order_by('Name')
        return Response(CategorySerializer(categories, many=True).data, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────
# TOP RATED SLIDER  (Featured Tours section)
# ─────────────────────────────────────────────

class TopRatedView(APIView):
    """
    GET /explore/top-rated/
        ?type=place|event          (default: place)
        &governorate_id=<int>      (filter by governorate — the All/Cairo/Luxor tabs)
        &limit=10                  (max 20)

    Returns the highest-rated items for the Featured Tours slider.
    Sorted by AverageRating DESC, TotalReviews DESC as a tiebreaker.

    How the frontend tabs map to this endpoint:
      "All"    → no governorate_id param
      "Cairo"  → ?governorate_id=1
      "Luxor"  → ?governorate_id=4
      etc.  (GovernorateID values come from GET /explore/governorates/)
    """
    permission_classes = [AllowAny]

    def get(self, request):
        entity_type    = request.query_params.get('type', 'place')
        governorate_id = request.query_params.get('governorate_id')
        limit          = min(int(request.query_params.get('limit', 10)), 20)

        if entity_type == 'event':
            qs = _event_qs().exclude(AverageRating__isnull=True)
            if governorate_id:
                qs = qs.filter(Location__Area__Governorate_id=governorate_id)
            qs = qs.order_by('-AverageRating', '-TotalReviews')[:limit]
            return Response(EventListSerializer(qs, many=True).data, status=status.HTTP_200_OK)

        qs = _place_qs().exclude(AverageRating__isnull=True)
        if governorate_id:
            qs = qs.filter(Location__Area__Governorate_id=governorate_id)
        qs = qs.order_by('-AverageRating', '-TotalReviews')[:limit]
        return Response(PlaceListSerializer(qs, many=True).data, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────
# SEARCH  (filter-based + text-based)
# ─────────────────────────────────────────────

class SearchView(APIView):
    """
    GET /explore/search/
        ?type=place|event            (default: place)
        &q=<str>                     (text search on Name — case-insensitive)
        &destination=<str>           (FIX: search by governorate or area name — e.g. "cairo")
        &governorate_id=<int>        (optional — filter by exact governorate ID)
        &area_id=<int>               (optional)
        &category_id=<int>           (optional)
        &price=<number>              (max price filter — returns items with min_price <= value)
        &date=<YYYY-MM-DD>           (FIX: for events — filter StartDate >= date)
        &ordering=rating|reviews     (optional, default: rating)
        &page=<int>                  (pagination)
        &page_size=<int>             (optional, default 10, max 50)

    Search flows in the UI:
      1. Hero filter search  → governorate_id (+ area_id, type, price, date)
      2. Navbar text search  → q=cairo historical
      3. Destination search  → destination=cairo (matches governorate or area name)
    All flows land on the Search Results page with the same card layout.

    At least one of: q, destination, or governorate_id must be provided.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        entity_type    = request.query_params.get('type', 'place')
        q              = request.query_params.get('q', '').strip()
        destination    = request.query_params.get('destination', '').strip()   # FIX: new
        governorate_id = request.query_params.get('governorate_id')
        area_id        = request.query_params.get('area_id')
        category_id    = request.query_params.get('category_id')
        max_price      = request.query_params.get('price')
        date           = request.query_params.get('date')                      # FIX: new
        ordering       = request.query_params.get('ordering', 'rating')

       
        if not q and not destination and not governorate_id:
            return Response(
                {"detail": "Provide at least one of: 'q' (text search), 'destination', or 'governorate_id'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order_field = '-TotalReviews' if ordering == 'reviews' else '-AverageRating'

        # ── EVENT ─────────────────────────────────────────────────────
        if entity_type == 'event':
            qs = _event_qs()

            if q:
                qs = qs.filter(
                    Q(Name__icontains=q) |
                    Q(Description__icontains=q) |
                    Q(Location__Address__icontains=q) |
                    Q(Location__Area__Name__icontains=q) |
                    Q(Location__Area__Governorate__GovernorateName__icontains=q) |
                    Q(eventcategory__Category__Name__icontains=q)
                ).distinct()

           
            if destination:
                qs = qs.filter(
                    Q(Location__Area__Governorate__GovernorateName__icontains=destination) |
                    Q(Location__Area__Name__icontains=destination)
                )

            if governorate_id:
                qs = qs.filter(Location__Area__Governorate_id=governorate_id)

            if area_id:
                qs = qs.filter(Location__Area_id=area_id)

            if category_id:
                event_ids = (
                    EventCategory.objects
                    .filter(Category_id=category_id)
                    .values_list('Event_id', flat=True)
                )
                qs = qs.filter(EventID__in=event_ids)

            if max_price:
                try:
                    affordable_ids = (
                        TicketEvent.objects
                        .filter(Price__isnull=False, Price__lte=float(max_price))
                        .values_list('Event_id', flat=True)
                        .distinct()
                    )
                    qs = qs.filter(EventID__in=affordable_ids)
                except ValueError:
                    return Response(
                        {"detail": "price must be a number."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            if date:
                try:
                    qs = qs.filter(StartDate__gte=date)
                except Exception:
                    return Response(
                        {"detail": "date must be in YYYY-MM-DD format."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            qs = qs.order_by(order_field)
            paginator = StandardPagination()
            page      = paginator.paginate_queryset(qs, request)
            return paginator.get_paginated_response(EventListSerializer(page, many=True).data)

        # ── PLACE ─────────────────────────────────────────────────────
        qs = _place_qs()

        if q:
            qs = qs.filter(
                Q(Name__icontains=q) |
                Q(Description__icontains=q) |
                Q(Location__Address__icontains=q) |
                Q(Location__Area__Name__icontains=q) |
                Q(Location__Area__Governorate__GovernorateName__icontains=q) |
                Q(placecategory__Category__Name__icontains=q)
            ).distinct()

        if destination:
            qs = qs.filter(
                Q(Location__Area__Governorate__GovernorateName__icontains=destination) |
                Q(Location__Area__Name__icontains=destination)
            )

        if governorate_id:
            qs = qs.filter(Location__Area__Governorate_id=governorate_id)

        if area_id:
            qs = qs.filter(Location__Area_id=area_id)

        if category_id:
            place_ids = (
                PlaceCategory.objects
                .filter(Category_id=category_id)
                .values_list('Place_id', flat=True)
            )
            qs = qs.filter(PlaceID__in=place_ids)

        if max_price:
            try:
                affordable_ids = (
                    TicketPlace.objects
                    .filter(Price__isnull=False, Price__lte=float(max_price))
                    .values_list('Place_id', flat=True)
                    .distinct()
                )
                qs = qs.filter(PlaceID__in=affordable_ids)
            except ValueError:
                return Response(
                    {"detail": "price must be a number."},
                    status=status.HTTP_400_BAD_REQUEST,
                )


        qs = qs.order_by(order_field)
        paginator = StandardPagination()
        page      = paginator.paginate_queryset(qs, request)
        return paginator.get_paginated_response(PlaceListSerializer(page, many=True).data)


# ─────────────────────────────────────────────
# DETAIL
# ─────────────────────────────────────────────

class PlaceDetailView(APIView):
    """
    GET /explore/places/<place_id>/
    """
    permission_classes = [AllowAny]

    def get(self, request, place_id):
        try:
            place = (
                _place_qs()
                .prefetch_related('ticketplace_set__TicketCategory__TicketType')
                .get(PlaceID=place_id)
            )
        except Place.DoesNotExist:
            return Response({"detail": "Place not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(PlaceDetailSerializer(place).data, status=status.HTTP_200_OK)


class EventDetailView(APIView):
    """
    GET /explore/events/<event_id>/
    """
    permission_classes = [AllowAny]

    def get(self, request, event_id):
        try:
            event = (
                _event_qs()
                .prefetch_related('ticketevent_set__TicketCategory__TicketType')
                .get(EventID=event_id)
            )
        except Event.DoesNotExist:
            return Response({"detail": "Event not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(EventDetailSerializer(event).data, status=status.HTTP_200_OK)


class EventSliderView(APIView):
    """
    GET /explore/events/slider/?limit=10

    Returns upcoming/top-rated events for the homepage events slider.
    Sorted by StartDate ASC (upcoming first), then AverageRating DESC.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        limit = min(int(request.query_params.get('limit', 10)), 20)
        qs = (
            _event_qs()
            .order_by('StartDate', '-AverageRating')[:limit]
        )
        return Response(EventListSerializer(qs, many=True).data, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────
# TESTIMONIALS  ("Love From Our Clients" section)
# ─────────────────────────────────────────────

class TestimonialsView(APIView):
    """
    GET /explore/testimonials/
        ?type=place|event   (default: place)
        &limit=10           (max 20)

    Returns highest-rated reviews with reviewer name and picture.
    Used in the homepage "Love From Our Clients" testimonials section.
    Each review includes: reviewer name, profile picture, rating, place/event name.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        entity_type = request.query_params.get('type', 'place')
        limit       = min(int(request.query_params.get('limit', 10)), 20)

        if entity_type == 'event':
            qs = (
                EventReview.objects
                .select_related('User', 'User__profile_picture', 'Event')
                .order_by('-rating')[:limit]
            )
            return Response(EventReviewSerializer(qs, many=True).data, status=status.HTTP_200_OK)

        qs = (
            PlaceReview.objects
            .select_related('User', 'User__profile_picture', 'Place')
            .order_by('-rating')[:limit]
        )
        return Response(PlaceReviewSerializer(qs, many=True).data, status=status.HTTP_200_OK)
