from decimal import Decimal
from typing import List
from .models import Journey
from .ranking.models import RankingRequest, RankedSelectionResult, RankedPlace
from .repositories import PlaceRepository
from .ranking.scorer import score_candidate
from .ranking.sorter import sort_candidates
from .ranking.selector import select_within_budget

__all__ = ['rank_candidates', 'rank_candidates_with_expansion']

def rank_candidates(request: RankingRequest) -> RankedSelectionResult:
    if request.total_budget_egp <= 0:
        raise ValueError("total_budget_egp must be greater than zero")
    if not request.interest_category_ids:
        raise ValueError("interest_category_ids cannot be empty")
    if request.journey_days <= 0:
        raise ValueError("journey_days must be positive")
    if not request.governorate_id:
        raise ValueError("governorate_id is required")

    # 1. Fetch Candidates
    candidates = PlaceRepository.get_candidates(request.governorate_id, request.total_budget_egp)

    # 2. Score Candidates
    scored_places = []
    for cand in candidates:
        components = score_candidate(cand, request)
        
        # Calculate total and category scores
        total_score = sum(c.weighted_score for c in components)
        cat_comp = next((c for c in components if c.name == 'category'), None)
        category_score = cat_comp.raw_score if cat_comp else 0.0

        ranked_place = RankedPlace(
            place_id=cand.place_id,
            name=cand.name,
            rank_position=0, # Will be set during selection
            total_score=total_score,
            category_score=category_score,
            ticket_price_egp=cand.ticket_price_egp,
            components=components,
            cumulative_cost_egp=Decimal('0.00'),
            reason_summary=""
        )
        scored_places.append(ranked_place)

    # 3. Sort Candidates
    sorted_places = sort_candidates(scored_places)

    # 4. Select Candidates
    result = select_within_budget(sorted_places, request)

    return result

def rank_candidates_with_expansion(request: RankingRequest) -> RankedSelectionResult:
    """
    Ranks candidates within the selected governorate and expands to nearest neighbour 
    governorates if the selected governorate cannot satisfy the requested place count.
    
    The function guarantees that all eligible places from the originally requested 
    governorate are selected before falling back to the nearest geographic neighbours.
    Duplicate places are prevented, and a complete trace of all consulted fallback
    governorates is provided in the result.
    """
    from .geo.ranking import nearest_governorates
    from .ranking.models import FallbackGovernorateTrace
    from .repositories import GovernorateRepository

    # 1. Base selected-governorate pass
    result = rank_candidates(request)
    if result.selected_count == result.requested_count:
        return result
    
    # 2. Prepare for fallback
    all_centroids = GovernorateRepository.get_all_centroids()
    selected_centroid = next((c for c in all_centroids if c.governorate_id == request.governorate_id), None)
    
    if not selected_centroid:
        # Cannot expand if we don't know where the selected governorate is
        return result
    
    others = [c for c in all_centroids if c.governorate_id != request.governorate_id]
    neighbours = nearest_governorates(selected_centroid, others)
    
    selected_place_ids = {p.place_id for p in result.selected_places}
    remaining_budget = request.total_budget_egp - result.total_selected_ticket_cost_egp
    
    # 3. Fallback Loop
    for neighbour_dist in neighbours:
        if result.selected_count == result.requested_count:
            break
            
        neighbour_req = RankingRequest(
            journey_id=request.journey_id,
            governorate_id=neighbour_dist.governorate_id,
            total_budget_egp=remaining_budget,
            interest_category_ids=request.interest_category_ids,
            journey_days=request.journey_days,
            places_per_day=request.places_per_day
        )
        
        candidates = PlaceRepository.get_candidates(
            neighbour_req.governorate_id, 
            neighbour_req.total_budget_egp,
            excluded_place_ids=selected_place_ids
        )
        
        scored_places = []
        for cand in candidates:
            components = score_candidate(cand, neighbour_req)
            total_score = sum(c.weighted_score for c in components)
            cat_comp = next((c for c in components if c.name == 'category'), None)
            category_score = cat_comp.raw_score if cat_comp else 0.0

            ranked_place = RankedPlace(
                place_id=cand.place_id,
                name=cand.name,
                rank_position=0,
                total_score=total_score,
                category_score=category_score,
                ticket_price_egp=cand.ticket_price_egp,
                components=components,
                cumulative_cost_egp=Decimal('0.00'),
                reason_summary=""
            )
            scored_places.append(ranked_place)
            
        sorted_places = sort_candidates(scored_places)
        
        # We only need enough to fulfill the shortage
        shortage = result.requested_count - result.selected_count
        # Set journey_days such that requested_count (journey_days * places_per_day) is >= shortage
        neighbour_req.journey_days = (shortage + neighbour_req.places_per_day - 1) // neighbour_req.places_per_day
        
        neighbour_result = select_within_budget(sorted_places, neighbour_req)
        
        # We might select more than the shortage, so trim it
        places_to_add = neighbour_result.selected_places[:shortage]
        
        if places_to_add:
            # Re-calculate cumulative cost
            for p in places_to_add:
                result.selected_places.append(p)
                selected_place_ids.add(p.place_id)
                
            result.selected_count += len(places_to_add)
            result.shortage_count = result.requested_count - result.selected_count
            result.has_shortage = result.shortage_count > 0
            
            # Recalculate rank position and cumulative cost for the combined list
            current_cost = Decimal('0.00')
            for i, p in enumerate(result.selected_places, 1):
                p.rank_position = i
                current_cost += p.ticket_price_egp
                p.cumulative_cost_egp = current_cost
            
            result.total_selected_ticket_cost_egp = current_cost
            remaining_budget = request.total_budget_egp - current_cost

        result.fallback_governorates_used.append(FallbackGovernorateTrace(
            governorate_id=neighbour_dist.governorate_id,
            governorate_name=neighbour_dist.governorate_name,
            distance_km=neighbour_dist.distance_km,
            places_contributed=len(places_to_add)
        ))
        
    return result
