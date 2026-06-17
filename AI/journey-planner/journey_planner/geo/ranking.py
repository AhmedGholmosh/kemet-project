from typing import List
from .models import GovernorateCentroid, GovernorateDistance
from .distance import haversine_km

def nearest_governorates(selected: GovernorateCentroid, others: List[GovernorateCentroid]) -> List[GovernorateDistance]:
    distances = []
    for other in others:
        dist_km = haversine_km(selected.latitude, selected.longitude, other.latitude, other.longitude)
        distances.append(GovernorateDistance(
            governorate_id=other.governorate_id,
            governorate_name=other.governorate_name,
            distance_km=dist_km,
            centroid=other
        ))
    
    return sorted(distances, key=lambda d: (d.distance_km, d.governorate_id))
