# 📊 API and Data Schemas

This document provides a detailed catalog of the **Data Transfer Objects (DTOs)** and **Database Models** used throughout the Journey Planner service.

---

## 📥 Request DTOs

### 1. `JourneyRequest`
*   **Path**: `journey_planner/assembly/models.py`
*   **Purpose**: Validated structure representing a customer request to compile a new travel itinerary.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `budget_journey` | `Decimal` | Total maximum ticket budget allocated in Egyptian Pounds (EGP). Must be $> 0$. |
| `start_date` | `datetime.date` | Journey arrival/start date. |
| `end_date` | `datetime.date` | Journey departure/end date. Must be $\ge$ `start_date`. |
| `governorate_id` | `int` | Foreign key referencing `GOVERNORATE` table. |
| `interest_category_ids` | `List[int]` | List of 1 to 3 category IDs indicating user travel interests. |
| `places_per_day` | `int` | Target maximum places to visit each calendar day. Must be $> 0$. |

### 2. `RecommendationRequest`
*   **Path**: `journey_planner/recommendation/models.py`
*   **Purpose**: Immutable query context to retrieve tailored place suggestions for a customer.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `user_id` | `int` | Primary key of the requesting user. |
| `governorate_id` | `int` | Primary key of the target administrative area (Governorate). |

---

## 📤 Response DTOs

### 1. `ItineraryResponse`
*   **Path**: `journey_planner/assembly/models.py`
*   **Purpose**: Root object returned by the `/journey/assemble/` view.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `summary` | `SummaryDTO` | Aggregate details (total cost, total places, duration). |
| `days` | `List[JourneyDayDTO]` | Detailed lists of scheduled visits organized by day. |
| `warnings` | `List[Warning]` | Bulletins regarding shortages or scheduling/hour conflicts. |
| `fallback_trace` | `List[FallbackTrace]` | Trace details if locations were pulled from neighboring governorates. |

#### Sub-components of `ItineraryResponse`:

*   **`SummaryDTO`**:
    *   `total_days` (`int`): Total count of days of the journey.
    *   `total_places` (`int`): Count of all visited places.
    *   `total_ticket_cost_egp` (`Decimal`): Total price of tickets required for the trip.
    *   `has_shortage` (`bool`): Flag indicating if some slots could not be filled.
*   **`JourneyDayDTO`**:
    *   `day_number` (`int`): Sequential index (1-based).
    *   `date` (`datetime.date`): Date corresponding to the journey day.
    *   `places` (`List[JourneyPlaceDTO]`): List of places visited.
*   **`JourneyPlaceDTO`**:
    *   `place_id` (`int`): Database ID.
    *   `name` (`str`): Name of the historical attraction.
    *   `governorate_name` (`str`): Governorate name.
    *   `ticket_price_egp` (`Decimal`): Ticket price in Egyptian Pounds.
    *   `duration_hours` (`int`): Expected length of visit.
    *   `total_score` (`float`): Score from matching interest categories and budget.
    *   `visit_start` (`datetime.time`): Dynamic scheduling start time.
*   **`Warning`**:
    *   `type` (`str`): Type of exception (`'shortage'` or `'hours_conflict'`).
    *   `day_number` (`int`): Day on which the warning occurs.
    *   `place_name` (`Optional[str]`): Affected place (or `None` for shortages).
    *   `deficit` (`int`): Number of missing slots for shortages.
*   **`FallbackTrace`**:
    *   `governorate_name` (`str`): Neighboring governorate queried.
    *   `distance_km` (`float`): Spatial distance from original governorate centroid.
    *   `places_contributed` (`int`): Places supplied from this fallback zone.

---

### 2. `RecommendationResponse`
*   **Path**: `journey_planner/recommendation/models.py`
*   **Purpose**: Root object returned by the `/recommendations/` view.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `user_id` | `int` | Primary key of the target User. |
| `governorate_id` | `int` | Primary key of the requested Governorate. |
| `governorate_name` | `str` | Name of the governorate. |
| `user_interests` | `list[str]` | List of all Category Names marked as active interests for the user. |
| `total_places` | `int` | Total count of places matched. |
| `places` | `list[RecommendedPlaceDTO]` | Decoupled list of ranked place elements. |

#### Sub-components of `RecommendationResponse`:

*   **`RecommendedPlaceDTO`**:
    *   `place_id` (`int`): Database ID of the place.
    *   `name` (`str`): Place name.
    *   `governorate_name` (`str`): Name of the governorate the place belongs to.
    *   `ticket_price_egp` (`str`): String-formatted ticket price (e.g. `"120.00"`).
    *   `duration_hours` (`int | None`): Average duration of exploration.
    *   `overlap_score` (`int`): Number of overlapping user interest categories.
    *   `matched_categories` (`list[str]`): Text list of category names that overlap with user interests.

