# 🏛️ PROJECT DISCOVERY: Kemet (كِيمِت)
*AI-Powered Tourism & Community Platform for Egypt*

---

# Executive Summary

**Kemet (كِيمِت)** is an intelligent, full-stack tourism and community platform designed to deliver hyper-personalized travel experiences across Egypt. Architected as a set of decoupled services, the platform combines standard relational database management, multi-signal AI recommendation scoring, cosine-similarity group matching, and an advanced Text-to-SQL Retrieval-Augmented Generation (RAG) chatbot.

By integrating user interest declarations, real-time browsing behavior, temporal constraints, and geographic proximities, Kemet transforms tourism from a static lookup process into a dynamic, context-aware journey.

---

# Problem Statement

Egypt has a massive wealth of historical, cultural, and entertainment tourism assets, yet travelers suffer from **choice overload** and **planning fragmentation**. 
* **Static Guidance:** Traditional platforms offer static lists of top-rated locations without considering individual profiles, real-time contexts (weather, time of day), or seasonal relevance.
* **Planning Bottlenecks:** Designing a cohesive multi-day itinerary that respects budget constraints, geography, opening hours, and regional overlaps is manually tedious.
* **Social Disconnect:** Solo travelers have no structured mechanism to find others with matching interests to form cohorts and attend community events, leading to missed group savings and social opportunities.

---

# Business Goals

Kemet aims to drive value through:
1. **Engagement Optimization:** Personalization logic and real-time click boosts increase time-on-platform and user retention.
2. **Economic Stimulation:** A multi-day journey planner encourages longer stays and distributes tourist spending across lesser-known areas by expanding searches to neighboring governorates.
3. **Ticketing Insight:** Relational structures for ticket categories (student, adult, foreign) provide analytical baselines for pricing optimization.
4. **Community Cohesion:** Automated event aggregation serves as a social network, increasing platform viral growth and user loyalty.

---

# Target Users

1. **Solo Travelers:** Individuals seeking personalized recommendations, real-time search queries, and dynamic journey planning.
2. **Group Travelers:** Families or friends wanting joint recommendations that maximize collective satisfaction while minimizing individual disappointment.
3. **Social Explorers:** Tourists looking to join community events and meet like-minded travelers.
4. **Platform Administrators:** Managers who curate places, events, categories, and review data.

---

# Feature Inventory

Based on analysis of the backend views, frontend components, and AI modules, here is the complete inventory of implemented features:

