"""
services.py — Business logic for the Places detail page.
All heavy work is here; views stay thin.
"""

from django.db.models import Avg, Count
from django.db import transaction

from apps.user_management.models import (
    Place, PlaceReview, Favorite, WishList,
    PlaceCategory, PhotoPlace,
    TicketPlace,
)


# ─────────────────────────────────────────────
# PLACE DETAIL
# ─────────────────────────────────────────────

def get_place_detail(place_id: int, user=None) -> dict:
    """
    Returns all data needed to render the Place detail page.
    If user is provided (authenticated), also returns personal flags.
    Raises Place.DoesNotExist if the place_id is invalid.
    """
    # Main place row — join through Location → Area → Governorate in one query
    place = (
        Place.objects
        .select_related('Location__Area__Governorate')
        .get(PlaceID=place_id)
    )

    # ── Photos ────────────────────────────────
    photos = list(
        PhotoPlace.objects
        .filter(Place_id=place_id)
        .values_list('ImageURL', flat=True)
    )

    # ── Tickets ───────────────────────────────
    # Join TicketPlace → TicketCategory → TicketType to get type name (adult/student)
    tickets = []
    for tp in (
        TicketPlace.objects
        .filter(Place_id=place_id)
        .select_related('TicketCategory__TicketType')
    ):
        tickets.append({
            'ticket_type':     tp.TicketCategory.TicketType.Name,   # e.g. "Entrance"
            'ticket_category': tp.TicketCategory.Name,              # e.g. "Adult" / "Student"
            'price':           str(tp.Price),
            'currency':        tp.Currency,
        })

    # ── Location ──────────────────────────────
    loc = place.Location
    location_data = {
        'address':   loc.Address,
        'map_link':  loc.MapLink,
        'latitude':  str(loc.Latitude),
        'longitude': str(loc.Longitude),
        'area':      loc.Area.Name if loc.Area else None,
        'governorate': loc.Area.Governorate.GovernorateName if (loc.Area and loc.Area.Governorate) else None,
    }

    # ── Related Places (same category, limit 2) ──
    # Step 1: get this place's category IDs
    cat_ids = list(
        PlaceCategory.objects
        .filter(Place_id=place_id)
        .values_list('Category_id', flat=True)
    )
    # Step 2: get other place IDs that share any of these categories
    related_ids = list(
        PlaceCategory.objects
        .filter(Category_id__in=cat_ids)
        .exclude(Place_id=place_id)
        .values_list('Place_id', flat=True)
        .distinct()[:2]
    )
    # Step 3: build the 2 related place cards
    related_places = []
    for rp in Place.objects.filter(PlaceID__in=related_ids):
        first_photo = PhotoPlace.objects.filter(Place=rp).first()
        related_places.append({
            'place_id': rp.PlaceID,
            'name':     rp.Name,
            'photo':    first_photo.ImageURL if first_photo else None,
        })

    # ── User-specific flags ───────────────────
    user_has_favourited = False
    user_has_wishlisted = False
    user_rating         = None
    if user:
        user_has_favourited = Favorite.objects.filter(
            User=user, Place_id=place_id
        ).exists()
        user_has_wishlisted = WishList.objects.filter(
            User=user, Place_id=place_id
        ).exists()
        review = PlaceReview.objects.filter(User=user, Place_id=place_id).first()
        user_rating = review.rating if review else None

    return {
        'place_id':          place.PlaceID,
        'name':              place.Name,
        'short_description': place.ShortDescription,
        'description':       place.Description,
        'opening_hours':     place.OpeningHours,
        'website':           place.Website,
        'average_rating':    str(place.AverageRating) if place.AverageRating else '0.00',
        'total_reviews':     place.TotalReviews,
        'photos':            photos,
        'tickets':           tickets,
        'location':          location_data,
        'related_places':    related_places,
        # User-specific
        'user_has_favourited': user_has_favourited,
        'user_has_wishlisted': user_has_wishlisted,
        'user_rating':         user_rating,
    }


# ─────────────────────────────────────────────
# RATING
# ─────────────────────────────────────────────

def rate_place(user, place_id: int, rating: int) -> dict:
    """
    Submit or update a rating (1–5) for a place.
    One rating per user per place — submitting again updates the old one.
    Recalculates AverageRating and TotalReviews on the Place row.
    Raises Place.DoesNotExist if place_id is invalid.
    """
    place = Place.objects.get(PlaceID=place_id)

    with transaction.atomic():
        review, created = PlaceReview.objects.get_or_create(
            User=user,
            Place_id=place_id,
            defaults={'rating': rating},
        )
        if not created:
            review.rating = rating
            review.save(update_fields=['rating'])

        # Recalculate aggregate and push back to PLACE row
        stats = PlaceReview.objects.filter(Place_id=place_id).aggregate(
            avg=Avg('rating'),
            count=Count('ReviewID'),
        )
        new_avg   = round(stats['avg'], 2) if stats['avg'] else 0
        new_count = stats['count']

        Place.objects.filter(PlaceID=place_id).update(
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

def toggle_favourite(user, place_id: int) -> dict:
    """
    Add or remove a place from the user's favourites.
    Returns the new state so the frontend can update the button instantly.
    Raises Place.DoesNotExist if place_id is invalid.
    """
    Place.objects.get(PlaceID=place_id)   # validate existence

    fav = Favorite.objects.filter(User=user, Place_id=place_id).first()
    if fav:
        fav.delete()
        return {'favourited': False, 'detail': 'Removed from favourites.'}
    else:
        Favorite.objects.create(User=user, Place_id=place_id)
        return {'favourited': True,  'detail': 'Added to favourites.'}


# ─────────────────────────────────────────────
# WISHLIST  (toggle)
# ─────────────────────────────────────────────

def toggle_wishlist(user, place_id: int) -> dict:
    """
    Add or remove a place from the user's wishlist.
    Raises Place.DoesNotExist if place_id is invalid.
    """
    Place.objects.get(PlaceID=place_id)   # validate existence

    exists = WishList.objects.filter(User=user, Place_id=place_id).exists()
    if exists:
        WishList.objects.filter(User=user, Place_id=place_id).delete()
        return {'wishlisted': False, 'detail': 'Removed from wishlist.'}
    else:
        WishList.objects.create(User=user, Place_id=place_id)
        return {'wishlisted': True,  'detail': 'Added to wishlist.'}
