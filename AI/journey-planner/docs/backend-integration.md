# 🎛️ Backend Integration and Deployment Guide

This guide details the steps required to set up, configure, run, and integrate the **Journey Planner** service in a development or production environment.

---

## 🏗️ Reorganized Django Module Layout

To clean up legacy configuration paths, the primary Django settings and root router modules have been migrated:
*   **Original Structure**: nested `kemet/kemet/settings.py` and custom `sys.path.insert(0, os.path.join(current_dir, 'kemet'))` import hacks in `manage.py` / `conftest.py`.
*   **New Structure**: Clean, production-ready `config/` module residing at the root level of `journey-planner/`.
*   **Impact**: Import paths for the main application (`journey_planner.*`) remain unchanged, while project settings are resolved under the standard `config` namespace (`config.settings`, `config.urls`, `config.wsgi`, `config.asgi`).

---

## 🛠️ Step-by-Step Installation

### 1. System Prerequisites
Ensure your host machine has the following packages installed:
*   **Python 3.12+**
*   **C Compilers & Python Header files** (Required to compile the `mysqlclient` C extension):
    *   *Ubuntu/Debian*: `sudo apt-get install python3-dev default-libmysqlclient-dev build-essential`
    *   *MacOS*: `brew install mysql-client`
    *   *Windows*: Download the Microsoft Visual C++ Build Tools.

### 2. Environment Configuration
Copy the template configuration file:
```bash
cp .env.example .env
```
Open `.env` and supply your database credentials:
```ini
DEBUG=False
SECRET_KEY=generate-a-secure-random-key-for-production-deployments
ALLOWED_HOSTS=api.yourdomain.com,127.0.0.1

DB_NAME=Kemet
DB_USER=kemet_admin
DB_PASSWORD=your_secure_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 3. Create a Virtual Environment and Install Requirements
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 💾 Database Setup and Seeding

Journey Planner relies on a pre-existing relational database schema named `Kemet`. Complete SQL creation and seeding dumps are supplied in the `database/` folder.

1.  Log in to your MySQL terminal:
    ```sql
    CREATE DATABASE Kemet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
    ```
2.  Import the core schemas and seeds (approx. 1.2MB):
    ```bash
    mysql -u your_user -p Kemet < database/Kemet.sql
    ```
3.  Import Governorates Coordinate Seed script:
    ```bash
    mysql -u your_user -p Kemet < database/Governorte_Coordinates.sql
    ```

---

## 💻 Running the Server

### Development Mode
Use Django's built-in development server (automatic reload enabled):
```bash
python manage.py runserver 0.0.0.0:8000
```

### Production Mode (WSGI via Gunicorn)
For high-concurrency production deployments, serve the application behind a robust WSGI server like **Gunicorn**:

1.  Install Gunicorn:
    ```bash
    pip install gunicorn
    ```
2.  Start the service with multiple worker processes:
    ```bash
    gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4 --timeout 120
    ```

---

## 🔗 Connecting with Other Backend Services

Other backend microservices (e.g. general CMS portals, notification dispatchers, booking platforms) can interact with Journey Planner by making direct HTTP request calls.

### Example Python Integration (using `requests`)

```python
import requests

def request_itinerary(budget: float, start_date: str, end_date: str, gov_id: int, categories: list):
    payload = {
        "budget_journey": budget,
        "start_date": start_date,
        "end_date": end_date,
        "governorate_id": gov_id,
        "interest_category_ids": categories,
        "places_per_day": 3
    }
    
    url = "http://127.0.0.1:8000/api/v1/journey/assemble/"
    
    try:
        response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Failed to query Journey Planner service: {e}")
        return None
```
