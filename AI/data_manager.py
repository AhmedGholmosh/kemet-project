import logging
import os

import pandas as pd
from sklearn.neighbors import NearestNeighbors
from scipy.sparse import csr_matrix
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger("kemet.data_manager")

# ---------------------------------------------------------------------------
# Read credentials from environment — never hard-code secrets in source code.
# For local dev, create a .env file and call load_dotenv() in api.py.
# ---------------------------------------------------------------------------
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "mysql+pymysql://root:123456@localhost/kemet",   # fallback for local dev only
)


class DataManager:
    def __init__(self):
        # FIX 4: single SQLAlchemy engine shared with api.py — one pool, one credential
        self._engine = create_engine(
            DATABASE_URL,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
        )
        self.SessionLocal = sessionmaker(bind=self._engine)

        logger.info("🔄 Connecting to Kemet DB and initialising AI…")

        self.user_sessions: dict = {}
        self.attractions  = pd.DataFrame()
        self.ratings_df   = pd.DataFrame()
        self.users_df     = pd.DataFrame()

        self.load_data_from_db()
        self.train_ml_engine()

    # ------------------------------------------------------------------
    def load_data_from_db(self) -> None:
        """Pull live data from MySQL into in-memory DataFrames."""
        query_places = text("""
            SELECT p.PlaceID, p.Name, p.AverageRating, c.Name AS Category
            FROM   place p
            LEFT JOIN place_category pc ON p.PlaceID  = pc.PlaceID
            LEFT JOIN category       c  ON pc.CategoryID = c.CategoryID
        """)
        query_ratings = text(
            "SELECT UserID, PlaceID, rating FROM place_review"
        )
        query_users = text("""
            SELECT u.*, GROUP_CONCAT(c.Name) AS interests
            FROM user u
            LEFT JOIN user_interest ui ON u.UserID = ui.UserID
            LEFT JOIN category c ON ui.CategoryID = c.CategoryID
            GROUP BY u.UserID
        """)

        try:
            with self._engine.connect() as conn:
                self.attractions = pd.read_sql(query_places,  conn)
                self.ratings_df  = pd.read_sql(query_ratings, conn)
                self.users_df    = pd.read_sql(query_users,   conn)

            # Normalise column names
            self.attractions.rename(columns={'PlaceID': 'Attraction'}, inplace=True)
            self.ratings_df.rename(
                columns={'PlaceID': 'Attraction', 'rating': 'Rating'},
                inplace=True,
            )
            if 'UserID' in self.users_df.columns:
                self.users_df.rename(columns={'UserID': 'User_ID'}, inplace=True)

            # Map dynamic interest column
            interest_col = next((col for col in self.users_df.columns if 'interest' in col.lower()), None)
            
            if interest_col:
                self.users_df.rename(columns={interest_col: 'Place Interests'}, inplace=True)
                self.users_df['Place Interests'].fillna("", inplace=True)
            else:
                logger.error("CRITICAL: No 'interests' column found in MySQL USER table. Returning empty strings.")
                self.users_df['Place Interests'] = ""

            logger.info(
                "✅ Data sync complete: %d places, %d ratings loaded.",
                len(self.attractions), len(self.ratings_df),
            )

        except Exception as exc:
            logger.error("❌ Database load failed: %s", exc)
            self.attractions = pd.DataFrame(
                columns=['Attraction', 'Name', 'AverageRating', 'Category']
            )
            self.ratings_df = pd.DataFrame(
                columns=['UserID', 'Attraction', 'Rating']
            )
            self.users_df = pd.DataFrame(columns=['User_ID'])

    # ------------------------------------------------------------------
    def train_ml_engine(self) -> None:
        """Train a KNN collaborative-filter on the ratings matrix."""
        if len(self.ratings_df) < 2:
            logger.warning(
                "⚠️ Insufficient ratings (%d) — falling back to popularity.",
                len(self.ratings_df),
            )
            return

        try:
            # FIX 5: use POST-RENAME column names ('Attraction', 'UserID', 'Rating')
            # Before (broken): index='PlaceID', columns='UserID', values='rating'
            # After  (correct): 'Attraction' and 'Rating' match the renamed DataFrame
            self.interaction_matrix = (
                self.ratings_df
                .pivot_table(
                    index='Attraction',   # ← was 'PlaceID'  → KeyError
                    columns='UserID',     # ← UserID was NOT renamed in ratings_df
                    values='Rating',      # ← was 'rating'   → KeyError
                )
                .astype(float)           # FIX 6: explicit dtype avoids Pandas
                .fillna(0.0)             #         FutureWarning on object columns
            )

            sparse_matrix = csr_matrix(self.interaction_matrix.values)
            n_neighbors   = min(3, len(self.interaction_matrix))

            self.ml_model = NearestNeighbors(
                metric='cosine', algorithm='brute', n_neighbors=n_neighbors
            )
            self.ml_model.fit(sparse_matrix)
            logger.info("✅ AI engine trained successfully.")

        except Exception as exc:
            logger.warning("⚠️ AI training failed: %s", exc)

    # ------------------------------------------------------------------
    def log_click(self, user_id: int, category_name: str) -> None:
        """Persist a category click to MySQL."""
        # FIX 7: wrap ALL DB work in try/finally so the connection is ALWAYS
        # closed — even when cursor.execute() or conn.commit() raises an error.
        # Without this, a failed INSERT leaks the connection permanently.
        conn = self._engine.raw_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT CategoryID FROM category WHERE Name = %s",
                (category_name,),
            )
            cat_result = cursor.fetchone()

            if cat_result:
                category_id = cat_result[0]
                cursor.execute(
                    "INSERT INTO user_clicks (UserID, CategoryID) VALUES (%s, %s)",
                    (user_id, category_id),
                )
                conn.commit()
                logger.info(
                    "🎯 Click logged: user_id=%d  category='%s'",
                    user_id, category_name,
                )
            else:
                logger.warning(
                    "⚠️ Category '%s' not found in DB — click not logged.",
                    category_name,
                )

        except Exception as exc:
            logger.error("⚠️ Tracking log error: %s", exc)
            conn.rollback()

        finally:
            # FIX 7 (cont.): this line now runs on EVERY exit path — normal or exception
            conn.close()