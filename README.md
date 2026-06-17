<div align="center">

# 🏛️ Kemet (كِيمِت)

### **AI-Powered Tourism & Community Platform**

> _Discover Egypt like never before — powered by Machine Learning, NLP, and real-time personalization._

<br/>

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Django](https://img.shields.io/badge/Django-4.2+-092E20?style=for-the-badge&logo=django&logoColor=white)](https://djangoproject.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-7-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://mysql.com)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Redis](https://img.shields.io/badge/Redis-Cache-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io)
[![JWT](https://img.shields.io/badge/JWT-Auth-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://jwt.io)
[![MiniMax](https://img.shields.io/badge/MiniMax-LLM-412991?style=for-the-badge&logo=openai&logoColor=white)](https://minimax.io)
[![License](https://img.shields.io/badge/License-Academic-blue?style=for-the-badge)](#license)

<br/>

**Kemet** is a full-stack AI-powered tourism platform that delivers hyper-personalized travel recommendations across Egypt. It combines **content-based filtering**, **collaborative filtering (KNN)**, **cosine similarity**, **Haversine distance**, and a **Text-to-SQL RAG chatbot** to create an intelligent, context-aware experience for solo travelers, groups, and entire communities.

<br/>

---

</div>

## ✨ Key Features

### 🎯 Solo AI Recommendation Engine
Personalized attraction recommendations using a **multi-signal scoring pipeline**:
- **Interest-based weighting** — declared user preferences seed the recommendation vector
- **Real-time click boosting** — each category click dynamically shifts recommendations (+1.5 per click)
- **Seasonal context scoring** — winter/spring vs. summer relevance multipliers
- **Geospatial proximity** — Haversine formula boosts nearby attractions (< 10 km = +20%)
- **Temporal awareness** — nightlife boosted after 7 PM, daytime venues during the day
- **Weather adaptation** — indoor venues promoted during rain or extreme heat
- **Cold-start fallback** — new users receive top-rated popularity-based suggestions

### 👥 Community Group Engine
Dynamic group recommendation system using **cosine similarity on interest vectors**:
- **Group centroid computation** — merges all members' interest vectors into a unified profile
- **Harmony scoring** — cosine similarity × 100 produces a compatibility percentage
- **Three aggregation strategies** — `average`, `least_misery`, `most_pleasure`
- **Community event discovery** — weighted interest matching with positional scoring (Primary: +10, Secondary: +7, General: +5 pts)
- **Minimum-participant gates** — events require ≥ 5 compatible travelers
- **Auto-scheduling** — events auto-slot to the next Friday at 6:00 PM

### 🤖 Smart Chatbot (Text-to-SQL RAG)
Natural language querying powered by **MiniMax LLM** and **FAISS vector search**:
- **RAG pipeline** — Retrieval-Augmented Generation with schema-aware embeddings
- **SQL generation** — converts questions like *"places in Cairo under 500 EGP"* into validated SQL
- **Intent classification** — greetings, queries, and fallback routing
- **Response formatting** — LLM-powered natural language responses from raw query results
- **Query caching** — repeated questions served instantly from cache

### 🔐 Dynamic Privacy & User Management
- **JWT authentication** — shared HS256 signing key between Django and FastAPI
- **OTP email verification** — Redis-backed one-time passwords for signup
- **Password recovery flow** — forgot → OTP verify → reset
- **Profile management** — favorites, wishlist, viewed history, profile picture upload
- **Interest selection** — category-based interests driving AI personalization

### 🗺️ Journey Planner
- **Multi-day itinerary generation** — AI-optimized travel plans
- **Distance-aware scheduling** — routes ordered by proximity
- **Configurable constraints** — budget, duration, and preference filters

---

## 🏗️ Tech Stack

| Layer | Technologies |
|:---|:---|
| **Frontend** | React 19, Vite 7, React Router 7, Framer Motion, Swiper 12, Axios, React Icons, React Select |
| **Backend (REST API)** | Django 4.2+, Django REST Framework, SimpleJWT, CORS Headers, Pillow |
| **AI / ML Service** | FastAPI, Scikit-learn (KNN, Cosine Similarity), Pandas, NumPy, SciPy (Sparse Matrices) |
| **Chatbot Service** | FastAPI, MiniMax LLM (M2.7), FAISS (Vector Store), Sentence-Transformers, SQLGlot, TikToken |
| **Database** | MySQL 8.0+, SQLAlchemy ORM (AI), Django ORM (Backend) |
| **Caching & Sessions** | Redis, In-memory TTL Cache |
| **Auth** | PyJWT (HS256), Django SimpleJWT, HTTP Bearer tokens |
| **DevOps** | python-dotenv, Uvicorn, ESLint, GitHub Pages |

---

## 📁 Project Structure

```
kemet/
├── 📄 .env                          # Shared environment variables (DB, JWT, Redis)
├── 📄 .gitignore
├── 📄 README.md                     # ← You are here
│
├── 🎨 Frontend/                     # React + Vite SPA
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx                  # Root component & route definitions
│       ├── main.jsx                 # React DOM entry point
│       ├── components/
│       │   ├── Navbar.jsx           # Global navigation bar
│       │   ├── Hero.jsx             # Landing hero with search filters
│       │   ├── AuthModal.jsx        # Login / Signup modal
│       │   ├── Signup.jsx           # Multi-step registration wizard
│       │   ├── OtpModal.jsx         # OTP verification modal
│       │   ├── InterestsModal.jsx   # Category interest picker
│       │   ├── ChatWidget.jsx       # Floating AI chatbot widget
│       │   ├── FeaturedToursSection.jsx
│       │   ├── ExperiencesSection.jsx
│       │   ├── CelebritiesSlider.jsx
│       │   ├── Testimonials.jsx
│       │   ├── JourneyPlanner.jsx   # AI journey planner interface
│       │   ├── JourneyPage.jsx      # Full journey page layout
│       │   ├── group.jsx            # Group recommendations UI
│       │   ├── EventCard.jsx
│       │   ├── Footer.jsx
│       │   └── *.css                # Component-scoped stylesheets
│       ├── pages/
│       │   ├── Home.jsx             # Landing page
│       │   ├── Details.jsx          # Place/Event detail page
│       │   ├── Profile.jsx          # User profile dashboard
│       │   └── Results.jsx          # Search results page
│       ├── services/
│       │   ├── djangoApi.js         # Axios instance → Django :8000
│       │   └── fastApi.js           # Axios instance → FastAPI :8001
│       ├── routes/
│       │   └── ProtectedRoute.jsx   # JWT-guarded route wrapper
│       ├── utils/
│       │   └── config.js            # API base URLs & constants
│       └── styles/
│           └── results.css
│
├── ⚙️ Backend/                      # Django REST API
│   ├── .env                         # Django-specific secrets
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   │   ├── settings.py              # Django settings (DB, CORS, JWT, Redis)
│   │   ├── urls.py                  # Root URL router
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── apps/
│   │   ├── user_management/         # Signup, Signin, OTP, Forgot Password
│   │   │   ├── models.py            # User, Nationality, Category, Interest
│   │   │   ├── views.py             # Registration & auth endpoints
│   │   │   ├── serializers.py
│   │   │   ├── services.py          # OTP, email, token logic
│   │   │   ├── validators.py
│   │   │   ├── permissions.py
│   │   │   └── urls.py
│   │   ├── profile_app/             # Profile CRUD, Favorites, Wishlist
│   │   │   ├── profile_models.py
│   │   │   ├── profile_views.py
│   │   │   ├── profile_schemas.py
│   │   │   └── profile_urls.py
│   │   ├── home_page/               # Explore, Search, Top-Rated, Testimonials
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── places/                  # Place detail, Rate, Favourite, Wishlist
│   │   │   ├── views.py
│   │   │   ├── services.py
│   │   │   └── urls.py
│   │   └── events/                  # Event detail, Rate, Favourite, Wishlist
│   │       ├── views.py
│   │       ├── services.py
│   │       └── urls.py
│   ├── middleware/
│   │   ├── auth_middleware.py       # JWT validation middleware
│   │   └── role_middleware.py       # Role-based access control
│   └── utils/
│       ├── email_sender.py          # SMTP email service
│       ├── otp_generator.py         # 6-digit OTP generation
│       └── redis_client.py          # Redis connection manager
│
├── 🤖 AI/                           # FastAPI AI Microservice
│   ├── api.py                       # Main FastAPI app (port 8001)
│   ├── solo_engine.py               # Solo recommendation engine
│   ├── group_engine.py              # Group + Community matching engine
│   ├── data_manager.py              # MySQL → Pandas data loader & KNN trainer
│   ├── seed_interests.py            # Database seeding utility
│   ├── chatbot/                     # Text-to-SQL RAG Chatbot (port 8002)
│   │   ├── chatbot_server.py        # FastAPI chatbot app
│   │   ├── requirements.txt
│   │   ├── .env                     # LLM API keys
│   │   └── app/
│   │       ├── config.py            # Chatbot configuration
│   │       ├── services/            # LLM, Text-to-SQL, Formatter, Classifier
│   │       ├── rag/                 # Embeddings & FAISS vector store
│   │       ├── sql/                 # SQL validator & executor
│   │       ├── prompts/             # LLM prompt templates
│   │       ├── database/            # DB connection utilities
│   │       └── utils/               # Logger & helpers
│   └── journey-planner/             # AI journey itinerary generator
│       ├── manager.py
│       ├── config/
│       ├── journey_planner/
│       ├── database/
│       └── tests/
│
├── 🗄️ database/
│   └── Kemet.sql                    # Full MySQL schema + seed data (~1.2 MB)
│
└── 📚 docs/
    ├── api_spec.json                # OpenAPI specification
    ├── home_api_spec.json
    ├── profile_api_spec.json
    ├── places_api_spec.json
    └── events_api_spec.json
```

---

## ⚙️ Environment Variables

Create a `.env` file in the **project root** with the following template:

```env
# ── Database ────────────────────────────────────────────
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=kemet
DB_USER=root
DB_PASSWORD=your_db_password

# ── Shared JWT Secret (must match across Django & FastAPI) ──
SECRET_KEY=your_super_secret_jwt_key_here

# ── Django ──────────────────────────────────────────────
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# ── Redis ───────────────────────────────────────────────
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_DB=0

# ── CORS ────────────────────────────────────────────────
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

# ── Email (Gmail SMTP — use App Passwords) ──────────────
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password_here
```

Create a separate `.env` inside `AI/chatbot/`:

```env
# ── LLM Provider ───────────────────────────────────────
MINIMAX_API_KEY=your_minimax_api_key_here
MINIMAX_BASE_URL=https://api.minimax.io/v1
MINIMAX_MODEL=MiniMax-M2.7

# ── Vector Store ────────────────────────────────────────
FAISS_INDEX_PATH=faiss_index
DEBUG_SQL=True
```

> ⚠️ **Never commit `.env` files to version control.** The `.gitignore` is already configured to exclude them.

---

## 🚀 Setup & Installation

### Prerequisites

| Tool | Version |
|:---|:---|
| Python | 3.12+ |
| Node.js | 20+ |
| MySQL | 8.0+ |
| Redis | 7.0+ |
| Git | Latest |

---

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your-username/kemet.git
cd kemet
```

### 2️⃣ Database Setup

```bash
# Create the database
mysql -u root -p -e "CREATE DATABASE kemet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Import the schema and seed data
mysql -u root -p kemet < database/Kemet.sql
```

### 3️⃣ Backend (Django REST API — Port 8000)

```bash
cd Backend

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start the server
python manage.py runserver 0.0.0.0:8000
```

### 4️⃣ AI Service (FastAPI — Port 8001)

```bash
cd AI

# Install AI dependencies
pip install fastapi uvicorn sqlalchemy pymysql pandas numpy scikit-learn scipy pyjwt python-dotenv

# Start the AI recommendation server
uvicorn api:app --host 127.0.0.1 --port 8001 --reload
```

### 5️⃣ Chatbot Service (FastAPI — Port 8002)

```bash
cd AI/chatbot

# Install chatbot dependencies
pip install -r requirements.txt

# Start the chatbot server
uvicorn chatbot_server:app --host 0.0.0.0 --port 8002 --reload
```

### 6️⃣ Frontend (React + Vite — Port 5173)

```bash
cd Frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

### ✅ All Services Running

| Service | URL | Description |
|:---|:---|:---|
| 🎨 Frontend | `http://localhost:5173` | React SPA |
| ⚙️ Django API | `http://localhost:8000` | REST API (Auth, Profile, Explore) |
| 🤖 AI Engine | `http://localhost:8001` | Recommendations & Community |
| 💬 Chatbot | `http://localhost:8002` | Text-to-SQL RAG Chatbot |

---

## 🔌 API Endpoints Overview

### Django REST API (`:8000`)

<details>
<summary><b>🔐 Authentication & User Management</b> — <code>/auth/</code></summary>

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `POST` | `/auth/signup/` | Register a new user | ❌ |
| `POST` | `/auth/verify-otp/` | Verify email OTP | ❌ |
| `GET` | `/auth/categories/` | List interest categories | ❌ |
| `POST` | `/auth/interests/` | Save user interests | 🔒 |
| `GET` | `/auth/nationalities/` | List nationalities | ❌ |
| `POST` | `/auth/signin/` | Login & get JWT tokens | ❌ |
| `POST` | `/auth/token/refresh/` | Refresh JWT access token | 🔒 |
| `POST` | `/auth/forgot-password/` | Initiate password reset | ❌ |
| `POST` | `/auth/forgot-password/verify-otp/` | Verify reset OTP | ❌ |
| `POST` | `/auth/reset-password/` | Set new password | ❌ |

</details>

<details>
<summary><b>👤 Profile</b> — <code>/profile/</code></summary>

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `GET` | `/profile/` | Get user profile | 🔒 |
| `PUT` | `/profile/` | Update profile | 🔒 |
| `GET/PUT` | `/profile/interests/` | Manage interests | 🔒 |
| `GET/POST` | `/profile/favorites/` | List / Add favorites | 🔒 |
| `DELETE` | `/profile/favorites/<id>/` | Remove favorite | 🔒 |
| `GET/POST` | `/profile/wishlist/` | List / Add wishlist | 🔒 |
| `DELETE` | `/profile/wishlist/<id>/` | Remove from wishlist | 🔒 |
| `GET` | `/profile/history/` | Viewed places history | 🔒 |
| `DELETE` | `/profile/history/<id>/` | Clear history item | 🔒 |
| `POST` | `/profile/picture/` | Upload profile picture | 🔒 |

</details>

<details>
<summary><b>🏠 Explore & Home</b> — <code>/explore/</code></summary>

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `GET` | `/explore/governorates/` | List governorates | ❌ |
| `GET` | `/explore/areas/` | List areas (filterable) | ❌ |
| `GET` | `/explore/categories/` | List categories | ❌ |
| `GET` | `/explore/top-rated/` | Top rated places | ❌ |
| `GET` | `/explore/search/` | Search places & events | ❌ |
| `GET` | `/explore/places/<id>/` | Place details | ❌ |
| `GET` | `/explore/events/slider/` | Events slider data | ❌ |
| `GET` | `/explore/events/<id>/` | Event details | ❌ |
| `GET` | `/explore/testimonials/` | Client testimonials | ❌ |

</details>

<details>
<summary><b>📍 Places</b> — <code>/places/</code></summary>

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `GET` | `/places/<id>/` | Place detail view | 🔒 |
| `POST` | `/places/<id>/rate/` | Rate a place | 🔒 |
| `POST` | `/places/<id>/favourite/` | Toggle favourite | 🔒 |
| `POST` | `/places/<id>/wishlist/` | Toggle wishlist | 🔒 |

</details>

<details>
<summary><b>🎉 Events</b> — <code>/events/</code></summary>

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `GET` | `/events/<id>/` | Event detail view | 🔒 |
| `POST` | `/events/<id>/rate/` | Rate an event | 🔒 |
| `POST` | `/events/<id>/favourite/` | Toggle favourite | 🔒 |
| `POST` | `/events/<id>/wishlist/` | Toggle wishlist | 🔒 |

</details>

---

### FastAPI AI Engine (`:8001`)

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `GET` | `/api/solo` | Personalized solo recommendations (AI) | 🔒 |
| `POST` | `/api/track` | Record real-time category click | 🔒 |
| `POST` | `/api/group` | Group harmony recommendations | 🔒 |
| `GET` | `/api/community-event?category=` | Discover community event for a category | 🔒 |
| `GET` | `/api/community-events` | Auto-generated events based on user interests | 🔒 |

---

### Chatbot Service (`:8002`)

| Method | Endpoint | Description | Auth |
|:---:|:---|:---|:---:|
| `POST` | `/api/chat` | Natural language → SQL → response | ❌ |
| `GET` | `/health` | Service health check | ❌ |

---

## 🧠 AI / ML Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER REQUEST                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
     ┌────────────┐  ┌─────────────┐  ┌──────────┐
     │ Solo Engine │  │Group Engine │  │ Chatbot  │
     └─────┬──────┘  └──────┬──────┘  └────┬─────┘
           │                │               │
     ┌─────▼──────┐  ┌─────▼──────┐  ┌─────▼──────┐
     │  Interest   │  │  Cosine    │  │  MiniMax   │
     │  Weighting  │  │ Similarity │  │   LLM      │
     │  + Context  │  │  + KNN     │  │  + RAG     │
     │  Scoring    │  │  Harmony   │  │  + FAISS   │
     └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
           │                │               │
     ┌─────▼──────┐  ┌─────▼──────┐  ┌─────▼──────┐
     │ Haversine  │  │ Community  │  │ SQL Gen +  │
     │ + Seasonal │  │ Weighted   │  │ Validate   │
     │ + Weather  │  │ Matching   │  │ + Execute  │
     └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
           │                │               │
           └────────────────┼───────────────┘
                            ▼
                   ┌────────────────┐
                   │  MySQL + Redis │
                   │  Data Layer    │
                   └────────────────┘
```

---

## 👥 Team

**Kemet** is a graduation project developed by a team of computer science students passionate about AI, tourism, and building impactful full-stack applications.

---

## 📄 License

This project is developed for **academic purposes** as part of a graduation thesis. All rights reserved by the project team.

---

<div align="center">

**Built with ❤️ in Egypt 🇪🇬**

_Kemet — Where Ancient Civilization Meets Artificial Intelligence_

</div>