---

## 🗄️ Database Models (`journey_planner/models.py`)

The application maps to the custom MySQL layout using a mixture of **Unmanaged models** (matching the historical `Kemet` schema) and **Managed models** (tracking system itinerary runs).

### Legacy / Unmanaged Models (`managed = False`)

#### `User` (`db_table = 'USER'`)
Represents customer details.
*   `user_id` (`AutoField`, PK, db_column='UserID')
*   `name` (`CharField`, db_column='Name')
*   `email` (`CharField`, db_column='Email')
*   `password` (`CharField`, db_column='Password')
*   `birth_date` (`DateField`, db_column='BirthDate')

#### `Governorate` (`db_table = 'GOVERNORATE'`)
Represents administrative boundaries (e.g., Cairo, Giza, Luxor, Aswan).
*   `governorate_id` (`AutoField`, PK, db_column='GovernorateID')
*   `name` (`CharField`, db_column='GovernorateName')

#### `Area` (`db_table = 'AREA'`)
Represents subdivisions of Governorates.
*   `area_id` (`AutoField`, PK, db_column='AreaID')
*   `name` (`CharField`, db_column='Name')
*   `governorate` (`ForeignKey` to `Governorate`, db_column='GovernorateID')

#### `Location` (`db_table = 'LOCATION'`)
Represents physical coordinates and map attributes.
*   `location_id` (`AutoField`, PK, db_column='LocationID')
*   `area` (`ForeignKey` to `Area`, db_column='AreaID')
*   `latitude` (`DecimalField`, max_digits=11, decimal_places=8, db_column='Latitude')
*   `longitude` (`DecimalField`, max_digits=11, decimal_places=8, db_column='Longitude')
*   `address` (`TextField`, db_column='Address')
*   `map_link` (`TextField`, db_column='MapLink')

#### `Category` (`db_table = 'CATEGORY'`)
Represents historical styles and tags (e.g., Islamic, Pharaonic, Museums).
*   `category_id` (`AutoField`, PK, db_column='CategoryID')
*   `name` (`CharField`, db_column='Name')

#### `Place` (`db_table = 'PLACE'`)
Represents specific points of interest.
*   `place_id` (`AutoField`, PK, db_column='PlaceID')
*   `name` (`CharField`, db_column='Name')
*   `location` (`ForeignKey` to `Location`, db_column='LocationID')
*   `opening_time` (`TimeField`, db_column='opening_time')
*   `closing_time` (`TimeField`, db_column='closing_time')
*   `duration` (`IntegerField`, db_column='duration')

#### `UserInterest` (`db_table = 'USER_INTEREST'`)
Junction table mapping users to their active categories of interest.
*   `user_interest_id` (`AutoField`, PK, db_column='UserInterestID')
*   `user` (`ForeignKey` to `User`, db_column='UserID')
*   `category` (`ForeignKey` to `Category`, db_column='CategoryID')

#### `TicketPlace` (`db_table = 'TICKET_PLACE'`)
Represents entrance ticket prices for a place.
*   `ticket_id` (`AutoField`, PK, db_column='TicketID')
*   `place` (`ForeignKey` to `Place`, db_column='PlaceID')
*   `price_egp` (`DecimalField`, db_column='Price')

---

### Managed Models (`managed = True`)

#### `Journey` (`db_table = 'journey'`)
Tracks compilation instances and execution runs.
*   `journey_id` (`AutoField`, PK)
*   `user` (`ForeignKey` to `User`, null=True)
*   `start_date` (`DateField`)
*   `end_date` (`DateField`)
*   `selected_governorate` (`ForeignKey` to `Governorate`)
*   `budget_egp` (`DecimalField`, max_digits=10, decimal_places=2)
*   `places_per_day` (`IntegerField`)
*   `interest_1_category` (`ForeignKey` to `Category`)
*   `status` (`CharField`, default='validated')

#### `JourneyDay` (`db_table = 'journey_day'`)
Segments compiled journeys into distinct calendar days.
*   `journey_day_id` (`AutoField`, PK)
*   `journey` (`ForeignKey` to `Journey`, related_name='days')
*   `day_number` (`IntegerField`)
*   `date` (`DateField`)

#### `JourneyPlace` (`db_table = 'journey_place'`)
Junction specifying the exact visit schedule sequence for a place on a day.
*   `journey_place_id` (`AutoField`, PK)
*   `journey_day` (`ForeignKey` to `JourneyDay`, related_name='places')
*   `place` (`ForeignKey` to `Place`)
*   `position` (`IntegerField`)
