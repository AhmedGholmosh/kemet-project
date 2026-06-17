# 🔄 System Request and Execution Flow

This document maps the architectural pipelines of the two main service engines in **Journey Planner** using Mermaid diagrams:
1. **Journey Assembly Engine**
2. **Interest-Based Place Recommendation Engine**

---

## 🗺️ 1. Journey Assembly Pipeline

When a client initiates a request to compile a new multi-day travel itinerary via `POST /api/v1/journey/assemble/`, the execution traverses the following sequence:

```mermaid
sequenceDiagram
    autonumber
    actor Client as Frontend Client
    participant View as Assembly View<br/>(views.py)
    participant Validator as Validator<br/>(validators.py)
    participant Service as Assembly Service<br/>(service.py)
    participant Repo as Data Repositories<br/>(repositories.py)
    participant Scorer as Selection & Scoring<br/>(ranking/scorer.py)
    participant Allocator as Day Allocator<br/>(assembly/service.py)
    database DB as MySQL Database

    Client->>View: HTTP POST /api/v1/journey/assemble/ (JSON)
    activate View
    View->>Validator: validate_journey_request(payload)
    activate Validator
    Validator->>Repo: Validate existence of Governorate / Categories
    activate Repo
    Repo->>DB: Query lookup tables
    DB-->>Repo: Match results
    Repo-->>Validator: Lookup confirm
    deactivate Repo
    Validator-->>View: Returns (JourneyRequest DTO, errors)
    deactivate Validator

    alt Validation Errors Present
        View-->>Client: HTTP 400 Bad Request (Errors JSON)
    else Validation Successful
        View->>Service: assemble_itinerary(JourneyRequest DTO)
        activate Service
        
        Service->>Repo: get_candidate_places(governorate_id, categories)
        activate Repo
        Repo->>DB: Select matching Places + Locations + Tickets
        DB-->>Repo: Candidate recordset
        Repo-->>Service: List[Place]
        deactivate Repo

        alt Candidates < Slots Required
            Service->>Repo: get_fallback_places_from_adjacent(gov_centroid)
            activate Repo
            Repo->>DB: Geospatial proximity scan
            DB-->>Repo: Adjacent governorate places
            Repo-->>Service: List[FallbackPlace]
            deactivate Repo
        end

        Service->>Scorer: rank_places(candidates, interests, budget)
        activate Scorer
        Scorer-->>Service: Decoupled scored & sorted place list
        deactivate Scorer

        Service->>Allocator: allocate_days_and_slots(sorted_places, places_per_day)
        activate Allocator
        Note over Allocator: Loops through travel days,<br/>allocates slots, computes<br/>dynamic coordinate distances,<br/>and schedules opening times.
        Allocator-->>Service: Structured Itinerary DTO
        deactivate Allocator

        Service-->>View: ItineraryResponse DTO
        deactivate Service

        View-->>Client: HTTP 200 OK (Serialized JSON)
    end
    deactivate View
```

---

## 🎯 2. Interest-Based Recommendation Pipeline

When a client initiates a request to pull ranked location suggestions via `POST /api/v1/recommendations/`, the flow follows this pattern:

```mermaid
sequenceDiagram
    autonumber
    actor Client as Frontend Client
    participant View as Recommendation View<br/>(views.py)
    participant Validator as Validator<br/>(validators.py)
    participant Service as Recommendation Service<br/>(service.py)
    participant Repo as Data Repositories<br/>(repositories.py)
    database DB as MySQL Database

    Client->>View: HTTP POST /api/v1/recommendations/ (JSON)
    activate View
    View->>Validator: validate_recommendation_request(payload)
    activate Validator
    
    Validator->>DB: Check User & Governorate existence
    DB-->>Validator: Confirmation boolean
    Validator->>DB: Check UserInterest records
    DB-->>Validator: Active user categories count
    
    Validator-->>View: Returns errors dictionary
    deactivate Validator

    alt Validation Errors Present
        View-->>Client: HTTP 400 Bad Request (Errors JSON)
    else Validation Successful
        View->>Service: get_recommendations(RecommendationRequest DTO)
        activate Service
        
        Service->>Repo: get_user_interests(user_id)
        activate Repo
        Repo->>DB: SELECT * FROM USER_INTEREST WHERE UserID = user_id
        DB-->>Repo: list of interest IDs
        Repo-->>Service: list[Category]
        deactivate Repo

        Service->>Repo: get_places_in_governorate(governorate_id)
        activate Repo
        Repo->>DB: Query places located in target Governorate
        DB-->>Repo: Place entities
        Repo-->>Service: list[Place]
        deactivate Repo

        Note over Service: Calculates Overlap Scores:<br/>1. Compares place categories against user interests (50%)<br/>2. Checks ticket price against budget norms (25%)<br/>3. Evaluates operating hours & explore duration.

        Service-->>View: RecommendationResponse DTO
        deactivate Service

        View-->>Client: HTTP 200 OK (Serialized JSON)
    end
    deactivate View
```
