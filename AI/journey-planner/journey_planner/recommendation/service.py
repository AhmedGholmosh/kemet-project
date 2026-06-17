from journey_planner.recommendation.models import RecommendationRequest, RecommendationResponse, RecommendedPlaceDTO
from journey_planner.recommendation.repositories import UserInterestRepository, RecommendationPlaceRepository
from journey_planner.repositories import GovernorateRepository

def get_recommendations(request: RecommendationRequest) -> RecommendationResponse:
    # 1. Fetch user interests
    user_interests = UserInterestRepository.get_user_interests(request.user_id)
    user_interest_ids = {cat.category_id for cat in user_interests}
    user_interest_names = [cat.name for cat in user_interests]
    
    # 2. Fetch places in the governorate
    places = RecommendationPlaceRepository.get_places_with_categories(request.governorate_id)
    
    # 3. Calculate overlap score and matched categories for each place
    scored_places = []
    for place in places:
        place_cat_ids = {cat.category_id for cat in place["categories"]}
        
        # Intersection
        matched_cat_ids = user_interest_ids & place_cat_ids
        overlap_score = len(matched_cat_ids)
        
        # Matched category names, sorted alphabetically
        matched_cats = sorted([cat.name for cat in place["categories"] if cat.category_id in matched_cat_ids])
        
        scored_place = dict(place)
        scored_place["overlap_score"] = overlap_score
        scored_place["matched_categories"] = matched_cats
        scored_places.append(scored_place)
        
    # 4. Sort places: overlap_score desc, ticket_price_egp asc, place_id asc
    # Since ticket_price_egp is a Decimal, the sort is numeric and correct.
    scored_places.sort(key=lambda p: (-p["overlap_score"], p["ticket_price_egp"], p["place_id"]))
    
    # 5. Build DTO list
    dtos = []
    for p in scored_places:
        dto = RecommendedPlaceDTO(
            place_id=p["place_id"],
            name=p["name"],
            governorate_name=p["governorate_name"],
            ticket_price_egp=f"{p['ticket_price_egp']:.2f}",
            duration_hours=p["duration"],
            overlap_score=p["overlap_score"],
            matched_categories=p["matched_categories"]
        )
        dtos.append(dto)
        
    # 6. Fetch governorate
    gov = GovernorateRepository.get_by_id(request.governorate_id)
    gov_name = gov.name if gov else ""
    
    return RecommendationResponse(
        user_id=request.user_id,
        governorate_id=request.governorate_id,
        governorate_name=gov_name,
        user_interests=user_interest_names,
        total_places=len(dtos),
        places=dtos
    )
