# 🏛️ System Architecture

This document presents the high-level system architecture, design principles, and component divisions implemented in **Journey Planner**.

---

## 🎯 Architectural Design Goals

The Journey Planner service is architected to achieve:
1.  **Strict Decoupling**: Separate concerns between views (controllers), services (business logic), repositories (data access), and models.
2.  **High Extensibility**: Easy addition of new scoring rules, sorting criteria, and database entities.
3.  **High Testability**: Allowing services and scorers to be unit-tested in isolation without triggering active database connections (using mock models and in-memory databases).
4.  **Production-Ready Structure**: Replacing nested configuration schemes with a clean, root-level module structure (`config/`).

---

## 🗺️ Layered Architecture Pattern

The system implements a classic **Layered/Clean Architecture** structure:

```
┌────────────────────────────────────────────────────────┐
│                   Frontend / Client                    │
│    (HTML5 / Fetch API Client / ui_test.html Dashboard) │
└───────────────────────────┬────────────────────────────┘
                            │ HTTP Request (JSON)
                            ▼
┌────────────────────────────────────────────────────────┐
│                       Views Layer                      │
│     (Django CSRF-exempt JSON views / Views Dispatcher) │
└───────────────────────────┬────────────────────────────┘
                            │ Request DTO
                            ▼
┌────────────────────────────────────────────────────────┐
│                      Services Layer                    │
│      (Itinerary Compiler / Recommendations engine)     │
└──────────────┬──────────────────────────┬──────────────┘
               │                          │
               ▼                          ▼
┌────────────────────────┐      ┌────────────────────────┐
│     Ranking Subsystem  │      │     Geo Subsystem      │
│   (Scorers / Selectors)│      │  (Haversine Distance)  │
└──────────────┬─────────┘      └─────────┬──────────────┘
               │                          │
               └────────────┬─────────────┘
                            │ Repository Call
                            ▼
┌────────────────────────────────────────────────────────┐
│                   Repositories Layer                   │
│   (Encapsulated Django DB Queries & centoid math)      │
└───────────────────────────┬────────────────────────────┘
                            │ ORM Entity
                            ▼
┌────────────────────────────────────────────────────────┐
│                   Database / Models                    │
│    (Managed Tables & Legacy MySQL Schema / Kemet DB)   │
└────────────────────────────────────────────────────────┘
```

---

## 📦 Core Component Division

The application `journey_planner` is organized into clean, focused sub-packages:

### 1. **`assembly/` (Itinerary Generator)**
Responsible for compiling multi-day travel itineraries.
*   **Views (`assembly/views.py`)**: Receives POST payloads, performs CORS preflight handling, calls the request validator, and invokes the assembly service.
*   **Validators (`assembly/validators.py`)**: Validates input data types, constraints (e.g. travel duration must be between 1 and 7 days), and confirms database record matches.
*   **Service (`assembly/service.py`)**: Gathers candidate places, runs the geospatial fallback scanner if places are scarce, orders candidate locations via the ranking scorer, and performs daily schedule allocation.
*   **Models (`assembly/models.py`)**: Contains data transfer objects (DTOs) for request/response encapsulation (`JourneyRequest`, `ItineraryResponse`, `JourneyDayDTO`, etc.).

### 2. **`recommendation/` (Interest Recommender)**
Generates sorted place recommendations for a given customer.
*   **Service (`recommendation/service.py`)**: Extracts the user's active interests, queries local places, computes utility matching scores, and provides structured justifications.

### 3. **`ranking/` (Weighted Match Scorer)**
A standalone, zero-dependency sub-package designed to rate and sort locations.
*   **Scorer (`ranking/scorer.py`)**: Contains formulas evaluating category matching ratios, ticket pricing/budget checks, and explore time allocations.
*   **Selector (`ranking/selector.py`)**: Truncates candidate lists and manages shortage counters.
*   **Sorter (`ranking/sorter.py`)**: Fast-sorting implementation organizing places in descending order of utility scores.

### 4. **`geo/` (Geographic Utilities)**
Performs geospatial calculations between coordinates.
*   Calculates relative distances in kilometers using the **Haversine formula**.
*   Facilitates neighboring governorate searches for geospatial fallback tracing.

### 5. **`lookup/` (Metadata Resources)**
Exposes fast read-only lookup endpoints serving the UI frontend.
*   Returns alphabetical lists of Governorates and Category tags.

---

## 🚀 Key Design Highlights

*   **Geospatial Centroid Fallback**: The system does not fail if a Governorate lacks sufficient candidate places. Instead, it queries closest neighboring Governorates by measuring distances between coordinate centroids, cleanly maintaining schedule sizes.
*   **Environment-Driven Configs**: All database configuration keys read directly from environment variables (`DB_HOST`, `DB_USER`, `DB_PASSWORD`), with safe hardcoded fallbacks to support seamless local developer setups.
*   **Decoupled Scorer**: The `ranking` sub-package is completely isolated from the database ORM, depending only on primitive types and clean dataclasses. This allows the scoring logic to be easily updated or tested.
