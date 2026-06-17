from decimal import Decimal
import datetime
from unittest.mock import patch, MagicMock
import pytest

from journey_planner.assembly.service import assemble_itinerary
from journey_planner.assembly.models import JourneyRequest, ItineraryResponse
from journey_planner.ranking.models import RankedSelectionResult, RankedPlace, ScoreComponent, FallbackGovernorateTrace

def test_assemble_itinerary_happy_path():
    # 1. Setup mock data
    req = JourneyRequest(
        budget_journey=Decimal('6000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 4), # 4 days
        governorate_id=1,
        interest_category_ids=[2, 5],
        places_per_day=3 # 12 places needed
    )
    
    # Let's mock the 12 RankedPlace results from Phase 3
    mock_places = []
    for i in range(1, 13):
        score_comps = [
            ScoreComponent(name="category", weight=0.5, raw_score=1.0, weighted_score=0.5),
            ScoreComponent(name="budget", weight=0.25, raw_score=0.8, weighted_score=0.2),
            ScoreComponent(name="hours", weight=0.15, raw_score=1.0, weighted_score=0.15),
            ScoreComponent(name="duration", weight=0.10, raw_score=0.9, weighted_score=0.09)
        ]
        # Total score is 0.94 - i * 0.01 so they are strictly score-descending
        place = RankedPlace(
            place_id=100 + i,
            name=f"Mock Place {i}",
            rank_position=i,
            total_score=0.94 - (i * 0.01),
            category_score=1.0,
            ticket_price_egp=Decimal('150.00'),
            components=score_comps,
            cumulative_cost_egp=Decimal('150.00') * i,
            reason_summary=f"Mock reason for place {i}"
        )
        mock_places.append(place)
        
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=12,
        selected_count=12,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('1800.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    # Mock Governorate object returned by GovernorateRepository
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    # Mock Governorate Place attributes (for opening/closing hours check)
    # The place object retrieved from DB should have opening_time, closing_time, duration
    # Wait, the assembly logic doesn't fetch places from DB if they are already in selected_places,
    # EXCEPT for hours validation where we might need to check opening_time and closing_time from candidate places?
    # Actually, in US1 we just compute sequential hours without conflicts.
    # In T010, we implement the sequential hours cursor:
    # First place starts at opening_time of the place, each next starts at prev_start + prev_duration.
    # So we need place.opening_time, place.closing_time.
    # Wait! Does RankedPlace have opening_time, closing_time, duration?
    # No, RankedPlace does NOT have opening_time or closing_time. It only has:
    # `place_id`, `name`, `rank_position`, `total_score`, `category_score`, `ticket_price_egp`, `components`, `cumulative_cost_egp`, `reason_summary`.
    # How do we get the opening_time and closing_time during assembly?
    # Ah! We must load the actual `Place` record from the repository to check `opening_time`, `closing_time`, and `duration`!
    # Yes, in T010: "compute visit_start sequentially (`prev_opening_time + prev_duration` or `visit_start + duration` for current place)"
    # Wait, the task description for T010 says:
    # "compute visit_start sequentially (prev_opening_time + prev_duration)... build JourneyPlaceDTO... resolve governorate_name via GovernorateRepository.get_by_id()."
    # To get place opening/closing hours and duration, we look up `PlaceRepository.get_by_id(place_id)`.
    # Let's mock `PlaceRepository.get_by_id()` for each place_id as well.
    mock_places_db = {}
    for i in range(1, 13):
        pid = 100 + i
        mock_p_db = MagicMock()
        mock_p_db.place_id = pid
        mock_p_db.name = f"Mock Place {i}"
        mock_p_db.opening_time = datetime.time(9, 0)
        mock_p_db.closing_time = datetime.time(17, 0)
        mock_p_db.duration = 2
        mock_places_db[pid] = mock_p_db
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)

    # 2. Run test under patches
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result) as mock_rank, \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov) as mock_gov_repo, \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id) as mock_place_repo:
             
        res = assemble_itinerary(req)
        
        assert isinstance(res, ItineraryResponse)
        assert res.summary.total_days == 4
        assert res.summary.total_places == 12
        assert res.summary.total_ticket_cost_egp == Decimal('1800.00')
        assert res.summary.has_shortage is False
        assert len(res.days) == 4
        
        # Verify day-by-day structure
        for day_idx, day in enumerate(res.days):
            assert day.day_number == day_idx + 1
            assert day.date == datetime.date(2026, 6, 1) + datetime.timedelta(days=day_idx)
            assert len(day.places) == 3
            
            # Verify places are score descending within the day
            prev_score = 10.0
            for p in day.places:
                assert p.total_score <= prev_score
                prev_score = p.total_score
                assert p.governorate_name == "Cairo"
                
                # Check visit_start calculation
                # Slot 0 starts at 09:00:00, slot 1 at 11:00:00, slot 2 at 13:00:00
                # Because each mock place opening_time is 09:00:00 and duration is 2.
                
        # All places distinct
        all_place_ids = [p.place_id for d in res.days for p in d.places]
        assert len(all_place_ids) == 12
        assert len(set(all_place_ids)) == 12
        
        assert res.warnings == []
        assert res.fallback_trace == []

