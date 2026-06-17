import os
import random
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "123456")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "kemet")

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL)

categories = ['Historical', 'Cultural', 'Marine', 'Safari', 'Oasis', 'Ecotourism', 'Religious', 'Medical']

def seed_db():
    try:
        with engine.begin() as conn:
            # Step A: Alter schema
            try:
                conn.execute(text("ALTER TABLE user ADD COLUMN interests VARCHAR(255);"))
                print("Added 'interests' column to 'user' table.")
            except Exception as e:
                # Catch specific operational error if the column already exists
                print(f"Column 'interests' might already exist or could not be added: {e}")
            
            # Step B: Fetch all existing IDs from the user table
            # Primary key in USER table is UserID
            try:
                result = conn.execute(text("SELECT UserID FROM user;"))
            except Exception as e:
                print("Failed to select UserID, trying 'id' instead...")
                result = conn.execute(text("SELECT id FROM user;"))
                
            user_ids = [row[0] for row in result.fetchall()]
            
            print(f"Found {len(user_ids)} users. Seeding interests...")
            
            # Step D: Loop and update
            for uid in user_ids:
                random_interests = ", ".join(random.sample(categories, k=random.randint(2, 3)))
                try:
                    conn.execute(
                        text("UPDATE user SET interests = :interests WHERE UserID = :uid"),
                        {"interests": random_interests, "uid": uid}
                    )
                except Exception as e:
                    conn.execute(
                        text("UPDATE user SET interests = :interests WHERE id = :uid"),
                        {"interests": random_interests, "uid": uid}
                    )
                
            print(f"Successfully seeded interests for {len(user_ids)} users.")
            
    except Exception as exc:
        print(f"An error occurred: {exc}")

if __name__ == "__main__":
    seed_db()
