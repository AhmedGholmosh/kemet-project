# 🧬 Core Models, Services, and Scoring Engine

This document details the internal Django ORM models, data access repositories, business services, and the mathematical formulas behind the **Weighted Scoring and Ranking Engine**.

---

## 🗃️ 1. Core Django ORM Architecture

Journey Planner decouples database entities using the **Repository Pattern** and separate **Managed** and **Unmanaged** Django models. All models live in `journey_planner/models.py`.

*   **Unmanaged Models (`managed = False`)**: Map strictly to pre-existing tables in the legacy MySQL database `Kemet` (e.g. `USER`, `PLACE`, `CATEGORY`). The system treats these as read-only.
*   **Managed Models (`managed = True`)**: Created and migrated by the Journey Planner service to persist historical itinerary generation runs (`journey`, `journey_day`, `journey_place`).

---

## 📁 2. Data Access Layer (`repositories.py`)

The application encapsulates query logic within dedicated static helper methods in `journey_planner/repositories.py`.

*   **`GovernorateRepository`**:
    *   `exists(gov_id: int) -> bool`: Checks if a Governorate ID exists.
    *   `get_centroid(gov_id: int) -> tuple[float, float]`: Resolves the centroid coordinate of a Governorate for geospatial distance checking.
    *   `get_closest_governorates(gov_id: int, limit: int) -> list[tuple[int, str, float]]`: Orders adjacent Governorates by geographic distance (in kilometers).
*   **`CategoryRepository`**:
    *   `exists(cat_id: int) -> bool`: Checks if a Category ID exists.
*   **`PlaceRepository`**:
    *   `get_candidate_places(gov_id: int, category_ids: list[int]) -> list[Place]`: Queries candidate locations within a Governorate that match requested categories.

---

## ⚙️ 3. Core Business Services (`services.py`)

Business execution logic is divided into two decoupled layers:

### A. Journey Assembly Service (`assembly/service.py`)
Responsible for compiling multi-day travel schedules:
1.  **Candidate Gathering**: Queries matching places in the target governorate.
2.  **Geospatial Fallback Trace**: If the target governorate has fewer matches than needed for the schedule size (`days * places_per_day`), the service runs a proximity query using `GovernorateRepository.get_closest_governorates()` to pull candidate places from closest neighboring governorates until the slot quota is met.
3.  **Scoring & Ranking**: Invokes the `ranking/scorer.py` engine.
4.  **Day-by-Day Allocation**: Distributes sorted places to consecutive journey days.
    *   Computes dynamic geospatial travel distances between sequential places using the **Haversine formula**.
    *   Calculates arrival and departure windows, checking for opening/closing hour conflicts.
    *   Warns the user if a day suffers from location shortages (`'shortage'`) or operating hours conflicts (`'hours_conflict'`).

### B. Place Recommendation Service (`recommendation/service.py`)
Provides ranked lists of places:
1.  Loads the specific user's saved interest categories from `USER_INTEREST`.
2.  Collects all places in the target governorate.
3.  Evaluates place matching scores and provides structured justifications.

---

## 🧮 4. The Weighted Scoring Engine

Every place is scored using a multi-criteria utility function with normalized raw scores. The final score $S \in [0.0, 1.0]$.

### ⚖️ Score Weights (`SCORE_WEIGHTS`)

The relative weights assigned to different scoring dimensions are defined in `ranking/models.py`:

$$\text{Weight}_{\text{category}} = 0.50 \quad (50\%)$$
$$\text{Weight}_{\text{budget}} = 0.25 \quad (25\%)$$
$$\text{Weight}_{\text{hours}} = 0.15 \quad (15\%)$$
$$\text{Weight}_{\text{duration}} = 0.10 \quad (10\%)$$

---

### 📝 Mathematical Formulations

#### 1. Category Overlap Score ($S_{\text{category}}$)
Measures how closely the place categories align with the user's requested interests. Let $C_p$ be the set of categories for place $p$, and $I_u$ be the set of user interest categories:

$$S_{\text{category}} = \frac{|C_p \cap I_u|}{|I_u|}$$

*   **Example**: If the user is interested in categories `[Pharaonic, Islamic, Museums]` (size 3) and Karnak Temple is categorized under `[Pharaonic]` (overlap size 1), the raw score is $1 / 3 = 0.333$. The weighted category score is:
    
    $$0.333 \times 0.50 = 0.167$$

---

#### 2. Budget Matching Score ($S_{\text{budget}}$)
Measures the cost impact of the place's ticket price relative to the total journey budget. High ticket costs relative to the budget depress this score, while free or cheap tickets maximize it.

Let $T_p$ be the ticket price of place $p$, and $B_{\text{total}}$ be the total journey budget:

$$S_{\text{budget}} = \max\left(0.0, \, 1.0 - \frac{T_p}{B_{\text{total}}}\right)$$

*   **Example**: If the total budget is $1000$ EGP and the place ticket price is $100$ EGP:
    
    $$S_{\text{budget}} = 1.0 - \frac{100}{1000} = 0.90$$
    
    The weighted budget score is:
    
    $$0.90 \times 0.25 = 0.225$$

---

#### 3. Operating Hours Score ($S_{\text{hours}}$)
Checks the overall daily availability window. In the current iteration, this represents a default normalized score of $1.0$ (since candidates are filtered pre-selection for open windows):

$$S_{\text{hours}} = 1.0$$
$$\text{Weighted Hours Score} = 1.0 \times 0.15 = 0.15$$

---

#### 4. Exploration Duration Score ($S_{\text{duration}}$)
Represents the target exploration duration index. In the current iteration, this represents a baseline normalized score of $1.0$:

$$S_{\text{duration}} = 1.0$$
$$\text{Weighted Duration Score} = 1.0 \times 0.10 = 0.10$$

---

### 🏁 Final Composite Score Formula

The total ranking score for place $p$ under query $q$ is computed as:

$$S_{\text{total}} = (S_{\text{category}} \times 0.50) + (S_{\text{budget}} \times 0.25) + (S_{\text{hours}} \times 0.15) + (S_{\text{duration}} \times 0.10)$$

Places are sorted in descending order of $S_{\text{total}}$ during selection.
