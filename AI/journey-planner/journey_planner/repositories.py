from django.core.exceptions import ObjectDoesNotExist
from .models import Governorate, Category, Place, Journey, JourneyDay, JourneyPlace, TicketPlace, PlaceCategory
from .ranking.models import CandidatePlace
from decimal import Decimal
from typing import List
import datetime

class GovernorateRepository:
    @staticmethod
    def exists(governorate_id: int) -> bool:
        return Governorate.objects.filter(pk=governorate_id).exists()

    @staticmethod
    def get_by_id(governorate_id: int) -> Governorate:
        try:
            return Governorate.objects.get(pk=governorate_id)
        except ObjectDoesNotExist:
            return None

    @staticmethod
    def get_all_centroids() -> List['GovernorateCentroid']:
        from django.db.models import Avg
        from .models import Location
        from .geo.models import GovernorateCentroid

        qs = Location.objects.filter(
            area__governorate__isnull=False,
            latitude__isnull=False,
            longitude__isnull=False
        ).exclude(
            latitude=0,
            longitude=0
        ).values(
            'area__governorate__governorate_id',
            'area__governorate__name'
        ).annotate(
            avg_lat=Avg('latitude'),
            avg_lon=Avg('longitude')
        )

        centroids = []
        for row in qs:
            centroids.append(GovernorateCentroid(
                governorate_id=row['area__governorate__governorate_id'],
                governorate_name=row['area__governorate__name'],
                latitude=float(row['avg_lat']),
                longitude=float(row['avg_lon'])
            ))
        return centroids

class CategoryRepository:
    @staticmethod
    def exists(category_id: int) -> bool:
        return Category.objects.filter(pk=category_id).exists()

    @staticmethod
    def get_by_id(category_id: int) -> Category:
        try:
            return Category.objects.get(pk=category_id)
        except ObjectDoesNotExist:
            return None

class PlaceRepository:
    @staticmethod
    def get_by_id(place_id: int) -> Place:
        try:
            return Place.objects.get(pk=place_id)
        except ObjectDoesNotExist:
            return None

    @staticmethod
    def get_candidates(governorate_id: int, total_budget_egp: Decimal, excluded_place_ids: set = None) -> List[CandidatePlace]:
        # Fetch places in governorate
        # Location -> Area -> Governorate
        qs = Place.objects.select_related('location__area__governorate').prefetch_related(
            'placecategory_set',
            'ticketplace_set'
        ).filter(
            location__area__governorate_id=governorate_id
        )
        if excluded_place_ids:
            qs = qs.exclude(place_id__in=excluded_place_ids)

        candidates = []
        for place in qs:
            # Check FR-002: Missing Data
            if not place.opening_time or not place.closing_time or not place.duration:
                continue

            tickets = place.ticketplace_set.all()
            if not tickets:
                continue
            
            # Using the first matching EGP ticket, or the only one
            # The model is TicketPlace, and related_name defaults to ticketplace_set since it has a ForeignKey
            ticket = next((t for t in tickets if t.currency == 'EGP' and t.price_egp and t.price_egp > 0), None)
            if not ticket:
                continue
            
            # Check FR-008: price > total_budget
            if ticket.price_egp > total_budget_egp:
                continue
            
            # Categories
            categories = place.placecategory_set.all()
            if not categories:
                continue
            category_ids = frozenset(pc.category_id for pc in categories if pc.category_id)
            
            candidate = CandidatePlace(
                place_id=place.place_id,
                name=place.name,
                governorate_id=governorate_id,
                category_ids=category_ids,
                ticket_price_egp=ticket.price_egp,
                opening_time=place.opening_time,
                closing_time=place.closing_time,
                duration_hours=place.duration
            )

            # Check FR-003: duration > window
            if candidate.duration_hours > candidate.daily_window_hours:
                continue

            candidates.append(candidate)
        
        return candidates

class JourneyRepository:
    @staticmethod
    def get_by_id(journey_id: int) -> Journey:
        try:
            return Journey.objects.get(pk=journey_id)
        except ObjectDoesNotExist:
            return None
