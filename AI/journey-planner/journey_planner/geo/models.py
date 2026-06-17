from dataclasses import dataclass

@dataclass
class GovernorateCentroid:
    governorate_id: int
    governorate_name: str
    latitude: float
    longitude: float

@dataclass
class GovernorateDistance:
    governorate_id: int
    governorate_name: str
    distance_km: float
    centroid: GovernorateCentroid
