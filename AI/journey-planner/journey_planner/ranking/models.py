from dataclasses import dataclass, field
from decimal import Decimal
from typing import FrozenSet, List
import datetime

@dataclass
class RankingRequest:
    journey_id: int
    governorate_id: int
    journey_days: int
    places_per_day: int
    total_budget_egp: Decimal
    interest_category_ids: FrozenSet[int]

    @property
    def requested_count(self) -> int:
        return self.journey_days * self.places_per_day

@dataclass
class CandidatePlace:
    place_id: int
    name: str
    governorate_id: int
    category_ids: FrozenSet[int]
    ticket_price_egp: Decimal
    opening_time: datetime.time
    closing_time: datetime.time
    duration_hours: int

    @property
    def daily_window_hours(self) -> float:
        open_dt = datetime.datetime.combine(datetime.date.today(), self.opening_time)
        close_dt = datetime.datetime.combine(datetime.date.today(), self.closing_time)
        # handle cross-midnight if necessary, but spec says closing > opening
        if close_dt < open_dt:
            close_dt += datetime.timedelta(days=1)
        return (close_dt - open_dt).total_seconds() / 3600.0

@dataclass
class ScoreComponent:
    name: str
    weight: float
    raw_score: float
    weighted_score: float

SCORE_WEIGHTS = {
    'category': 0.50,
    'budget': 0.25,
    'hours': 0.15,
    'duration': 0.10
}

@dataclass
class RankedPlace:
    place_id: int
    name: str
    rank_position: int
    total_score: float
    category_score: float
    ticket_price_egp: Decimal
    components: List[ScoreComponent]
    cumulative_cost_egp: Decimal
    reason_summary: str

@dataclass
class FallbackGovernorateTrace:
    governorate_id: int
    governorate_name: str
    distance_km: float
    places_contributed: int

@dataclass
class RankedSelectionResult:
    journey_id: int
    governorate_id: int
    requested_count: int
    selected_count: int
    shortage_count: int
    total_selected_ticket_cost_egp: Decimal
    selected_places: List[RankedPlace]
    has_shortage: bool
    fallback_governorates_used: List[FallbackGovernorateTrace] = field(default_factory=list)
