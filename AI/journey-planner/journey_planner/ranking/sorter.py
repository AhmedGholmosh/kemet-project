from typing import List
from .models import RankedPlace

def sort_candidates(scored: List[RankedPlace]) -> List[RankedPlace]:
    return sorted(
        scored,
        key=lambda p: (
            -p.total_score,
            -p.category_score,
            p.ticket_price_egp,
            p.place_id
        )
    )
