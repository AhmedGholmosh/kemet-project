from decimal import Decimal
import datetime
from typing import List, Tuple, Dict, Optional
from journey_planner.assembly.models import JourneyRequest, ItineraryResponse, JourneyDayDTO, Warning, FallbackTrace, SummaryDTO, JourneyPlaceDTO
from journey_planner.ranking.models import RankingRequest, RankedSelectionResult, RankedPlace
from journey_planner.services import rank_candidates
from journey_planner.repositories import GovernorateRepository, PlaceRepository
import re

def _get_place_image_url(place_id: int) -> Optional[str]:
    """Fetch the first photo URL for a place from PHOTO_PLACE, or None if unavailable."""
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ImageURL FROM PHOTO_PLACE WHERE PlaceID = %s LIMIT 1",
                [place_id]
            )
            row = cursor.fetchone()
            return row[0] if row else None
    except Exception:
        return None

def normalize_name(name: str) -> str:
    # Lowercase and replace dashes/underscores with space
    name = name.lower().replace('-', ' ').replace('_', ' ')
    # Remove parenthesis content completely
    name = re.sub(r'\(.*?\)', '', name)
    # Split into words
    words = re.findall(r'[a-z0-9]+', name)
    
    # Common arabic prefixes and stop words
    stop_words = {
        'the', 'of', 'and', 'city', 'monuments', 'monument', 'museum', 'mosque', 'temple', 
        'church', 'cathedral', 'monastery', 'tomb', 'tombs', 'palace', 'gardens', 'beach', 
        'lake', 'island', 'valley', 'fortress', 'citadel', 'cave', 'ruins', 'ancient', 
        'historical', 'national', 'coptic', 'islamic', 'roman', 'greek', 'greco', 'graeco',
        'el', 'al', 'ash', 'esh', 'ad', 'ar', 'as', 'az', 'an', 'at', 'in', 'house', 'dome', 'barrage'
    }
    
    significant_words = [w for w in words if w not in stop_words and (len(w) > 1 or w.isdigit())]
    
    # Fallback to all words if nothing is left
    if not significant_words:
        significant_words = words
        
    return "".join(sorted(significant_words))

def _build_ranking_request(req: JourneyRequest) -> RankingRequest:
    """
    Bridges the stateless JourneyRequest DTO to the RankingRequest expected by Phase 3.
    """
    return RankingRequest(
        journey_id=0, # Stateless execution, dummy ID
        governorate_id=req.governorate_id,
        journey_days=req.journey_days,
        places_per_day=req.places_per_day,
        total_budget_egp=req.budget_journey,
        interest_category_ids=frozenset(req.interest_category_ids)
    )

