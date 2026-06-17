"""
services.py — Business logic for the Events detail page.
All heavy work is here; views stay thin.
"""

from django.db.models import Avg, Count
from django.db import transaction

from apps.user_management.models import (
    Event, EventReview, Favorite, WishList,
    EventCategory, PhotoEvent,
    TicketEvent,
)


# ─────────────────────────────────────────────
# EVENT DETAIL
# ─────────────────────────────────────────────

def get_event_detail(event_id: int, user=None) -> dict:
    """
    Returns all data needed to render the Event detail page.
    If user is provided (authenticated), also returns personal flags.
    Raises Event.DoesNotExist if the event_id is invalid.
    """
    # Main event row — join through Location → Area → Governorate in one query
    event = (
        Event.objects
        .select_related('Location__Area__Governorate')
        .get(EventID=event_id)
    )

    # ── Photos ────────────────────────────────
    photos = list(
        PhotoEvent.objects
        .filter(Event_id=event_id)
        .values_list('ImageURL', flat=True)
    )

    # ── Tickets ───────────────────────────────
    tickets = []
    for te in (
        TicketEvent.objects
        .filter(Event_id=event_id)
        .select_related('TicketCategory__TicketType')
    ):
        tickets.append({
            'ticket_type':     te.TicketCategory.TicketType.Name,
            'ticket_category': te.TicketCategory.Name,
            'price':           str(te.Price),
            'currency':        te.Currency,
        })

    # ── Location ──────────────────────────────
    loc = event.Location
    location_data = {
        'address':     loc.Address,
        'map_link':    loc.MapLink,
        'latitude':    str(loc.Latitude),
        'longitude':   str(loc.Longitude),
        'area':        loc.Area.Name if loc.Area else None,
        'governorate': loc.Area.Governorate.GovernorateName if (loc.Area and loc.Area.Governorate) else None,
    }

    # ── Related Events (same category, limit 2) ──
    # Step 1: get this event's category IDs
    cat_ids = list(
        EventCategory.objects
        .filter(Event_id=event_id)
        .values_list('Category_id', flat=True)
    )
    # Step 2: get other event IDs that share any of these categories
    related_ids = list(
        EventCategory.objects
        .filter(Category_id__in=cat_ids)
        .exclude(Event_id=event_id)
        .values_list('Event_id', flat=True)
        .distinct()[:2]
    )
    # Step 3: build the 2 related event cards
    related_events = []
    for re in Event.objects.filter(EventID__in=related_ids):
        first_photo = PhotoEvent.objects.filter(Event=re).first()
        related_events.append({
            'event_id': re.EventID,
            'name':     re.Name,
            'photo':    first_photo.ImageURL if first_photo else None,
        })

    # ── User-specific flags ───────────────────
    user_has_favourited = False
    user_has_wishlisted = False
    user_rating         = None
    if user:
        user_has_favourited = Favorite.objects.filter(
            User=user, Event_id=event_id
        ).exists()
        user_has_wishlisted = WishList.objects.filter(
            User=user, Event_id=event_id
        ).exists()
        review = EventReview.objects.filter(User=user, Event_id=event_id).first()
        user_rating = review.rating if review else None

    return {
        'event_id':          event.EventID,
        'name':              event.Name,
        'event_type':        event.EventType,
        'start_date':        str(event.StartDate) if event.StartDate else None,
        'start_time':        str(event.StartTime) if event.StartTime else None,
        'short_description': event.ShortDescription,   # matches the DB typo
        'description':       event.Description,
        'average_rating':    str(event.AverageRating) if event.AverageRating else '0.00',
        'total_reviews':     event.TotalReviews,
        'photos':            photos,
        'tickets':           tickets,
        'location':          location_data,
        'related_events':    related_events,
        # User-specific
        'user_has_favourited': user_has_favourited,
        'user_has_wishlisted': user_has_wishlisted,
        'user_rating':         user_rating,
    }


# ─────────────────────────────────────────────
# RATING
# ─────────────────────────────────────────────

def rate_event(user, event_id: int, rating: int) -> dict:
    """
    Submit or update a rating (1–5) for an event.
    One rating per user per event — submitting again updates the old one.
    Recalculates AverageRating and TotalReviews on the Event row.
    Raises Event.DoesNotExist if event_id is invalid.
    """
    event = Event.objects.get(EventID=event_id)

    with transaction.atomic():
        review, created = EventReview.objects.get_or_create(
            User=user,
            Event_id=event_id,
            defaults={'rating': rating},
        )
        if not created:
            review.rating = rating
            review.save(update_fields=['rating'])

        # Recalculate aggregate and push back to EVENT row
        stats = EventReview.objects.filter(Event_id=event_id).aggregate(
            avg=Avg('rating'),
            count=Count('ReviewID'),
        )
        new_avg   = round(stats['avg'], 2) if stats['avg'] else 0
        new_count = stats['count']

        Event.objects.filter(EventID=event_id).update(
            AverageRating=new_avg,
            TotalReviews=new_count,
        )

    return {
        'average_rating': str(new_avg),
        'total_reviews':  new_count,
        'your_rating':    rating,
    }


# ─────────────────────────────────────────────
# FAVOURITE  (toggle)
# ─────────────────────────────────────────────

def toggle_favourite(user, event_id: int) -> dict:
    """
    Add or remove an event from the user's favourites.
    Returns the new state so the frontend can update the button instantly.
    Raises Event.DoesNotExist if event_id is invalid.
    """
    Event.objects.get(EventID=event_id)   # validate existence

    fav = Favorite.objects.filter(User=user, Event_id=event_id).first()
    if fav:
        fav.delete()
        return {'favourited': False, 'detail': 'Removed from favourites.'}
    else:
        Favorite.objects.create(User=user, Event_id=event_id)
        return {'favourited': True,  'detail': 'Added to favourites.'}


# ─────────────────────────────────────────────
# WISHLIST  (toggle)
# ─────────────────────────────────────────────

def toggle_wishlist(user, event_id: int) -> dict:
    """
    Add or remove an event from the user's wishlist.
    Raises Event.DoesNotExist if event_id is invalid.
    """
    Event.objects.get(EventID=event_id)   # validate existence

    exists = WishList.objects.filter(User=user, Event_id=event_id).exists()
    if exists:
        WishList.objects.filter(User=user, Event_id=event_id).delete()
        return {'wishlisted': False, 'detail': 'Removed from wishlist.'}
    else:
        WishList.objects.create(User=user, Event_id=event_id)
        return {'wishlisted': True,  'detail': 'Added to wishlist.'}
