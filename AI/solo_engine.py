import pandas as pd
import numpy as np
import random
from datetime import datetime


class SoloEngine:
    def __init__(self, data_manager):
        self.dm = data_manager

    @staticmethod
    def _haversine(lat1, lon1, lat2, lon2):
        """Vectorized Haversine distance in km."""
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = np.sin(dlat/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2.0)**2
        c = 2 * np.arcsin(np.sqrt(a))
        return 6371.0 * c  # Earth radius in km

    def get_recommendations(self, uid, top_n=10, user_lat=None, user_lng=None, current_hour=None, weather_condition=None):
        weights = {}

        # 1. Pull the user's declared interests from the DB
        user_data = self.dm.users_df[self.dm.users_df['User_ID'] == uid]
        if not user_data.empty:
            user_row = user_data.iloc[-1]
            raw_interests = str(user_row.get('Place Interests', ''))
            # FIX 1: split comma-separated string into individual category tokens
            for cat in [i.strip() for i in raw_interests.split(',') if i.strip()]:
                weights[cat] = weights.get(cat, 0.0) + 1.0

        # 2. Boost weights with real-time session clicks (+1.5 per click)
        for cat, count in self.dm.user_sessions.get(uid, {}).items():
            weights[cat] = weights.get(cat, 0.0) + (count * 1.5)

        # 3. Cold-start: no interests and no clicks → return empty (caller uses fallback)
        if not weights:
            return []

        # 4. Compute average ratings per attraction
        avg_r = (
            self.dm.ratings_df
            .groupby('Attraction')['Rating']
            .mean()
            .reset_index()
            .rename(columns={'Rating': 'Avg_Rating'})
        )
        full_data = pd.merge(self.dm.attractions, avg_r, on='Attraction', how='left')
        full_data['Avg_Rating'] = full_data['Avg_Rating'].astype(float).fillna(2.5)

        # 5. Seasonal context score (vectorized — no apply/row-loop)
        # FIX 2: vectorized replacement for the slow apply(axis=1) pattern
        current_season = (
            'Winter/Spring'
            if datetime.now().month in {1, 2, 3, 4, 5, 10, 11, 12}
            else 'Summer'
        )
        if 'Best_Season' in full_data.columns:
            in_season = full_data['Best_Season'].isin([current_season, 'All-Year'])
            full_data['Context_Score'] = full_data['Avg_Rating'].where(
                in_season, full_data['Avg_Rating'] * 0.5
            )
            full_data.loc[in_season, 'Context_Score'] = (
                full_data.loc[in_season, 'Avg_Rating'] * 1.5
            )
        else:
            # Best_Season not yet in DB schema — use rating directly
            full_data['Context_Score'] = full_data['Avg_Rating']

        # ── REAL-TIME CONTEXT MODIFIERS ──

        # Geospatial Modifier
        if user_lat is not None and user_lng is not None:
            if 'Latitude' in full_data.columns and 'Longitude' in full_data.columns:
                dest_lats = pd.to_numeric(full_data['Latitude'], errors='coerce')
                dest_lngs = pd.to_numeric(full_data['Longitude'], errors='coerce')
                
                distances = self._haversine(user_lat, user_lng, dest_lats, dest_lngs)
                
                full_data['Context_Score'] = np.where(
                    distances <= 10.0, 
                    full_data['Context_Score'] * 1.2, 
                    np.where(
                        distances > 50.0, 
                        full_data['Context_Score'] * 0.8, 
                        full_data['Context_Score']
                    )
                )

        # Temporal Modifier
        if current_hour is not None:
            if current_hour >= 19:
                night_mask = pd.Series(False, index=full_data.index)
                if 'Category' in full_data.columns:
                    night_mask = night_mask | full_data['Category'].str.lower().isin(['nightlife', 'entertainment'])
                if 'Is_Nightlife' in full_data.columns:
                    night_mask = night_mask | (full_data['Is_Nightlife'] == True)
                
                full_data['Context_Score'] = np.where(
                    night_mask, 
                    full_data['Context_Score'] * 1.2, 
                    full_data['Context_Score'] * 0.8
                )

        # Weather Modifier
        if weather_condition in ['Rain', 'Extreme Heat']:
            indoor_mask = pd.Series(False, index=full_data.index)
            outdoor_mask = pd.Series(False, index=full_data.index)
            
            if 'Environment' in full_data.columns:
                indoor_mask = indoor_mask | full_data['Environment'].str.lower().str.contains('indoor', na=False)
                outdoor_mask = outdoor_mask | full_data['Environment'].str.lower().str.contains('outdoor', na=False)
            elif 'Indoor_Outdoor' in full_data.columns:
                indoor_mask = indoor_mask | full_data['Indoor_Outdoor'].str.lower().str.contains('indoor', na=False)
                outdoor_mask = outdoor_mask | full_data['Indoor_Outdoor'].str.lower().str.contains('outdoor', na=False)
                
            full_data['Context_Score'] = np.where(
                indoor_mask, 
                full_data['Context_Score'] * 1.5, 
                full_data['Context_Score']
            )
            full_data['Context_Score'] = np.where(
                outdoor_mask, 
                full_data['Context_Score'] * 0.5, 
                full_data['Context_Score']
            )

        # 6. Seed results with best match for top-weighted category
        top_cat = max(weights, key=weights.get)
        context_recs_df = (
            full_data[full_data['Category'] == top_cat]
            .sort_values('Context_Score', ascending=False)
            .head(1)
        )

        # 7. Fill remaining slots with weighted-random category picks
        if len(context_recs_df) < top_n:
            cats  = list(weights.keys())
            probs = list(weights.values())
            picks = random.choices(cats, weights=probs, k=(top_n - len(context_recs_df)))

            frames = [context_recs_df]
            for cat in set(picks):
                already_seen = context_recs_df['Attraction']
                subset = full_data[
                    (full_data['Category'] == cat) &
                    (~full_data['Attraction'].isin(already_seen))
                ]
                frames.append(
                    subset.sort_values('Context_Score', ascending=False)
                          .head(picks.count(cat))
                )

            # FIX 3: ignore_index=True prevents duplicate integer indices that corrupt
            # subsequent .head(), .isin(), and .to_dict() calls
            context_recs_df = pd.concat(frames, ignore_index=True)

        cols = ['Attraction', 'Category', 'Avg_Rating', 'Context_Score']
        return context_recs_df[cols].to_dict(orient='records')