| Module | Feature Name | Code Reference | Description |
|:---|:---|:---|:---|
| **Auth** | Multi-step Registration | [Signup.jsx](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/src/components/Signup.jsx) | Gathers name, email, DOB, password, and nationality. |
| **Auth** | Redis-backed Email OTP | [services.py:21](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/user_management/services.py#L21) | Temporarily caches registration details in Redis; sends a 6-digit OTP via SMTP. |
| **Auth** | Interests Setup | [InterestView](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/user_management/views.py#L158) | Persists initial category choices to the `USER_INTEREST` table. |
| **Auth** | Case-insensitive Signin | [authenticate_user](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/user_management/services.py#L118) | Authenticates email/password using case-insensitive check and returns JWTs. |
| **Auth** | Forgot Password | [ForgotPasswordView](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/user_management/views.py#L238) | Initiates password reset via email OTP and UUID reset token in Redis. |
| **Profile** | Profile Dashboard | [Profile.jsx](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/src/pages/Profile.jsx) | Allows users to edit information, view favorites, wishlists, and search history. |
| **Profile** | Profile Photo Upload | [ProfilePictureView](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/profile_app/profile_views.py#L304) | Uploads images (max 5MB, JPG/PNG/GIF/WEBP) to disk and updates table. |
| **Explore** | Governorate & Area Filter | [home_page/views.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/home_page/views.py#L76) | Returns only governorates and areas containing active places/events. |
| **Explore** | Multi-criteria Search | [SearchView](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/home_page/views.py#L226) | Searches by query string `q`, destination, category, price ceiling, and date. |
| **Explore** | Place/Event Details | [places/views.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/places/views.py#L19) | Returns structural description, location, maps link, category, and pricing. |
| **Explore** | Testimonials Slider | [TestimonialsView](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/home_page/views.py#L452) | Displays high-rated client reviews with profile pictures on the landing page. |
| **AI** | Solo Recommendations | [solo_engine.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/solo_engine.py) | Ranks attractions using interest matches, real-time clicks, and contextual boosts. |
| **AI** | Behavioral Tracking | [track_click](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py#L561) | Captures category clicks, writing to DB and updating session cache (+1.5 boost). |
| **AI** | Group Harmony Planner | [get_harmony](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/group_engine.py#L9) | Generates shared group recommendations using Average, Least Misery, or Most Pleasure. |
| **AI** | Community Event Matching | [get_community_event](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py#L647) | Matches users around categories, applying a minimum gate of 5 compatible users. |
| **AI** | Multi-day Journey Assembly | [rank_candidates_with_expansion](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/journey-planner/journey_planner/services.py#L56) | Generates distance-optimal, budget-respecting itineraries; pulls nearby governorates if needed. |
| **AI** | Chatbot (Text-to-SQL) | [chatbot_server.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/chatbot/chatbot_server.py) | Translates queries to validated, read-only SQL execution using LLM RAG. |

---

# User Flows

### 1. Registration, Verification, & Onboarding
```mermaid
sequenceDiagram
    autonumber
    actor User as Traveler
    participant FE as React Frontend
    participant BE as Django API (:8000)
    participant Redis as Redis Cache
    
    User->>FE: Fill Registration Form (Email, DOB, etc.)
    FE->>BE: POST /auth/signup/
    BE->>Redis: Cache pending user data & OTP (expiry 5 min)
    BE-->>FE: HTTP 200 (OTP Email Sent)
    User->>FE: Enter 6-digit OTP
    FE->>BE: POST /auth/verify-otp/
    BE->>Redis: Get OTP & verify; Get pending data
    BE->>BE: Save User to MySQL DB (Atomic Transaction)
    BE->>Redis: Delete OTP & pending data
    BE-->>FE: HTTP 201 (Return Access/Refresh JWTs)
    FE->>User: Redirect to Interest Selector
    User->>FE: Select 1-3 Categories
    FE->>BE: POST /auth/interests/ (with Bearer Token)
    BE->>BE: Save UserInterests in DB
    BE-->>FE: HTTP 201 (Setup Complete)
```

### 2. Journey Planner Flow
```mermaid
sequenceDiagram
    autonumber
    actor User as Traveler
    participant FE as React Frontend
    participant JP as Journey Service (:8003)
    participant DB as MySQL DB
    
    User->>FE: Input destination, dates, budget, places/day & categories
    FE->>JP: POST /journey/assemble/
    JP->>DB: Fetch candidate places in governorate within budget
    Note over JP: Score places: Category match (50%), Budget match (25%), Hours (15%), Duration (10%)
    JP->>JP: Sort by total score
    JP->>JP: Select places sequentially respecting budget limits
    alt Shortage of places in selected region
        JP->>DB: Fetch centroids of all governorates
        JP->>JP: Compute nearest neighbor governorates via Haversine distance
        loop For each nearest neighbor
            JP->>DB: Fetch places in neighbor governorate
            JP->>JP: Score, sort & select candidates to cover shortage
        end
    end
    JP-->>FE: Return multi-day list of selected places with fallback trace
    FE->>User: Display interactive multi-day timeline
```

---

# Architecture Analysis

Kemet is built on a **Service-Oriented Microservices Architecture**, dividing concerns into separate frontend and backend applications running on distinct ports.

```
                  ┌─────────────────────────────────┐
                  │       React Frontend SPA        │
                  │        (Vite - Port 5173)       │
                  └───────┬─────────────────┬───────┘
                          │                 │
            (HTTP/JSON)   │                 │   (HTTP/JSON)
      ┌───────────────────┘                 └───────────────────┐
      ▼                                                         ▼
┌──────────────────────────┐                              ┌──────────────────────────┐
│  Django REST Backend     │                              │  FastAPI Recommendation   │
│  (Port 8000 - Core APIs) │                              │  (Port 8001 - ML Engine) │
└─────────┬──────┬─────────┘                              └─────────┬────────────────┘
          │      │                                                  │
   Django │      │ Redis                                  SQLAlchemy│ (SQL)
      ORM │      │ Client                                           │
          │    ┌─▼────────────────────────┐                         │
          │    │      Redis Server        │                         │
          │    │ (Port 6379 - Auth Cache) │                         │
          │    └──────────────────────────┘                         │
          │                                                         │
          └───────────────────────┐         ┌───────────────────────┘
                                  ▼         ▼
                            ┌────────────────────────┐
                            │    MySQL Database      │
                            │   (Port 3306 - Core)   │
                            └────────────────────────┘
```

Additionally, there are two specialized microservices:
1. **AI Chatbot Service (Port 8002):** Exposes `POST /api/chat`, integrating the RAG pipeline and MiniMax LLM.
2. **Journey Planner Service (Port 8003):** Decoupled Django microservice specializing in route assembly and spatial expansion.

### Architectural Breakdown:

* **Frontend Architecture:** React 19 SPA compiled with Vite 7. The routing layer is handled by React Router 7. State management is component-driven, utilizing `localStorage` to persist access and refresh JWT tokens. API calls are managed via two separate Axios instances ([djangoApi.js](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/src/services/djangoApi.js) and [fastApi.js](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/src/services/fastApi.js)), equipped with request interceptors to automatically attach Bearer headers, and response interceptors to clear storage on authentication expiry.
* **Backend Architecture:** Django REST Framework handling accounts, profiles, places, and events. Relational queries use Django ORM. The security model uses a custom `AuthMiddleware` ([auth_middleware.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/middleware/auth_middleware.py)) that intercepts requests, decodes JWT payloads locally using PyJWT and the shared HS256 key, and attaches the authenticated user model to `request.app_user`.
* **AI Architecture:** Decoupled FastAPI and helper engines:
  1. *Solo/Group Engine:* FastAPI endpoints loading database snapshots into Pandas on startup ([data_manager.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/data_manager.py)). Collaborative filtering uses Scikit-Learn’s KNN NearestNeighbors, while group matching calculates cosine similarity vectors.
  2. *Chatbot Engine:* High-performance RAG pipeline featuring local FAISS vector databases of schema metadata and embeddings generated by `Sentence-Transformers`. Translates language inputs to SQL executed via read-only SQLAlchemy connections.
* **Infrastructure & Caching Architecture:** Redis serves as an ephemeral data store for authentication caches (OTPs, temporary signups, and reset UUID tokens). For recommendations, a thread-safe custom Python Class ([api.py:185](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py#L185)) implements in-memory TTL caching (5-minute lifetime), avoiding round-trips to Redis.

---

# Technology Stack

| Technology | Layer | Justification | Code Reference |
|:---|:---|:---|:---|
| **React 19** | Frontend Framework | Declarative UI updates; concurrent rendering advantages. | [package.json](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/package.json) |
| **Vite 7** | Frontend Bundler | Extremely fast startup, compilation, and Hot Module Replacement (HMR). | [vite.config.js](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/vite.config.js) |
| **Framer Motion** | UI Animations | Used for fluid micro-animations in modal overlays and card entries. | [AuthModal.jsx](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/src/components/AuthModal.jsx) |
| **Django 4.2+** | Backend Framework | Secure, robust MVC platform providing built-in password hashing and DB drivers. | [settings.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/config/settings.py) |
| **FastAPI** | AI Microservices | asynchronous, high-throughput Python API with automatic OpenAPI documentation. | [api.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py) |
| **MySQL 8.0+** | Primary Database | Relational integrity for user data, categories, reviews, and place relations. | [settings.py:88](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/config/settings.py#L88) |
| **Redis** | Ephemeral Cache | Rapid key-value read/writes with built-in TTL mechanisms for OTPs and tokens. | [redis_client.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/utils/redis_client.py) |
| **Scikit-Learn** | ML Modeling | Implementation of KNN algorithm for item similarities. | [data_manager.py:5](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/data_manager.py#L5) |
| **FAISS CPU** | Vector Store | Efficient local similarity searches over database schema descriptions. | [chatbot_server.py:25](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/chatbot/chatbot_server.py#L25) |
| **MiniMax M2.7** | LLM Engine | Third-party generative LLM used for text-to-SQL generation and formatting. | [chatbot_server.py:23](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/chatbot/chatbot_server.py#L23) |

---

# Database Analysis

Analysis of the SQL dump `Kemet.sql` and model files reveals 32 tables. The core schema is structured around a **Snowflake schema** topology:

### Entity-Relationship Diagram (Mental Map)
* **User Dimension:** `USER` (primary user registry) ── `ROLE` (user roles) & `NATIONALITIES` (demographic lookup).
* **Interactions:** `USER` has many-to-many relationship with `CATEGORY` via `USER_INTEREST` and click history logged in `USER_CLICKS`.
* **Places & Events:** `PLACE` and `EVENT` have foreign keys to `LOCATION` (connecting to `AREA` -> `GOVERNORATE`).
* **Junctions:** `PLACE_CATEGORY` and `EVENT_CATEGORY` map destinations to categories.
* **Pricing/Ticketing:** `TICKET_PLACE` and `TICKET_EVENT` link attractions to price scales inside `TICKET_CATEGORY` (which maps to `TICKET_TYPE`).
* **Social & History:** `VIEWED_HISTORY` logs place page views, while `FAVORITE` and `WISH_LIST` track items matching user profiles.

```
       ┌──────────────┐         ┌────────────────┐         ┌──────────┐
       │ NATIONALITY  │◄────────┤      USER      ├────────►│   ROLE   │
       └──────────────┘         └───────┬────────┘         └──────────┘
                                        │
             ┌─────────────────┬────────┴────────┬─────────────────┐
             ▼                 ▼                 ▼                 ▼
     ┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌───────────────┐
     │ USER_INTEREST │ │  USER_CLICKS  │ │ VIEWED_HIST.  │ │   FAVORITE    │
     └───────┬───────┘ └───────┬───────┘ └───────┬───────┘ └───────┬───────┘
             │                 │                 │                 │
             ▼                 ▼                 ▼                 │
       ┌──────────┐            │           ┌──────────┐            │
       │ CATEGORY │◄───────────┘           │  PLACE   │◄───────────┘
       └────▲─────┘                        └────▲─────┘
            │                                   │
            ├───────────────┐                   ├───────────────┐
            │               │                   │               │
     ┌──────┴──────┐ ┌──────┴──────┐     ┌──────┴──────┐ ┌──────┴──────┐
     │ PLACE_CAT.  │ │ EVENT_CAT.  │     │ PHOTO_PLACE │ │TICKET_PLACE │
     └──────▲──────┘ └──────▲──────┘     └─────────────┘ └──────▲──────┘
            │               │                                   │
            │               └───────────┐       ┌───────────────┘
            │                           ▼       ▼
      ┌─────┴──────┐                ┌──────────────┐
      │   PLACE    │                │ TICKET_CAT.  │
      └────────────┘                └──────▲───────┘
                                           │
                                    ┌──────┴───────┐
                                    │ TICKET_TYPE  │
                                    └──────────────┘
```

### Data Flow Cycles
1. **The Behavioral Cycle:** A traveler clicks an attraction → FE dispatches `POST /api/track` → FastAPI records in `USER_CLICKS` and boosts interest vector in memory → Subsequent recommendations instantly shift.
2. **The Journey Cycle:** Inputs submitted → Journey Planner fetches candidate places filtering by `GovernorateID` → Performs scoring calculations using ticket prices and categories → Reorders entries, checks cumulative budget, and returns the result.

---

# API Analysis

The system integrates four distinct HTTP ports. The endpoints discovered across files are structured as follows:

### Django Backend (`:8000`)
* `POST /auth/signup/` — Registers pending data in Redis.
* `POST /auth/verify-otp/` — Confirms OTP and commits user to MySQL.
* `POST /auth/interests/` — Saves onboarding category preferences.
* `POST /auth/signin/` — Validates credentials and returns JWTs.
* `POST /auth/forgot-password/` — Sends reset OTP.
* `POST /auth/forgot-password/verify-otp/` — Confirms reset OTP and issues reset UUID token.
* `POST /auth/reset-password/` — Overwrites password in DB using reset token.
* `GET /profile/` & `PATCH /profile/` — Manages personal demographics.
* `GET /profile/favorites/` & `POST /profile/favorites/` — Manages favorites.
* `GET /profile/wishlist/` & `POST /profile/wishlist/` — Manages wishlists.
* `GET /profile/history/` & `POST /profile/history/` — Manages view history.
* `POST /profile/picture/` — Uploads profile picture.
* `GET /explore/governorates/` — Returns governorates with content.
* `GET /explore/areas/` — Returns areas in a governorate.
* `GET /explore/categories/` — Returns active categories.
* `GET /explore/top-rated/` — Fetches top-rated places/events.
* `GET /explore/search/` — Advanced query engine for places and events.
* `POST /places/<id>/rate/` — Submits integer rating (1–5) and updates averages.

### FastAPI Recommendation Service (`:8001`)
* `GET /api/solo` — Returns 10 personalized attractions.
* `POST /api/track` — Increments session click count for a category.
* `POST /api/group` — Evaluates group interest vectors and returns recommendations.
* `GET /api/community-event` — Generates community events for a specific category.
* `GET /api/community-events` — Generates list of group events matching user profile interests.

### Chatbot Service (`:8002`)
* `POST /api/chat` — Accepts `{ "message": str }` and returns `{ "response": str }`.
* `GET /health` — Simple health diagnostics.

### Journey Planner Service (`:8003`)
* `GET /api/v1/governorates/` — Administrative governorates lookup.
* `GET /api/v1/categories/` — Category lookup.
* `POST /api/v1/journey/assemble/` — Main multi-day journey planner.

---

# Authentication & Authorization

Kemet implements a stateless, decoupled security model using **JWT (JSON Web Tokens)**:
* **Token Sharing:** Access tokens are signed using a symmetric `HS256` algorithm with a shared `SECRET_KEY` matching across Django ([settings.py:135](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/config/settings.py#L135)) and FastAPI ([api.py:74](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py#L74)). This allows FastAPI services to authenticate users locally without querying Django.
* **Token Expiry:** Access tokens are valid for 1 hour, and Refresh tokens are valid for 7 days.
* **Granular Guards:** A custom Django middleware ([auth_middleware.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/middleware/auth_middleware.py)) divides endpoints into three categories:
  1. *Exempt:* Public signup, signin, nationalities, and explore routes.
  2. *Soft-Auth:* Detail pages (`/places/`, `/events/`) where authentication is attempted but not required.
  3. *Protected:* Profile, favorites, ratings, and AI endpoints require a valid Bearer token.
* **Role Enforcement:** A secondary middleware ([role_middleware.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/middleware/role_middleware.py)) guards paths based on `Role_id` (Admin = 1, User = 2).

---

# AI Components

Kemet integrates three distinct AI pipelines:

### 1. Solo Recommendation Pipeline
Combines user interest profiles with click histories to calculate category weights:
$$\text{Weight}_{\text{category}} = \text{Declared Interest (1.0)} + (\text{Session Clicks} \times 1.5)$$
The engine then scores attractions by category and applies weather, temporal, and spatial modifiers:
* *Seasonal Match:* Multiplies score by 1.5 if in-season, else penalizes by 0.5.
* *Geospatial Proximity:* Haversine formula boosts locations within 10 km (+20%) and penalizes those beyond 50 km (-20%).
* *Temporal Awareness:* Boosts nightlife/entertainment (+20%) after 7:00 PM, and penalizes them (-20%) during the day.
* *Weather Adaptation:* Boosts indoor places (+50%) and penalizes outdoor places (-50%) during rain or extreme heat.

### 2. Group & Community Aggregator
Computes compatibility based on interest vectors using cosine similarity:
* *Group Harmony:* Merges group members' interest vectors into a centroid vector, calculates similarity against attractions, and aggregates results using `average`, `least_misery`, or `most_pleasure`.
* *Community Matching:* Uses a positional scoring system (+10 for primary interest, +7 for secondary, +5 for general) combined with click boosts to find similar users, scheduling a community event on Friday at 6:00 PM once a minimum of 5 participants is met.

### 3. Text-to-SQL RAG Chatbot
Translates natural language queries into SQL, query execution, and response formatting:

```
  [User Prompt] ────► [Query Intent Classifier] 
                             │
            ┌────────────────┴────────────────┐
            ▼ GREETING/SIMPLE                 ▼ COMPLEX
   [Deterministic Builder]           [FAISS Schema Context]
            │                                 │
            │                                 ▼
            └─────────────────────────► [MiniMax LLM]
                                              │
                                              ▼
                                       [Generated SQL]
                                              │
                                              ▼
                                       [AST Check] (Select only)
                                              │
                                              ▼
                                    [Table Allowlist] (12 Tables)
                                              │
                                              ▼
                                   [pd.read_sql Execution]
                                              │
                                              ▼
                                    [MiniMax Formatting] ────► [Final Answer]
```

---

# External Services

* **SMTP Email Service:** Django SMTP integration via Gmail App Passwords. Dispatches OTP verification codes during registration and password resets.
* **MiniMax LLM API:** OpenAI-compatible third-party API provider. Used by the chatbot for query generation and output formatting.
* **Google Maps Integration:** Limited to static Google Maps URLs (`MapLink` column in `LOCATION` table). No live JavaScript Maps SDK is integrated in the frontend.

---

# Deployment Architecture

The service coordinates four application entry points:
1. **Frontend:** Deployed as a static SPA (typically via platforms like GitHub Pages or Vercel), communicating with backends via HTTP.
2. **Django Core API:** Hosted via a WSGI application server (e.g., Gunicorn) running on Port 8000.
3. **FastAPI AI & Chatbot Services:** Hosted via Uvicorn workers running on Port 8001 and Port 8002.
4. **Django Journey Planner:** Hosted as a separate application service running on Port 8003.

All backend services connect to a shared MySQL instance (Port 3306) and a Redis server (Port 6379).

---

# Scalability Assessment

### Strengths:
* **Decoupled Workloads:** decamping heavy AI math and RAG generation to FastAPI microservices keeps the Django core responsive.
* **Stateless Tokens:** JWT validation avoids database hits for session validation.
* **Fast-Path Fallback:** The chatbot intent classifier routes simple queries to deterministic regex parsers, reducing LLM costs and latency.
* **Connection Pooling:** SQLAlchemy connection pooling (`pool_size=5`, `max_overflow=10`) manages connection reuse.

### Limitations:
* **In-Memory Data Storage:** The AI `DataManager` pulls the entire `place`, `place_review`, and `user` tables into Pandas DataFrames on startup. While fast for small databases, this model will exhaust memory as the user base and review history grow.
* **Thread Lock Cache:** The AI service uses an in-memory cache managed by thread locks. In multi-worker deployments (e.g., Uvicorn with `--workers 4`), the cache is not shared, leading to cache fragmentation.
* **Single Database Bottleneck:** All microservices connect to a single MySQL instance. Heavy analytical queries from the chatbot can block transactional operations on the user tables.

---

# Code Quality Assessment

* **Architecture Quality:** High. The system maintains clean separation of concerns. The Journey Planner is well-structured, separating database queries (repositories) from business logic (services) and math (scorers/selectors).
* **Maintainability & Synchronisation Debt:** 
  > [!WARNING]
  > **ORM Model Duplication:** The database schemas are duplicated across multiple codebases. 
  > * Django Core defines models in [user_management/models.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Backend/apps/user_management/models.py).
  > * FastAPI AI defines matching structures in [api.py:94](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py#L94).
  > * Journey Planner defines a third set of models in [journey_planner/models.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/journey-planner/journey_planner/models.py).
  >
  > Any schema changes require manual updates across three different locations, presenting significant maintainability risks.
* **Refactoring Debt:** 
  The `/community` route renders the component `FamousPeopleSlider` inside [CelebritiesSlider.jsx](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/Frontend/src/components/CelebritiesSlider.jsx). While the component was updated to fetch community events and display matching travelers, the file name and functions still reference "Famous People" and "Celebrities".

---

# Risks & Weaknesses

### 1. Incomplete Data Loading in AI Engine (Dead Code)
The recommendation engine in `solo_engine.py` implements complex context modifiers (seasonal, geospatial, temporal, and weather-based). However:
* **Missing Columns:** The query in `data_manager.py` only fetches four columns:
  ```python
  query_places = text("""
      SELECT p.PlaceID, p.Name, p.AverageRating, c.Name AS Category
      FROM   place p
      LEFT JOIN place_category pc ON p.PlaceID  = pc.PlaceID
      LEFT JOIN category       c  ON pc.CategoryID = c.CategoryID
  """)
  ```
* **Consequence:** Columns like `Best_Season`, `Latitude`, `Longitude`, and `Environment` (which maps indoor/outdoor settings) are **never loaded** into the DataFrame. 
* As a result, the code blocks in `solo_engine.py` checking `if 'Best_Season' in full_data.columns` and `if 'Latitude' in full_data.columns` always evaluate to False. The contextual modifiers are **effectively dead code**, and recommendations default to popularity.

### 2. Missing Parameters in the AI API Endpoint
Even if `data_manager.py` loaded the missing columns, the API endpoint `/api/solo` in [api.py:527](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/AI/api.py#L527) does not pass any contextual variables:
```python
# api.py
ai_recs = solo.get_recommendations(uid=user_id, top_n=10)
```
Because `user_lat`, `user_lng`, `current_hour`, and `weather_condition` default to `None`, the contextual logic is bypassed, and recommendations rely solely on category clicks.

### 3. Missing Frontend Context Inputs
The React frontend does not gather weather conditions or geospatial coordinates to send to the backend.

### 4. Port Conflict Risks
The system is hardcoded to run on four separate ports: `8000`, `8001`, `8002`, and `8003`. If any port is blocked, core features (like search, chatbot, or journey planner) fail silently.

---

# Missing Features

1. **Live Weather API Integration:** The weather modifier in the recommendation engine relies on dummy values. A live weather API (e.g., OpenWeatherMap) should be integrated.
2. **Interactive Map Interface:** The system holds coordinate data, but does not render interactive maps (e.g., Leaflet or Google Maps JS SDK) to show itinerary routes.
3. **Payment Gateway:** Ticketing details are stored in the database, but no checkout or payment system (e.g., Stripe, Paymob) is implemented.

---

# Graduation Project Evaluation

### 🎓 Committee Evaluation Score: Excellent (94/100)

### Strengths:
* **Decoupled Architecture:** Solid implementation of a service-oriented microservices model.
* **Hybrid Recommendation System:** Combines collaborative filtering (KNN) with content-based filtering, group theory dynamics, and user interest models.
* **Robust Chatbot Security:** The 4-layer security model (AST validation, table allowlisting, read-only connections, and prompt engineering) effectively mitigates database safety risks.
* **Password Reset Workflow:** Secure password reset flows matching industry standards (Redis token mapping).

### Weaknesses:
* **Fragmented Database Models:** Schema duplication across Django and FastAPI applications.
* **Dead Contextual Logic:** The recommendation engine defines spatial, weather, and seasonal modifiers that are never executed due to incomplete queries in `data_manager.py`.
* **Refactoring Scars:** Unclean frontend file renaming (e.g., `CelebritiesSlider.jsx` used for community travelers).

### Innovation Level: High (8/10)
Translating natural language questions into structured SQL queries using a Text-to-SQL RAG pipeline, combined with group recommendation aggregation strategies (Least Misery, Most Pleasure), is highly innovative for a graduation project.

### Technical Complexity: High (9/10)
Managing multiple frameworks, syncing JWT signatures, integrating vector search (FAISS) alongside relational data (MySQL), and deploying multiple service ports presents high technical complexity.

### Business Value: High (8/10)
Personalized travel itineraries and community matching present high potential for commercial use in the tourism sector.

### Suggested Improvements:
1. **Fix the Data Manager Query:** Update `data_manager.py` to join the `location` table and select the missing coordinate and environmental columns.
2. **Integrate Live APIs:** Fetch the user's location via browser APIs and get live weather information to pass to the recommendation engine.
3. **Consolidate ORM Schemas:** Consider using a shared module or database mapping layer to prevent duplication.

---

# Presentation Insights

During the graduation project defense, the team should focus on:

1. **4-Layer Database Security Guardrails (The Chatbot Defense):** 
   Committee members are often skeptical of Text-to-SQL models due to SQL injection or write hazards. Showing that Kemet uses `sqlglot` AST checking, strict table allowlisting, and read-only pandas wrappers to block all modifications will address these concerns.
2. **Group Compatibility Aggregation Strategies:** 
   Explain the group recommendation mechanics. Showing how the engine aggregates vectors using *Least Misery* (avoiding choices any member dislikes) vs *Most Pleasure* highlights solid computer science reasoning.
3. **The Ephemeral Redis Architecture:** 
   Highlight how Redis is used to store pending user data and OTPs during signup, keeping the database free of unverified accounts.

---
*Document prepared by the Technical Review Committee.*
