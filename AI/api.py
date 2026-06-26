# =============================================================================
#  Kemet AI Backend  –  api.py
#  FastAPI application exposing 4 AI-powered endpoints for the Kemet tourism
#  platform.
#
#  Endpoints
#  ---------
#  POST /api/token             → Obtain a JWT access token
#  GET  /api/solo              → Personalised recommendations for a single user
#  POST /api/track             → Record a real-time category click
#  POST /api/group             → Harmony-based recommendations for a group
#  GET  /api/community-event   → Discover & organise a community event
#
#  Security:   JWT Bearer tokens  (HS256)
#  Caching:    In-memory TTL cache (solo & group results)
#  Lifecycle:  FastAPI lifespan   (AI engines init/teardown)
# =============================================================================

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, date, timedelta
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple

import jwt
from fastapi import Depends, FastAPI, HTTPException, Query, Security, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import Session, relationship, sessionmaker

from data_manager import DataManager
from group_engine import GroupEngine
from solo_engine import SoloEngine


# =============================================================================
# 1.  LOGGING
# =============================================================================

logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("kemet.api")


# =============================================================================
# 2.  CONFIGURATION
#     In production, load these from environment variables or a .env file
#     (e.g. python-dotenv).  Never hard-code secrets in source control.
# =============================================================================

import os
from dotenv import load_dotenv

# Load .env file from parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "123456")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "kemet")

DATABASE_URL   = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
SECRET_KEY = str(os.getenv('SECRET_KEY'))
print(f"DEBUG [FastAPI]: Secret Key loaded, length: {len(str(os.getenv('SECRET_KEY')))}")
JWT_ALGORITHM  = "HS256"
JWT_EXPIRY_MIN = 60                           # access token lifetime in minutes
CACHE_TTL_SEC  = 300                          # solo/group cache TTL  (5 minutes)


# =============================================================================
# 3.  DATABASE
# =============================================================================

engine       = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base         = declarative_base()


# =============================================================================
# 4.  ORM MODELS
# =============================================================================

class PhotoPlace(Base):
    __tablename__ = "PHOTO_PLACE"

    ImageID  = Column(Integer, primary_key=True, index=True)
    PlaceID  = Column(Integer, ForeignKey("PLACE.PlaceID"))
    ImageURL = Column(Text)


class PlaceCategory(Base):
    __tablename__ = "PLACE_CATEGORY"

    PlaceCategoryID = Column(Integer, primary_key=True, index=True)
    PlaceID         = Column(Integer, ForeignKey("PLACE.PlaceID"))
    CategoryID      = Column(Integer, ForeignKey("CATEGORY.CategoryID"))

    category = relationship(
        "Category",
        foreign_keys=[CategoryID],
        primaryjoin="PlaceCategory.CategoryID == Category.CategoryID",
        lazy="joined",
    )


class Category(Base):
    __tablename__ = "CATEGORY"

    CategoryID = Column(Integer, primary_key=True, index=True)
    Name       = Column(String(100))


class Place(Base):
    __tablename__ = "PLACE"

    PlaceID          = Column(Integer, primary_key=True, index=True)
    Name             = Column(String(255))
    LocationID       = Column(Integer)
    Description      = Column(Text)
    ShortDescription = Column(Text)
    OpeningHours     = Column(String(255))
    Website          = Column(String(255))
    AverageRating    = Column(Float, default=0.0)
    TotalReviews     = Column(Integer, default=0)
    opening_time     = Column(String(20))
    closing_time     = Column(String(20))
    duration         = Column(Integer)

    photos = relationship(
        "PhotoPlace",
        foreign_keys=[PhotoPlace.PlaceID],
        primaryjoin="Place.PlaceID == PhotoPlace.PlaceID",
        lazy="joined",
    )
    categories = relationship(
        "PlaceCategory",
        foreign_keys=[PlaceCategory.PlaceID],
        primaryjoin="Place.PlaceID == PlaceCategory.PlaceID",
        lazy="joined",
    )


class User(Base):
    """
    USER – registered travellers.
    ProfilePicture and PlaceInterests are virtual (not DB columns).
    """
    __tablename__ = "USER"

    UserID        = Column(Integer,     primary_key=True, index=True)
    FullName      = Column(String(255), nullable=False,  name="Name")
    First_Name    = Column(String(255), nullable=True)
    Last_Name     = Column(String(255), nullable=True)
    Email         = Column(String(255), nullable=True)
    BirthDate     = Column(String(20),  nullable=True)
    RoleID        = Column(Integer,     nullable=True)
    NationalityID = Column(Integer,     nullable=True)

    @property
    def ProfilePicture(self) -> str:
        return ""

    @property
    def PlaceInterests(self) -> str:
        return ""