def _assemble_days(result: RankedSelectionResult, request: JourneyRequest) -> Tuple[List[JourneyDayDTO], List[Warning]]:
    warnings = []
    days = []
    
    raw_candidates = list(result.selected_places)
    
    # Deduplicate candidates (Task: Absolutely no duplicate places, different spellings/formats)
    available_candidates = []
    seen_names = set()
    
    candidate_db_map = {}
    for c in raw_candidates:
        # Exclude any candidate whose individual price exceeds the total trip budget
        if c.ticket_price_egp > request.budget_journey:
            continue
        norm_name = normalize_name(c.name)
        if norm_name in seen_names:
            continue
        seen_names.add(norm_name)
        available_candidates.append(c)
        candidate_db_map[c.place_id] = PlaceRepository.get_by_id(c.place_id)
        
    def edf_sort_key(c):
        db_p = candidate_db_map.get(c.place_id)
        close_t = db_p.closing_time if db_p and db_p.closing_time else datetime.time(23, 59)
        
        gov_id = None
        if hasattr(db_p, 'location') and db_p.location:
            if hasattr(db_p.location, 'area') and db_p.location.area:
                gov_id = db_p.location.area.governorate_id
                
        is_primary = (gov_id == request.governorate_id)
        
        # Sort by: Primary Gov first, then Earliest Deadline, then highest score
        return (not is_primary, close_t, -c.total_score)
        
    available_candidates.sort(key=edf_sort_key)
    
    governorate_cache: Dict[int, str] = {}
    remaining_budget = request.budget_journey
    
    for d in range(1, request.journey_days + 1):
        day_date = request.start_date + datetime.timedelta(days=d - 1)
        day_places = []
        
        # Backtracking logic (Task 4)
        def solve_day(current_places, pool, current_day_budget):
            best_seq = current_places
            if len(current_places) == request.places_per_day:
                return best_seq
                
            for i, candidate in enumerate(pool):
                # Ensure the place fits within the remaining budget
                if candidate.ticket_price_egp > current_day_budget:
                    continue
                    
                db_place = candidate_db_map.get(candidate.place_id)
                if not db_place: continue
                
                # compute visit_start: strictly start every day at 9:00 AM
                if not current_places:
                    visit_start = datetime.time(9, 0)
                else:
                    prev_c, prev_v_start, prev_dur = current_places[-1]
                    dt_start = datetime.datetime.combine(datetime.date.today(), prev_v_start)
                    dt_next = dt_start + datetime.timedelta(hours=prev_dur)
                    visit_start = dt_next.time()
                
                # Check hours directly using DB data
                opening_time = db_place.opening_time
                closing_time = db_place.closing_time
                duration = db_place.duration
                
                has_hours_conflict = False
                if opening_time is not None and closing_time is not None and duration is not None:
                    if opening_time > visit_start:
                        has_hours_conflict = True
                    else:
                        dt_start = datetime.datetime.combine(datetime.date.today(), visit_start)
                        dt_end = dt_start + datetime.timedelta(hours=duration)
                        if dt_end.date() > datetime.date.today() or dt_end.time() > closing_time:
                            has_hours_conflict = True
                            
                if not has_hours_conflict:
                    duration_val = duration if duration is not None else 0
                    res = solve_day(
                        current_places + [(candidate, visit_start, duration_val)], 
                        pool[:i] + pool[i+1:],
                        current_day_budget - candidate.ticket_price_egp
                    )
                    if len(res) == request.places_per_day:
                        return res
                    if len(res) > len(best_seq):
                        best_seq = res
            return best_seq

        best_day_sequence = solve_day([], available_candidates, remaining_budget)
        
        # Build DTOs for best_day_sequence
        for candidate, visit_start, duration in best_day_sequence:
            db_place = candidate_db_map.get(candidate.place_id)
            
            gov_id = None
            if hasattr(db_place, 'location') and db_place.location:
                if hasattr(db_place.location, 'area') and db_place.location.area:
                    gov_id = db_place.location.area.governorate_id
                    
            if gov_id is not None:
                if gov_id not in governorate_cache:
                    gov = GovernorateRepository.get_by_id(gov_id)
                    governorate_cache[gov_id] = gov.name if gov else ""
                gov_name = governorate_cache[gov_id]
            else:
                gov_name = ""
                
            place_dto = JourneyPlaceDTO(
                place_id=candidate.place_id,
                name=candidate.name,
                governorate_name=gov_name,
                ticket_price_egp=candidate.ticket_price_egp,
                duration_hours=duration,
                total_score=candidate.total_score,
                score_components=candidate.components,
                reason_summary=candidate.reason_summary,
                visit_start=visit_start,
                image_url=_get_place_image_url(candidate.place_id)
            )
            day_places.append(place_dto)
            
            # Deduct the ticket price from the overall remaining budget
            remaining_budget -= candidate.ticket_price_egp
            
            # Remove from pool
            available_candidates.remove(candidate)
            
        if len(day_places) < request.places_per_day:
            deficit = request.places_per_day - len(day_places)
            warnings.append(Warning(
                type='shortage',
                day_number=d,
                place_name=None,
                deficit=deficit
            ))
            
        days.append(JourneyDayDTO(
            day_number=d,
            date=day_date,
            places=day_places
        ))
        
    return days, warnings

def assemble_itinerary(request: JourneyRequest) -> ItineraryResponse:
    ranking_req = _build_ranking_request(request)

    # Request a 3x buffer of candidates to ensure we have backup options
    # if places drop out due to hours conflicts or name deduplication.
    ranking_req.journey_days = request.journey_days * 3

    # Scale candidate selection budget by 10 to prevent the ranking engine
    # from prematurely capping candidate retrieval due to cumulative cost.
    ranking_req.total_budget_egp = request.budget_journey * 10

    # STRICT GOVERNORATE FILTER: use rank_candidates (not rank_candidates_with_expansion)
    # so the result set is always limited to places inside the user-selected governorate.
    # If the governorate has fewer places than requested, the shortage warning mechanism
    # below reports the deficit cleanly — no cross-governorate spill-over occurs.
    result = rank_candidates(ranking_req)

    # Pass the original request to assemble only the requested number of days.
    days, warnings = _assemble_days(result, request)

    total_places = sum(len(d.places) for d in days)
    total_ticket_cost = sum(p.ticket_price_egp for d in days for p in d.places)
    has_shortage = (total_places < request.journey_days * request.places_per_day) or result.has_shortage

    summary = SummaryDTO(
        total_days=request.journey_days,
        total_places=total_places,
        total_ticket_cost_egp=total_ticket_cost,
        has_shortage=has_shortage
    )

    # fallback_trace is always empty now that geo-expansion is disabled.
    return ItineraryResponse(
        summary=summary,
        days=days,
        warnings=warnings,
        fallback_trace=[]
    )
