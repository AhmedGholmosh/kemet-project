import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

class GroupEngine:
    def __init__(self, data_manager):
        self.dm = data_manager

    def get_harmony(self, list_of_user_ids, top_n=4, strategy="average"):
        if not list_of_user_ids: return []

        all_categories = sorted(self.dm.attractions["Category"].unique().tolist())
        n_categories = len(all_categories)
        category_index = {cat: idx for idx, cat in enumerate(all_categories)}

        user_matrix = []
        for uid in list_of_user_ids:
            user_row = self.dm.users_df[self.dm.users_df['User_ID'] == uid]
            if user_row.empty: continue

            # ── Fix: split comma-separated interests into individual tokens ───
            # Before: {"Historical, Safari": 1.0}  → never matches category_index
            # After:  {"Historical": 1.0, "Safari": 1.0}  → correct index lookup
            raw_interests = str(user_row.iloc[-1]['Place Interests'])
            interest_list = [i.strip() for i in raw_interests.split(",") if i.strip()]

            # Seed merged_weights with 1.0 per declared interest category
            merged_weights = {cat: 1.0 for cat in interest_list}

            # Apply real-time session click boost (+1.5 per click)
            for cat, clicks in self.dm.user_sessions.get(uid, {}).items():
                merged_weights[cat] = merged_weights.get(cat, 0.0) + (clicks * 1.5)

            # Map weights onto the category-index vector
            user_vector = np.zeros(n_categories, dtype=np.float64)
            for cat, weight in merged_weights.items():
                if cat in category_index:
                    user_vector[category_index[cat]] = weight

            user_matrix.append(user_vector)

        if not user_matrix: return []

        user_matrix_np = np.vstack(user_matrix)

        def encode_destination(category):
            vec = np.zeros(n_categories, dtype=np.float64)
            if category in category_index: vec[category_index[category]] = 1.0
            return vec

        destination_matrix = np.vstack(self.dm.attractions["Category"].map(encode_destination).to_numpy())
        
        # Calculate cosine similarity for all users vs all destinations at once
        raw_similarities = cosine_similarity(user_matrix_np, destination_matrix)
        
        # Apply group recommender strategy
        if strategy == "least_misery":
            aggregated_similarity = raw_similarities.min(axis=0)
        elif strategy == "most_pleasure":
            aggregated_similarity = raw_similarities.max(axis=0)
        else:
            aggregated_similarity = raw_similarities.mean(axis=0)
            
        harmony_scores = np.round(aggregated_similarity * 100.0, 2)

        attractions_copy = self.dm.attractions[["Attraction", "Category"]].copy()
        attractions_copy["Harmony_Score"] = harmony_scores

        filtered_df = attractions_copy[attractions_copy["Harmony_Score"] > 0]
        top_df = filtered_df.sort_values("Harmony_Score", ascending=False).drop_duplicates(subset=["Attraction"]).head(top_n)

        return [{"Attraction": row["Attraction"], "Category": row["Category"], "Harmony_Score": float(row["Harmony_Score"])} for _, row in top_df.iterrows()]

    # ── Community Matcher (Weighted Interest Scoring) ─────────────────────────
    def find_community_matches(self, category: str, top_n_users: int = 5) -> list:
        """
        Discovers users who share an interest in `category` using a
        positional weighted scoring system.

        Scoring per user:
          • Primary   match (1st interest)  → +10 pts
          • Secondary match (2nd interest)  → +7  pts
          • General   match (3rd+ interest) → +5  pts
          • Session boost per click         → +1.5 pts each

        Only users with a total score > 0 are returned.
        Results are sorted descending by score, capped at top_n_users.

        Args:
            category     : Target category for the event (case-insensitive).
            top_n_users  : Maximum User_IDs to return (minimum gate enforced
                           externally by the API layer).

        Returns:
            Sorted list of User_IDs (highest score first).
        """
        if self.dm.users_df.empty:
            print("⚠️  find_community_matches: users_df is empty.")
            return []

        cat_lower = category.strip().lower()

        # ── Pass 1: positional scoring against users_df (Vectorized) ────────
        df = self.dm.users_df.dropna(subset=["User_ID"])
        if df.empty:
            user_scores = pd.Series(dtype=float)
        else:
            interests = df["Place Interests"].fillna("").astype(str).str.lower()
            # Split comma-separated string, handle whitespace around commas
            expanded = interests.str.split(r'\s*,\s*', expand=True)

            if expanded.empty or len(expanded.columns) == 0:
                user_scores = pd.Series(0.0, index=df["User_ID"].astype(int))
            else:
                # Boolean mask for substring matches across all interest columns
                match_mask = expanded.apply(lambda col: col.str.contains(cat_lower, na=False, regex=False))
                
                # Setup positional weights array
                n_cols = expanded.shape[1]
                weights = np.zeros(n_cols)
                if n_cols > 0: weights[0] = 10.0
                if n_cols > 1: weights[1] = 7.0
                if n_cols > 2: weights[2:] = 5.0
                
                # Apply weights and take sum to count all matching interests
                scores_array = (match_mask * weights).sum(axis=1)
                user_scores = pd.Series(scores_array.values, index=df["User_ID"].astype(int))

        # ── Pass 2: real-time session click boost ─────────────────────────────
        session_boosts = {}
        for uid, session in self.dm.user_sessions.items():
            boost = sum(count * 1.5 for clicked_cat, count in session.items()
                        if cat_lower in clicked_cat.strip().lower())
            if boost > 0:
                session_boosts[int(uid)] = boost

        if session_boosts:
            boost_series = pd.Series(session_boosts, dtype=float)
            user_scores = user_scores.add(boost_series, fill_value=0.0)

        # ── Finalize ─────────────────────────────────────────────────────────
        qualified = user_scores[user_scores > 0]

        if qualified.empty:
            print(f"ℹ️  find_community_matches: no users matched category '{category}'.")
            return []

        ranked = qualified.sort_values(ascending=False).head(top_n_users)

        print(
            f"🤝 Community Match  category='{category}'  "
            f"top_scores={[(int(uid), round(s, 1)) for uid, s in ranked.items()]}"
        )
        return [(int(uid), float(score)) for uid, score in ranked.items()]