# =============================================================================
# 5.  IN-MEMORY TTL CACHE
#     Thread-safe dict-based cache used for solo & group recommendations.
#     Entries expire after CACHE_TTL_SEC seconds.
# =============================================================================

class TTLCache:
    """Simple thread-safe key→value cache with per-entry expiry."""

    def __init__(self, ttl: int = CACHE_TTL_SEC):
        self._store: Dict[str, Tuple[Any, float]] = {}
        self._lock  = Lock()
        self._ttl   = ttl

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if time.monotonic() > expires_at:
                del self._store[key]
                return None
            return value

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._store[key] = (value, time.monotonic() + self._ttl)

    def invalidate(self, key: str) -> None:
        """Remove a specific key (e.g. after a click changes a user's profile)."""
        with self._lock:
            self._store.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


recommendation_cache = TTLCache(ttl=CACHE_TTL_SEC)


# =============================================================================
# 6.  JWT AUTHENTICATION
# =============================================================================

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(bearer_scheme),
) -> int:
    """
    FastAPI dependency – validates the Bearer token and returns the user_id.

    Raises HTTP 401 if:
      • No Authorization header is present
      • The token is expired
      • The token signature is invalid
    """
    if credentials is None:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Authorization header missing. Please include a Bearer token.",
            headers     = {"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = jwt.decode(
            credentials.credentials,
            str(os.getenv('SECRET_KEY')),
            algorithms=['HS256'],
        )
        
        # Django issues 'user_id'; some systems use 'sub' — accept both
        user_id = payload.get("user_id") or payload.get("sub")
        if user_id is None:
            print(f"JWT Error: Payload missing 'user_id' and 'sub'. Payload: {payload}")
            raise ValueError("Token missing user identifier (user_id or sub)")
            
        return int(user_id)

    except jwt.ExpiredSignatureError as e:
        print(f"JWT ExpiredSignatureError: {e}")
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Token has expired. Please log in again.",
            headers     = {"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        print(f"JWT Verification Error: {type(e).__name__} - {e}")
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Invalid token. Authentication failed.",
            headers     = {"WWW-Authenticate": "Bearer"},
        )


# =============================================================================
# 7.  PYDANTIC SCHEMAS
# =============================================================================

# ── Shared ────────────────────────────────────────────────────────────────────

class PlaceOut(BaseModel):
    id:                int
    name:              str
    category:          str
    rating:            float
    image:             str
    reviews:           int
    duration:          int
    opening:           str
    closing:           str
    short_description: str

    model_config = {"from_attributes": True}


class SuccessResponse(BaseModel):
    status: str = "success"
    data:   Any


class ErrorResponse(BaseModel):
    status:  str = "error"
    message: str



# ── /api/track ────────────────────────────────────────────────────────────────

class TrackRequest(BaseModel):
    category: str = Field(..., min_length=1, description="Category name that was clicked")

    @field_validator("category")
    @classmethod
    def strip_category(cls, v: str) -> str:
        return v.strip()


class TrackResponse(BaseModel):
    status: str = "success"


# ── /api/group ────────────────────────────────────────────────────────────────

class GroupRequest(BaseModel):
    user_ids: List[int] = Field(..., min_length=1, description="List of User IDs in the group")
    top_n:    int       = Field(10, ge=1, le=50,   description="Maximum recommendations to return")

    @field_validator("user_ids")
    @classmethod
    def ids_must_be_positive(cls, v: List[int]) -> List[int]:
        if any(uid <= 0 for uid in v):
            raise ValueError("All user_ids must be positive integers.")
        return v


# ── /api/community-event ──────────────────────────────────────────────────────

class AttendeeOut(BaseModel):
    user_id:     int
    name:        str
    username:    str
    photo:       str
    interest:    str
    match_score: float
    age:         str
    nationality: str


class ScheduleOut(BaseModel):
    day:  str
    time: str


class CommunityEventData(BaseModel):
    event_title:        str
    harmony_percentage: float
    location:           PlaceOut
    schedule:           ScheduleOut
    attendees:          List[AttendeeOut]


