from django.db.models import Prefetch
from journey_planner.models import Category, UserInterest, Place, PlaceCategory
from decimal import Decimal

class UserInterestRepository:
    @staticmethod
    def get_user_interests(user_id: int) -> list[Category]:
        interests = UserInterest.objects.filter(user_id=user_id).select_related('category')
        categories = []
        seen = set()
        for interest in interests:
            cat = interest.category
            if cat and cat.category_id not in seen:
                seen.add(cat.category_id)
                categories.append(cat)
        return categories

class RecommendationPlaceRepository:
    @staticmethod
    def get_places_with_categories(governorate_id: int) -> list[dict]:
        qs = Place.objects.select_related('location__area__governorate').prefetch_related(
            Prefetch('placecategory_set', queryset=PlaceCategory.objects.select_related('category')),
            'ticketplace_set'
        ).filter(
            location__area__governorate_id=governorate_id
        )
        
        results = []
        for place in qs:
            # 1. Ticket Price
            egp_tickets = [t.price_egp for t in place.ticketplace_set.all() if t.currency == 'EGP' and t.price_egp is not None]
            price_egp = min(egp_tickets) if egp_tickets else Decimal("0.00")
            
            # 2. Categories
            categories = []
            seen = set()
            for pc in place.placecategory_set.all():
                cat = pc.category
                if cat and cat.category_id not in seen:
                    seen.add(cat.category_id)
                    categories.append(cat)
            
            # 3. Governorate Name
            gov_name = ""
            if place.location and place.location.area and place.location.area.governorate:
                gov_name = place.location.area.governorate.name
                
            results.append({
                "place_id": place.place_id,
                "name": place.name,
                "governorate_name": gov_name,
                "duration": place.duration,
                "ticket_price_egp": price_egp,
                "categories": categories
            })
            
        return results
