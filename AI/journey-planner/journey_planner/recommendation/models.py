from dataclasses import dataclass

@dataclass(frozen=True)
class RecommendationRequest:
    user_id: int
    governorate_id: int

@dataclass
class RecommendedPlaceDTO:
    place_id: int
    name: str
    governorate_name: str
    ticket_price_egp: str        # Decimal serialized as string "150.00"
    duration_hours: int | None
    overlap_score: int           # Count of matching categories
    matched_categories: list[str]  # Names of matching categories

@dataclass
class RecommendationResponse:
    user_id: int
    governorate_id: int
    governorate_name: str
    user_interests: list[str]    # All interest category names
    total_places: int
    places: list[RecommendedPlaceDTO]
