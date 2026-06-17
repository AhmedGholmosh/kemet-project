import pytest
from journey_planner.geo.distance import haversine_km

def test_haversine_same_coordinates():
    assert haversine_km(30.0, 31.0, 30.0, 31.0) == 0.0

def test_haversine_cairo_alexandria():
    cairo_lat, cairo_lon = 30.0444, 31.2357
    alex_lat, alex_lon = 31.2001, 29.9187
    dist = haversine_km(cairo_lat, cairo_lon, alex_lat, alex_lon)
    # Expected distance is around 179-185 km
    assert 179.0 <= dist <= 185.0

def test_haversine_symmetry():
    lat1, lon1 = 30.0, 31.0
    lat2, lon2 = 40.0, 41.0
    dist1 = haversine_km(lat1, lon1, lat2, lon2)
    dist2 = haversine_km(lat2, lon2, lat1, lon1)
    assert dist1 == dist2

def test_haversine_poles_and_equator():
    # North pole to South pole is approx 20015 km (half circumference)
    dist_poles = haversine_km(90.0, 0.0, -90.0, 0.0)
    assert 20000.0 <= dist_poles <= 20030.0
    
    # Equator opposite sides
    dist_equator = haversine_km(0.0, 0.0, 0.0, 180.0)
    assert 20000.0 <= dist_equator <= 20030.0
