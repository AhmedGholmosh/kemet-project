from typing import List
from decimal import Decimal
from .models import RankedPlace, RankedSelectionResult, RankingRequest
from .scorer import build_reason_summary

def select_within_budget(sorted_candidates: List[RankedPlace], request: RankingRequest) -> RankedSelectionResult:
    selected = []
    cumulative_cost = Decimal('0.00')
    
    for cand in sorted_candidates:
        if len(selected) >= request.requested_count:
            break
            
        if cand.ticket_price_egp + cumulative_cost <= request.total_budget_egp:
            cumulative_cost += cand.ticket_price_egp
            cand.cumulative_cost_egp = cumulative_cost
            cand.rank_position = len(selected) + 1
            cand.reason_summary = build_reason_summary(cand)
            selected.append(cand)
            
    shortage = request.requested_count - len(selected)
    
    return RankedSelectionResult(
        journey_id=request.journey_id,
        governorate_id=request.governorate_id,
        requested_count=request.requested_count,
        selected_count=len(selected),
        shortage_count=shortage,
        total_selected_ticket_cost_egp=cumulative_cost,
        selected_places=selected,
        has_shortage=shortage > 0
    )
