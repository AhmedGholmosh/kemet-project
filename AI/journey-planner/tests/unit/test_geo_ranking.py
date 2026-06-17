import pytest
from journey_planner.geo.models import GovernorateCentroid, GovernorateDistance
from journey_planner.geo.ranking import nearest_governorates

def test_nearest_single_neighbour():
    selected = GovernorateCentroid(1, "Cairo", 30.0, 31.0)
    neighbour = GovernorateCentroid(2, "Alexandria", 31.0, 30.0)
    
    result = nearest_governorates(selected, [neighbour])
    
    assert len(result) == 1
    assert result[0].governorate_id == 2
    assert result[0].governorate_name == "Alexandria"
    assert result[0].distance_km > 0.0

def test_nearest_multiple_neighbours():
    selected = GovernorateCentroid(1, "Cairo", 30.0, 31.0)
    # n1 is closer than n2
    n1 = GovernorateCentroid(2, "Near", 30.1, 31.1)
    n2 = GovernorateCentroid(3, "Far", 31.0, 32.0)
    
    result = nearest_governorates(selected, [n2, n1])
    
    assert len(result) == 2
    assert result[0].governorate_id == 2
    assert result[1].governorate_id == 3
    assert result[0].distance_km < result[1].distance_km

def test_nearest_equal_distance_tie_break():
    selected = GovernorateCentroid(1, "Center", 30.0, 31.0)
    # Same point, so same distance (0 km) to center for both
    n1 = GovernorateCentroid(5, "A", 30.0, 31.0)
    n2 = GovernorateCentroid(3, "B", 30.0, 31.0)
    
    # Should sort by id ascending -> 3 then 5
    result = nearest_governorates(selected, [n1, n2])
    
    assert len(result) == 2
    assert result[0].governorate_id == 3
    assert result[1].governorate_id == 5

def test_nearest_empty_others():
    selected = GovernorateCentroid(1, "Cairo", 30.0, 31.0)
    result = nearest_governorates(selected, [])
    assert result == []

def test_nearest_determinism():
    selected = GovernorateCentroid(1, "Cairo", 30.0, 31.0)
    # same points, same distance
    n1 = GovernorateCentroid(5, "A", 30.0, 31.0)
    n2 = GovernorateCentroid(3, "B", 30.0, 31.0)
    n3 = GovernorateCentroid(4, "C", 31.0, 32.0)
    
    result1 = nearest_governorates(selected, [n1, n2, n3])
    result2 = nearest_governorates(selected, [n3, n2, n1])
    
    assert [r.governorate_id for r in result1] == [r.governorate_id for r in result2]
    assert [r.distance_km for r in result1] == [r.distance_km for r in result2]
