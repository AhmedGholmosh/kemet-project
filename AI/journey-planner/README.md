# 🗺️ Journey Planner Service

Journey Planner is a production-ready, high-performance web service built with **Django 6.0**, **Django REST Framework**, and **MySQL**. It is designed to model, assemble, recommend, and rank historical and cultural itineraries across various Egyptian Governorates based on user preferences, categories, budgets, and operational schedules.

---

## 🌟 Features

*   **Journey Assembly Engine**: Dynamically builds cohesive, multi-day, time-bound travel itineraries optimized for geo-spatial distance and constraints.
*   **Interest-Based Recommendation**: Ranks and recommends locations using a weighted scoring model matching user interests (weights: Category Match `50%`, Budget Match `25%`, Hours `15%`, Duration `10%`).
*   **Administrative Metadata APIs**: Quick lookups for available administrative areas, governorates, and cultural/historical categories.
*   **Clean Architecture**: Fully decoupling models, repositories, and services for maximum testability and modularity.
*   **Production Config Renamed**: Migrated from the messy original `kemet` layout to a clean `config/` module layout at the root.

---

## 📂 Project Structure

```
journey-planner/
├── config/                      # Reorganized Django settings module
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py              # Environment-driven settings with safe defaults
│   ├── urls.py                  # System root URL routing
│   └── wsgi.py
├── database/                    # SQL Database Schemas and seeds
│   ├── Kemet.sql                # Complete system database script
│   └── Governorte_Coordinates.sql
├── docs/                        # Complete API & Developer Documentation
│   ├── api-reference.md         # Full endpoint inputs/outputs
│   ├── architecture.md          # Architectural and system design overview
│   ├── backend-integration.md   # Deployment, setup, and integration instructions
│   ├── frontend-apis.md         # Guide for connecting JavaScript frontend clients
│   ├── model-apis.md            # Django models, repos, services & scoring details
│   ├── request-flow.md          # Visual request and sequence flowcharts
│   └── schemas.md               # API Request and Response DTO Schemas
├── journey_planner/             # Core Journey Planner Django Application
│   ├── assembly/                # Route compilation and day scheduler
│   ├── geo/                     # Geographic and coordinate distance operations
│   ├── lookup/                  # Administrative lookup resources
│   ├── ranking/                 # Ranking selectors and sorters
│   ├── recommendation/          # Interest recommendation and scoring matching
│   ├── models.py                # Django models (Managed and Unmanaged schema)
│   ├── repositories.py          # Data access repository patterns
│   ├── services.py              # Core business services
│   ├── urls.py                  # API endpoints routing table
│   └── views.py                 # Core request views
├── tests/                       # Complete automated test suite
│   ├── contract/                # Integration and contract endpoint tests
│   ├── fixtures/                # DB seed fixtures for testing
│   └── unit/                    # Direct unit tests for services/scorers
├── .env.example                 # Environment configuration template
├── .gitignore                   # Safe Git ignore file
├── conftest.py                  # Pytest Django config wrapper
├── manage.py                    # Root Django manage utility
├── requirements.txt             # Essential production dependencies
└── ui_test.html                 # Frontend client interactive tester
```

---

## 🚀 Quick Start

### 1. Prerequisites
*   **Python 3.12+**
*   **MySQL Server 8.0+**

### 2. Environment Setup
Clone the repository and copy the environment configuration file:
```bash
cp .env.example .env
```
Update `.env` with your actual MySQL database credentials:
```ini
DB_NAME=Kemet
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Seed the Database
Ensure your MySQL server is running, and create a database named `Kemet`. Seed it using the provided files under `database/`:
```bash
mysql -u root -p Kemet < database/Kemet.sql
mysql -u root -p Kemet < database/Governorte_Coordinates.sql
```

### 5. Run the Server
Launch the development server:
```bash
python manage.py rundev  # Or standard runserver:
python manage.py runserver 8000
```
The endpoints will be live at `http://127.0.0.1:8000/api/v1/`.

---

## 🧪 Running Tests

We maintain a comprehensive suite of **14 tests** (12 unit tests and 2 contract tests) using `pytest-django`. 

To run the automated tests locally with an in-memory SQLite backend (no database configuration required):
```bash
python -m pytest tests/ -v
```

---

## 📘 Documentation

For extensive details on APIs, schemas, architecture, and frontend setup, refer to the documents in the `docs/` folder:
*   [API Reference](file:///m:/kemett/journey-planner/docs/api-reference.md) — Endpoint inputs, outputs, and sample responses.
*   [Data Schemas](file:///m:/kemett/journey-planner/docs/schemas.md) — Request/Response models and validation DTOs.
*   [Request Flow](file:///m:/kemett/journey-planner/docs/request-flow.md) — Dynamic diagrams detailing execution paths.
*   [Model and scoring Details](file:///m:/kemett/journey-planner/docs/model-apis.md) — Scoring formulas and weights.
*   [Frontend Integration Guide](file:///m:/kemett/journey-planner/docs/frontend-apis.md) — Connection patterns for web frontends.
*   [Backend Setup Guide](file:///m:/kemett/journey-planner/docs/backend-integration.md) — Deployment and scaling processes.
*   [System Architecture](file:///m:/kemett/journey-planner/docs/architecture.md) — Design principles and layers.
