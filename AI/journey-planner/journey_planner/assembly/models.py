from dataclasses import dataclass
from decimal import Decimal
import datetime
from typing import List, Optional
from journey_planner.ranking.models import ScoreComponent

@dataclass
class JourneyRequest:
    budget_journey: Decimal          # total trip budget in EGP; must be > 0
    start_date: datetime.date        # inclusive; must be <= end_date
    end_date: datetime.date          # inclusive; journey_days = (end - start).days + 1
    governorate_id: int              # FK to GOVERNORATE; must exist
    interest_category_ids: List[int] # 1–3 category IDs; must be non-empty
    places_per_day: int              # slots per day; must be > 0

    @property
    def journey_days(self) -> int:
        return (self.end_date - self.start_date).days + 1

@dataclass
class JourneyPlaceDTO:
    place_id: int
    name: str
    governorate_name: str
    ticket_price_egp: Decimal
    duration_hours: int
    total_score: float
    score_components: List[ScoreComponent]
    reason_summary: str
    visit_start: datetime.time
    image_url: Optional[str] = None

@dataclass
class JourneyDayDTO:
    day_number: int
    date: datetime.date
    places: List[JourneyPlaceDTO]

@dataclass
class Warning:
    type: str                    # 'shortage' | 'hours_conflict'
    day_number: int
    place_name: Optional[str]    # None for shortage warnings; place name for hours_conflict
    deficit: int                 # 0 for hours_conflict; n for shortage

@dataclass
class FallbackTrace:
    governorate_name: str
    distance_km: float
    places_contributed: int

@dataclass
class SummaryDTO:
    total_days: int
    total_places: int
    total_ticket_cost_egp: Decimal
    has_shortage: bool

@dataclass
class ItineraryResponse:
    summary: SummaryDTO
    days: List[JourneyDayDTO]
    warnings: List[Warning]
    fallback_trace: List[FallbackTrace]