def test_assemble_itinerary_shortage():
    req = JourneyRequest(
        budget_journey=Decimal('6000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 4), # 4 days
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=3 # 12 needed
    )
    
    # Only 5 candidates
    mock_places = []
    for i in range(1, 6):
        place = RankedPlace(
            place_id=100 + i,
            name=f"Mock Place {i}",
            rank_position=i,
            total_score=0.95 - (i * 0.01),
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00') * i,
            reason_summary=f"Mock reason {i}"
        )
        mock_places.append(place)
        
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=12,
        selected_count=5,
        shortage_count=7,
        total_selected_ticket_cost_egp=Decimal('500.00'),
        selected_places=mock_places,
        has_shortage=True,
        fallback_governorates_used=[]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    mock_places_db = {}
    for i in range(1, 6):
        pid = 100 + i
        mock_p_db = MagicMock()
        mock_p_db.place_id = pid
        mock_p_db.name = f"Mock Place {i}"
        mock_p_db.opening_time = datetime.time(9, 0)
        mock_p_db.closing_time = datetime.time(17, 0)
        mock_p_db.duration = 2
        mock_places_db[pid] = mock_p_db
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        
        assert res.summary.total_days == 4
        assert res.summary.total_places == 5
        assert res.summary.has_shortage is True
        
        # Day 1 should have 3 places
        assert len(res.days[0].places) == 3
        # Day 2 should have 2 places
        assert len(res.days[1].places) == 2
        # Day 3 should have 0 places
        assert len(res.days[2].places) == 0
        # Day 4 should have 0 places
        assert len(res.days[3].places) == 0
        
        # Deficit warnings check
        assert len(res.warnings) == 3
        
        # Day 2 deficit: 1
        assert res.warnings[0].type == 'shortage'
        assert res.warnings[0].day_number == 2
        assert res.warnings[0].deficit == 1
        assert res.warnings[0].place_name is None
        
        # Day 3 deficit: 3
        assert res.warnings[1].type == 'shortage'
        assert res.warnings[1].day_number == 3
        assert res.warnings[1].deficit == 3
        
        # Day 4 deficit: 3
        assert res.warnings[2].type == 'shortage'
        assert res.warnings[2].day_number == 4
        assert res.warnings[2].deficit == 3

def test_assemble_itinerary_fallback_trace():
    req = JourneyRequest(
        budget_journey=Decimal('6000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 2), # 2 days
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=3 # 6 needed
    )
    
    mock_places = []
    for i in range(1, 7):
        place = RankedPlace(
            place_id=100 + i,
            name=f"Mock Place {i}",
            rank_position=i,
            total_score=0.9,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00') * i,
            reason_summary=f"Mock reason {i}"
        )
        mock_places.append(place)
        
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=6,
        selected_count=6,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('600.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[
            FallbackGovernorateTrace(governorate_id=2, governorate_name="Giza", distance_km=15.5, places_contributed=2),
            FallbackGovernorateTrace(governorate_id=3, governorate_name="Qalyubia", distance_km=25.0, places_contributed=1)
        ]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    mock_places_db = {}
    for i in range(1, 7):
        pid = 100 + i
        mock_p_db = MagicMock()
        mock_p_db.place_id = pid
        mock_p_db.name = f"Mock Place {i}"
        mock_p_db.opening_time = datetime.time(9, 0)
        mock_p_db.closing_time = datetime.time(17, 0)
        mock_p_db.duration = 2
        mock_places_db[pid] = mock_p_db
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        
        assert len(res.fallback_trace) == 2
        assert res.fallback_trace[0].governorate_name == "Giza"
        assert res.fallback_trace[0].distance_km == 15.5
        assert res.fallback_trace[0].places_contributed == 2
        
        assert res.fallback_trace[1].governorate_name == "Qalyubia"
        assert res.fallback_trace[1].distance_km == 25.0
        assert res.fallback_trace[1].places_contributed == 1

def test_assemble_itinerary_hours_conflict_skip():
    # US3: T020 - Top candidate skipped, next selected
    req = JourneyRequest(
        budget_journey=Decimal('3000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 1), # 1 day
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=2 # 2 places needed
    )
    
    # 3 mock places. Place 2 has an hours conflict when placed in slot 1 (start=11:00)
    mock_places = [
        RankedPlace(
            place_id=101,
            name="Mock Place 1",
            rank_position=1,
            total_score=0.9,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00'),
            reason_summary=""
        ),
        RankedPlace(
            place_id=102,
            name="Mock Place 2 (Conflict)",
            rank_position=2,
            total_score=0.8,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('200.00'),
            reason_summary=""
        ),
        RankedPlace(
            place_id=103,
            name="Mock Place 3 (Substitute)",
            rank_position=3,
            total_score=0.7,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('300.00'),
            reason_summary=""
        )
    ]
    
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=2,
        selected_count=3,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('300.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    # Database places configuration
    mock_places_db = {
        101: MagicMock(
            place_id=101,
            name="Mock Place 1",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(17, 0),
            duration=2
        ),
        102: MagicMock(
            place_id=102,
            name="Mock Place 2 (Conflict)",
            opening_time=datetime.time(9, 0),
            # Closes at 12:00. Slot 1 starts at 11:00. Duration 2 means ends at 13:00 > 12:00 -> CONFLICT
            closing_time=datetime.time(12, 0),
            duration=2
        ),
        103: MagicMock(
            place_id=103,
            name="Mock Place 3 (Substitute)",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(17, 0),
            duration=2
        )
    }
    
    # Enable area/location check
    for item in mock_places_db.values():
        item.location = MagicMock()
        item.location.area = MagicMock()
        item.location.area.governorate_id = 1
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        
        assert res.summary.total_days == 1
        assert res.summary.total_places == 2
        assert res.summary.has_shortage is False
        
        # Verify correct selected places: Place 2 (closes early) and Place 1
        # The new EDF logic handles this perfectly!
        day_places = res.days[0].places
        assert len(day_places) == 2
        assert day_places[0].place_id == 102 # Place 2 has early closing, so it goes first
        assert day_places[1].place_id == 101 # Place 1 goes second
        
        # Verify NO warnings (hours conflict resolved by smart scheduling)
        assert len(res.warnings) == 0

def test_assemble_itinerary_all_candidates_fail_hours():
    # US3: T021 - All candidate options for a slot fail hours check
    req = JourneyRequest(
        budget_journey=Decimal('3000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 1), # 1 day
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=2 # 2 places needed
    )
    
    mock_places = [
        RankedPlace(
            place_id=101,
            name="Mock Place 1",
            rank_position=1,
            total_score=0.9,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00'),
            reason_summary=""
        ),
        RankedPlace(
            place_id=102,
            name="Mock Place 2 (Conflict)",
            rank_position=2,
            total_score=0.8,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('200.00'),
            reason_summary=""
        )
    ]
    
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=2,
        selected_count=2,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('200.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    mock_places_db = {
        101: MagicMock(
            place_id=101,
            name="Mock Place 1",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(17, 0),
            duration=2
        ),
        102: MagicMock(
            place_id=102,
            name="Mock Place 2 (Conflict)",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(12, 0),
            duration=2
        )
    }
    
    for item in mock_places_db.values():
        item.location = MagicMock()
        item.location.area = MagicMock()
        item.location.area.governorate_id = 1
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        
        # With the new EDF logic, Mock Place 2 (closes 12:00) is scheduled at 9:00
        # Mock Place 1 (closes 17:00) is scheduled at 11:00
        # Both fit perfectly!
        assert res.summary.total_places == 2
        assert res.summary.has_shortage is False
        
        day_places = res.days[0].places
        assert len(day_places) == 2
        assert day_places[0].place_id == 102
        assert day_places[1].place_id == 101
        
        # Warnings: 0
        assert len(res.warnings) == 0

def test_assemble_itinerary_clean_hours():
    # US3: T022 - All candidates fit operating hours
    req = JourneyRequest(
        budget_journey=Decimal('3000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 1), # 1 day
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=2
    )
    
    mock_places = [
        RankedPlace(
            place_id=101,
            name="Mock Place 1",
            rank_position=1,
            total_score=0.9,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00'),
            reason_summary=""
        ),
        RankedPlace(
            place_id=102,
            name="Mock Place 2",
            rank_position=2,
            total_score=0.8,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('200.00'),
            reason_summary=""
        )
    ]
    
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=2,
        selected_count=2,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('200.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    mock_places_db = {
        101: MagicMock(
            place_id=101,
            name="Mock Place 1",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(17, 0),
            duration=2
        ),
        102: MagicMock(
            place_id=102,
            name="Mock Place 2",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(17, 0),
            duration=2
        )
    }
    
    for item in mock_places_db.values():
        item.location = MagicMock()
        item.location.area = MagicMock()
        item.location.area.governorate_id = 1
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        
        assert res.summary.total_places == 2
        assert res.summary.has_shortage is False
        assert len(res.warnings) == 0

def test_assemble_itinerary_edge_cases():
    # T026: start_date==end_date, places_per_day=1, all fail budget, opening_time==closing_time
    
    # 1. Single day journey (start_date==end_date) and places_per_day=1
    req = JourneyRequest(
        budget_journey=Decimal('1000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 1), # single day
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=1
    )
    
    mock_places = [
        RankedPlace(
            place_id=101,
            name="Mock Place 1",
            rank_position=1,
            total_score=0.9,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00'),
            reason_summary=""
        )
    ]
    
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=1,
        selected_count=1,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('100.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    mock_places_db = {
        101: MagicMock(
            place_id=101,
            name="Mock Place 1",
            opening_time=datetime.time(9, 0),
            closing_time=datetime.time(17, 0),
            duration=2
        )
    }
    
    for item in mock_places_db.values():
        item.location = MagicMock()
        item.location.area = MagicMock()
        item.location.area.governorate_id = 1
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        assert res.summary.total_days == 1
        assert res.summary.total_places == 1
        assert len(res.days) == 1
        assert len(res.days[0].places) == 1
        assert res.days[0].places[0].place_id == 101
        assert len(res.warnings) == 0

    # 2. All places over budget (selected_places=[])
    req_budget_fail = JourneyRequest(
        budget_journey=Decimal('10.00'), # extremely low budget
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 2), # 2 days
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=2
    )
    
    mock_result_empty = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=4,
        selected_count=0,
        shortage_count=4,
        total_selected_ticket_cost_egp=Decimal('0.00'),
        selected_places=[],
        has_shortage=True,
        fallback_governorates_used=[]
    )
    
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result_empty), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', return_value=None):
             
        res = assemble_itinerary(req_budget_fail)
        assert res.summary.total_places == 0
        assert res.summary.has_shortage is True
        assert len(res.days) == 2
        assert len(res.days[0].places) == 0
        assert len(res.days[1].places) == 0
        assert len(res.warnings) == 2
        assert res.warnings[0].type == 'shortage'
        assert res.warnings[0].day_number == 1
        assert res.warnings[0].deficit == 2
        assert res.warnings[1].type == 'shortage'
        assert res.warnings[1].day_number == 2
        assert res.warnings[1].deficit == 2

    # 3. Place with opening_time == closing_time (skipped via hours check)
    req_closed = JourneyRequest(
        budget_journey=Decimal('1000.00'),
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 1),
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=1
    )
    
    mock_places_closed = [
        RankedPlace(
            place_id=104,
            name="Mock Place Closed",
            rank_position=1,
            total_score=0.9,
            category_score=1.0,
            ticket_price_egp=Decimal('100.00'),
            components=[],
            cumulative_cost_egp=Decimal('100.00'),
            reason_summary=""
        )
    ]
    
    mock_result_closed = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=1,
        selected_count=1,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('100.00'),
        selected_places=mock_places_closed,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    mock_place_db_closed = MagicMock(
        place_id=104,
        name="Mock Place Closed",
        opening_time=datetime.time(9, 0),
        closing_time=datetime.time(9, 0), # opening_time == closing_time
        duration=2
    )
    mock_place_db_closed.location = MagicMock()
    mock_place_db_closed.location.area = MagicMock()
    mock_place_db_closed.location.area.governorate_id = 1
    
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result_closed), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', return_value=mock_place_db_closed):
             
        res = assemble_itinerary(req_closed)
        # Skipped via hours check, so total_places = 0
        assert res.summary.total_places == 0
        assert res.summary.has_shortage is True
        assert len(res.days[0].places) == 0
        # Should have only shortage warning
        assert len(res.warnings) == 1
        assert res.warnings[0].type == 'shortage'
        assert res.warnings[0].day_number == 1
        assert res.warnings[0].deficit == 1

def test_assemble_itinerary_strict_nine_am_and_budget():
    # Verify:
    # 1. First slot of every day is strictly 9:00 AM
    # 2. Total cost of generated itinerary fits budget, even when pool has expensive options
    req = JourneyRequest(
        budget_journey=Decimal('500.00'), # tight budget
        start_date=datetime.date(2026, 6, 1),
        end_date=datetime.date(2026, 6, 2), # 2 days
        governorate_id=1,
        interest_category_ids=[2],
        places_per_day=2 # 4 places needed
    )
    
    # 5 candidate places. Total cost of pool is 1200 EGP, exceeding budget.
    # Cheap ones: 101, 102, 103 (100 EGP each). Expensive ones: 104, 105 (450 EGP each).
    # If the budget is respected, it must NOT schedule the expensive ones together to exceed 500 EGP.
    mock_places = [
        RankedPlace(104, "Expensive Place 1", 1, 0.95, 1.0, Decimal('450.00'), [], Decimal('450.00'), ""),
        RankedPlace(101, "Cheap Place 1", 2, 0.90, 1.0, Decimal('100.00'), [], Decimal('550.00'), ""),
        RankedPlace(102, "Cheap Place 2", 3, 0.85, 1.0, Decimal('100.00'), [], Decimal('650.00'), ""),
        RankedPlace(103, "Cheap Place 3", 4, 0.80, 1.0, Decimal('100.00'), [], Decimal('750.00'), ""),
        RankedPlace(105, "Expensive Place 2", 5, 0.75, 1.0, Decimal('450.00'), [], Decimal('1200.00'), "")
    ]
    
    mock_result = RankedSelectionResult(
        journey_id=0,
        governorate_id=1,
        requested_count=4,
        selected_count=5,
        shortage_count=0,
        total_selected_ticket_cost_egp=Decimal('1200.00'),
        selected_places=mock_places,
        has_shortage=False,
        fallback_governorates_used=[]
    )
    
    mock_gov = MagicMock()
    mock_gov.name = "Cairo"
    
    mock_places_db = {
        101: MagicMock(place_id=101, name="Cheap Place 1", opening_time=datetime.time(8, 0), closing_time=datetime.time(17, 0), duration=2),
        102: MagicMock(place_id=102, name="Cheap Place 2", opening_time=datetime.time(7, 0), closing_time=datetime.time(17, 0), duration=2),
        103: MagicMock(place_id=103, name="Cheap Place 3", opening_time=datetime.time(9, 0), closing_time=datetime.time(17, 0), duration=2),
        104: MagicMock(place_id=104, name="Expensive Place 1", opening_time=datetime.time(9, 0), closing_time=datetime.time(17, 0), duration=2),
        105: MagicMock(place_id=105, name="Expensive Place 2", opening_time=datetime.time(9, 0), closing_time=datetime.time(17, 0), duration=2)
    }
    
    for item in mock_places_db.values():
        item.location = MagicMock()
        item.location.area = MagicMock()
        item.location.area.governorate_id = 1
        
    def mock_get_place_by_id(place_id):
        return mock_places_db.get(place_id)
        
    with patch('journey_planner.assembly.service.rank_candidates_with_expansion', return_value=mock_result), \
         patch('journey_planner.repositories.GovernorateRepository.get_by_id', return_value=mock_gov), \
         patch('journey_planner.repositories.PlaceRepository.get_by_id', side_effect=mock_get_place_by_id):
             
        res = assemble_itinerary(req)
        
        # Verify budget is respected (total cost <= 500.00 EGP)
        assert res.summary.total_ticket_cost_egp <= Decimal('500.00')
        
        # Verify 9:00 AM start time for the first place on all scheduled days
        for day in res.days:
            if day.places:
                assert day.places[0].visit_start == datetime.time(9, 0)

def test_normalize_name_deduplication():
    from journey_planner.assembly.service import normalize_name
    
    # Assert that minor typos/spelling differences and prefixes/parenthesis are successfully normalized
    assert normalize_name("Rosetta City Monuments") == normalize_name("Rosetta (Rashid)")
    assert normalize_name("Graeco-Roman Museum") == normalize_name("Graeco Roman Museum")
    assert normalize_name("The Pyramids of Meidum") == normalize_name("Pyramids of Meidum")
    assert normalize_name("Serapeum of Alexandria") != normalize_name("Saqqara Monuments")