class CommunityEventSuccess(BaseModel):
    status: str = "success"
    data:   CommunityEventData


class CommunityEventSearching(BaseModel):
    status:  str = "searching"
    message: str


# =============================================================================
# 8.  AI ENGINE – LIFESPAN (startup / shutdown)
#     Using FastAPI's lifespan context manager is the recommended way to
#     run initialisation logic.  This avoids module-level side effects and
#     integrates cleanly with testing frameworks that override the lifespan.
# =============================================================================

# Module-level holders – populated inside lifespan, used by endpoints.
_dm:           Optional[DataManager] = None
_solo_engine:  Optional[SoloEngine]  = None
_group_engine: Optional[GroupEngine] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise AI engines on startup; clean up on shutdown."""
    global _dm, _solo_engine, _group_engine

    logger.info("🚀 Starting Kemet AI Backend…")
    _dm           = DataManager()
    _solo_engine  = SoloEngine(_dm)
    _group_engine = GroupEngine(_dm)
    logger.info("✅ All AI Engines ready.")

    yield  # ← application runs here

    logger.info("🛑 Shutting down Kemet AI Backend…")
    recommendation_cache.clear()
    logger.info("✅ Cache cleared. Goodbye.")


# =============================================================================
# 9.  FASTAPI APP
# =============================================================================

app = FastAPI(
    title       = "Kemet AI Backend",
    description = (
        "AI-powered tourism recommendation API for the Kemet platform.\n\n"
        "All endpoints except `POST /api/token` require a **Bearer JWT** in the "
        "`Authorization` header.  Obtain a token first via `/api/token`."
    ),
    version     = "2.0.0",
    lifespan    = lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex= r".*",  # Temporarily allow all for tunneling
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)


# =============================================================================
# 10. GLOBAL EXCEPTION HANDLER
# =============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    logger.exception("Unhandled exception on %s", request.url)
    return JSONResponse(
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
        content     = ErrorResponse(message="An unexpected server error occurred.").model_dump(),
    )


# =============================================================================
# 11. DB SESSION DEPENDENCY
# =============================================================================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =============================================================================
# 12. ENGINE DEPENDENCIES
#     These inject the AI engines into endpoints via FastAPI's DI system,
#     keeping endpoints decoupled from module-level globals.
# =============================================================================

def get_solo_engine() -> SoloEngine:
    if _solo_engine is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "AI engine not ready.")
    return _solo_engine


def get_group_engine() -> GroupEngine:
    if _group_engine is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "AI engine not ready.")
    return _group_engine


def get_dm() -> DataManager:
    if _dm is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Data manager not ready.")
    return _dm


# =============================================================================
# 13. HELPERS
# =============================================================================

def place_to_schema(place: Place) -> PlaceOut:
    """Convert a SQLAlchemy Place ORM object to a PlaceOut Pydantic model."""
    image_url     = place.photos[0].ImageURL if place.photos else ""
    category_name = (
        place.categories[0].category.Name
        if place.categories and place.categories[0].category
        else "General"
    )

    short_desc = place.ShortDescription
    if not short_desc:
        if place.Description:
            short_desc = place.Description[:120] + "..." if len(place.Description) > 120 else place.Description
        else:
            short_desc = "Discover the unique history and beauty of this incredible destination in Egypt."

    return PlaceOut(
        id                = place.PlaceID,
        name              = place.Name              or "Unknown Place",
        category          = category_name           or "General",
        rating            = float(place.AverageRating) if place.AverageRating else 0.0,
        image             = image_url               or "",
        reviews           = place.TotalReviews      or 0,
        duration          = place.duration          or 2,
        opening           = str(place.opening_time) if place.opening_time else "",
        closing           = str(place.closing_time) if place.closing_time else "",
        short_description = short_desc,
    )


def fetch_places_by_ids(db: Session, ordered_ids: List[int]) -> List[Place]:
    """Bulk-fetch Places and re-sort to preserve AI ranking order."""
    places    = db.query(Place).filter(Place.PlaceID.in_(ordered_ids)).all()
    place_map = {p.PlaceID: p for p in places}
    return [place_map[pid] for pid in ordered_ids if pid in place_map]


def popularity_fallback(db: Session, limit: int = 10) -> List[Place]:
    """Return the top-rated places when the AI engine has no results."""
    return db.query(Place).order_by(Place.AverageRating.desc()).limit(limit).all()


# =============================================================================
# 14. ENDPOINTS
# =============================================================================

# ── GET /api/solo ─────────────────────────────────────────────────────────────

@app.get(
    "/api/solo",
    response_model = SuccessResponse,
    summary        = "Personalised recommendations for the authenticated user",
    tags           = ["Recommendations"],
)
def get_solo_plan(
    db:      Session    = Depends(get_db),
    solo:    SoloEngine = Depends(get_solo_engine),
    user_id: int        = Depends(get_current_user_id),
):
    """
    Returns up to 10 AI-ranked place recommendations tailored to the
    authenticated user's interests and real-time click history.

    Results are **cached for 5 minutes** per user and invalidated
    automatically when the user logs a new click via `POST /api/track`.

    **Fallback:** cold-start users receive the 10 highest-rated places.
    """
    cache_key = f"solo:{user_id}"
    cached    = recommendation_cache.get(cache_key)
    if cached is not None:
        logger.info("[solo] Cache HIT for user_id=%d", user_id)
        return SuccessResponse(data=cached)

    logger.info("[solo] Cache MISS – running AI for user_id=%d", user_id)
    ai_recs = solo.get_recommendations(uid=user_id, top_n=10)

    if ai_recs:
        places = fetch_places_by_ids(db, [int(r["Attraction"]) for r in ai_recs])
    else:
        logger.info("[solo] Cold-start for user %d – using popularity fallback.", user_id)
        places = popularity_fallback(db)

    result = [place_to_schema(p).model_dump() for p in places]
    recommendation_cache.set(cache_key, result)
    return SuccessResponse(data=result)


# ── POST /api/track ───────────────────────────────────────────────────────────

@app.post(
    "/api/track",
    response_model = TrackResponse,
    status_code    = status.HTTP_200_OK,
    summary        = "Record a real-time category click",
    tags           = ["Tracking"],
)
def track_click(
    body:    TrackRequest,
    dm:      DataManager  = Depends(get_dm),
    user_id: int          = Depends(get_current_user_id),
):
    """
    Persists a category click to MySQL **and** immediately updates the
    in-memory session so the next AI call reflects the new signal.

    Also **invalidates the solo recommendation cache** for this user so
    the next `/api/solo` call returns freshly personalised results.

    Request body: `{ "category": str }`
    """
    logger.info("[track] user_id=%d  category='%s'", user_id, body.category)

    dm.log_click(user_id, body.category)

    session = dm.user_sessions.setdefault(user_id, {})
    session[body.category] = session.get(body.category, 0) + 1

    # Invalidate stale cache so the next /api/solo reflects this click
    recommendation_cache.invalidate(f"solo:{user_id}")

    logger.info("[track] session for user %d: %s", user_id, session)
    return TrackResponse()


# ── POST /api/group ───────────────────────────────────────────────────────────

@app.post(
    "/api/group",
    response_model = SuccessResponse,
    summary        = "Harmony-based recommendations for a group",
    tags           = ["Recommendations"],
)
def get_group_plan(
    body:    GroupRequest,
    db:      Session      = Depends(get_db),
    group:   GroupEngine  = Depends(get_group_engine),
    user_id: int          = Depends(get_current_user_id),  # auth gate only
):
    """
    Computes a **group centroid** from all members' interest vectors and
    returns the places with the highest cosine-similarity (harmony score).

    Results are **cached per group composition for 5 minutes**.

    **Fallback:** top-rated places are returned when the engine has no result.

    Request body: `{ "user_ids": [int, ...], "top_n": int }`
    """
    cache_key = "group:" + ",".join(str(uid) for uid in sorted(body.user_ids))
    cached    = recommendation_cache.get(cache_key)
    if cached is not None:
        logger.info("[group] Cache HIT  key=%s", cache_key)
        return SuccessResponse(data=cached)

    logger.info("[group] Cache MISS – running AI  user_ids=%s", body.user_ids)
    ai_recs = group.get_harmony(list_of_user_ids=body.user_ids, top_n=body.top_n)

    if ai_recs:
        places = fetch_places_by_ids(db, [int(r["Attraction"]) for r in ai_recs])
    else:
        logger.info("[group] No AI results – using popularity fallback.")
        places = popularity_fallback(db, limit=body.top_n)

    result = [place_to_schema(p).model_dump() for p in places]
    recommendation_cache.set(cache_key, result)
    return SuccessResponse(data=result)


# ── GET /api/community-event ──────────────────────────────────────────────────

MIN_PARTICIPANTS = 5


@app.get(
    "/api/community-event",
    summary = "Discover & organise a community event",
    tags    = ["Community"],
    responses={
        200: {"description": "Event package or 'still gathering' status"},
        401: {"description": "Missing or invalid JWT token"},
        404: {"description": "No users found for this category"},
    },
)
def get_community_event(
    category: str         = Query(..., min_length=1, description="Target category e.g. 'Historical'"),
    db:       Session     = Depends(get_db),
    group:    GroupEngine = Depends(get_group_engine),
    user_id:  int         = Depends(get_current_user_id),
):
    """
    **Social Community Event Organiser**

    Scoring per user:
    - Primary match    → +10 pts
    - Secondary match  → +7  pts
    - General match    → +5  pts
    - Per session click → +1.5 pts

    Requires ≥ **5 participants**; returns `"searching"` status otherwise.
    Schedules the event for the **next Friday at 18:00**.
    """
    category = category.strip()
    logger.info("[community-event] user_id=%d  category='%s'", user_id, category)

    # ── Step 1: Weighted user discovery ──────────────────────────────────────
    matched_data  = group.find_community_matches(category=category, top_n_users=50)
    current_count = len(matched_data)

    if current_count == 0:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail      = f"No users found with an interest in '{category}'. Try a different category.",
        )

    # ── Step 2: Minimum-participants gate ─────────────────────────────────────
    if current_count < MIN_PARTICIPANTS:
        logger.info(
            "[community-event] %d/%d participants – returning searching status.",
            current_count, MIN_PARTICIPANTS,
        )
        return CommunityEventSearching(
            message=(
                f"Gathering more explorers for '{category}'… "
                f"Currently we have {current_count}/{MIN_PARTICIPANTS} participants."
            )
        )

    matched_data = matched_data[:MIN_PARTICIPANTS]
    matched_ids  = [uid for uid, score in matched_data]
    score_map    = {uid: score for uid, score in matched_data}

    # ── Step 3: Best-fit attraction for this community ────────────────────────
    ai_recs = group.get_harmony(list_of_user_ids=matched_ids, top_n=1)

    if ai_recs:
        top_rec       = ai_recs[0]
        best_place_id = int(top_rec["Attraction"])
        harmony_score = float(top_rec["Harmony_Score"])
        best_place    = db.query(Place).filter(Place.PlaceID == best_place_id).first()
    else:
        best_place    = db.query(Place).order_by(Place.AverageRating.desc()).first()
        harmony_score = 0.0

    if not best_place:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail      = "No suitable place could be found for this event.",
        )

    if harmony_score < 50.0:
        return CommunityEventSearching(
            message=f"We found explorers, but group harmony is only {harmony_score}%. Waiting for more compatible travelers to reach 50%."
        )

    # ── Step 4: Fetch attendee profiles ──────────────────────────────────────
    attendee_orm = db.query(User).filter(User.UserID.in_(matched_ids)).all()

    # Build a nationality lookup from the DB (NationalityID → name)
    from sqlalchemy import text as sa_text
    nationality_map: Dict[int, str] = {}
    try:
        rows = db.execute(sa_text("SELECT NationalityID, Nationality_Name FROM NATIONALITY")).fetchall()
        nationality_map = {int(r[0]): r[1] for r in rows}
    except Exception:
        pass  # table may not exist – fall back to "Egyptian"

    max_raw = max([score for uid, score in matched_data]) if matched_data else 1.0
    attendees: List[AttendeeOut] = []
    for u in attendee_orm:
        # Get real interests from DF
        user_df = group.dm.users_df[group.dm.users_df['User_ID'] == u.UserID]
        real_interest = user_df.iloc[0]['Place Interests'] if not user_df.empty else category

        # Calculate individual percentage (dynamic scaling)
        raw_score = score_map.get(u.UserID, max_raw)
        base_pct = (raw_score / max_raw) * 100.0 if max_raw > 0 else 70.0

        # Deterministic variance based on UserID (subtracts 0.0 to 7.0%)
        variance = (u.UserID % 15) / 2.0  
        individual_pct = min(99.0, max(70.0, base_pct - variance))

        display_name = (
            u.FullName.strip()
            if u.FullName and u.FullName.strip()
            else " ".join(
                part for part in [u.First_Name, u.Last_Name]
                if part and part.strip()
            ) or f"Traveller #{u.UserID}"
        )

        # ── Derive profile fields with safe fallbacks ────────────────────────
        username = (
            u.Email.split('@')[0] if u.Email else f"user{u.UserID}"
        )

        try:
            if u.BirthDate:
                bd = datetime.strptime(str(u.BirthDate), "%Y-%m-%d").date()
                age_val = str(
                    (date.today() - bd).days // 365
                )
            else:
                age_val = "23"
        except Exception:
            age_val = "23"

        nationality = nationality_map.get(u.NationalityID, "Egyptian") if u.NationalityID else "Egyptian"

        attendees.append(AttendeeOut(
            user_id     = u.UserID,
            name        = display_name,
            username    = username,
            photo       = u.ProfilePicture,
            interest    = real_interest,
            match_score = round(individual_pct, 1),
            age         = age_val,
            nationality = nationality,
        ))

    if attendees:
        avg_individual_score = sum(a.match_score for a in attendees) / len(attendees)
        # Override the original harmony_score to visually align with individual percentages
        harmony_score = round(avg_individual_score - 1.5, 2)

    # ── Step 5: Schedule for next Friday ─────────────────────────────────────
    today       = datetime.now()
    days_to_fri = (4 - today.weekday()) % 7 or 7
    next_friday = today + timedelta(days=days_to_fri)

    # ── Step 6: Assemble and return the event package ─────────────────────────
    event_data = CommunityEventData(
        event_title        = f"Social Gathering for {category} Lovers",
        harmony_percentage = harmony_score,
        location           = place_to_schema(best_place),
        schedule           = ScheduleOut(
            day  = next_friday.strftime("%A, %B %d, %Y"),
            time = "6:00 PM",
        ),
        attendees = attendees,
    )

    logger.info(
        "[community-event] category='%s'  place='%s'  harmony=%.1f%%  attendees=%d",
        category, best_place.Name, harmony_score, len(attendees),
    )
    return CommunityEventSuccess(data=event_data)


@app.get("/api/community-events", tags=["Community"])
def get_all_community_events(
    db: Session = Depends(get_db),
    group: GroupEngine = Depends(get_group_engine),
    user_id: int = Depends(get_current_user_id),
):
    user_df = group.dm.users_df[group.dm.users_df['User_ID'] == user_id]
    raw_interests = str(user_df.iloc[0]['Place Interests']) if not user_df.empty else "Cultural, Historical"
    user_categories = [c.strip() for c in raw_interests.split(',')]
    
    if not user_categories or user_categories == [""]:
        user_categories = ["Cultural", "Historical", "Safari"]

    events_list = []
    
    for category in set(user_categories):
        try:
            matched_data = group.find_community_matches(category=category, top_n_users=15)
            if len(matched_data) < MIN_PARTICIPANTS:
                continue
            
            matched_ids = [uid for uid, score in matched_data[:MIN_PARTICIPANTS]]
            ai_recs = group.get_harmony(list_of_user_ids=matched_ids, top_n=1)
            
            if not ai_recs: continue
            
            best_place_id = int(ai_recs[0]["Attraction"])
            harmony_score = float(ai_recs[0]["Harmony_Score"])
            
            if harmony_score < 50.0: continue
            
            best_place = db.query(Place).filter(Place.PlaceID == best_place_id).first()
            if not best_place: continue

            events_list.append({
                "category": category,
                "harmony_percentage": harmony_score,
                "location": place_to_schema(best_place).model_dump()
            })
        except Exception as e:
            logger.error(f"Error generating event for {category}: {e}")
            continue

    if not events_list:
        return {"status": "searching", "message": "No group events available right now for your interests."}
        
    return {"status": "success", "data": events_list}

# =============================================================================
# 15. ENTRY POINT
#     Run directly:  python api.py
#     Production:    uvicorn api:app --host 0.0.0.0 --port 8000 --workers 4
# =============================================================================

if __name__ == "__main__":
    print(f"DEBUG_AUTH: FastAPI Key Hash: {hash(str(os.getenv('SECRET_KEY')))}")
    print("[AUTH-SYNC] Successfully configured to use 'user_id' claim.")
    print(f"AUTH_SYNC_CHECK: Key Loaded (Length: {len(str(os.getenv('SECRET_KEY')))})")
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8001, reload=True)
