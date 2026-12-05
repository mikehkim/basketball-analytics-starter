"""
Live NBA fetch via nba_api, with cache + graceful fallback.

No API key needed. nba_api is rate-limited, so we sleep 1s and
cache to data/. If it fails (no internet, timeout, NBA blocks),
the caller falls back to sample data — main.py tells you which
mode it is in.
"""

import os
import time
import pandas as pd

CACHE_DIR = "data"


def fetch_shot_chart(player_name=None, team_id=None, season="2024-25"):
    """Return a shots DataFrame in the same shape as sample data.
    Returns None on any failure — caller should fall back.
    """
    try:
        from nba_api.stats.endpoints import shotchartdetail
        from nba_api.stats.static import players, teams
    except ImportError:
        print("nba_api not installed — run pip install -r requirements.txt")
        return None

    try:
        player_id = 0
        if player_name:
            found = players.find_players_by_full_name(player_name)
            if not found:
                print(f"Player not found: {player_name}")
                return None
            player_id = found[0]["id"]

        tid = team_id or 0
        if team_id is None and player_name is None:
            # Default: Lakers
            la = teams.find_teams_by_full_name("Los Angeles Lakers")
            tid = la[0]["id"] if la else 1610612747

        cache_file = os.path.join(
            CACHE_DIR, f"shots_{season}_{player_id}_{tid}.csv"
        )
        if os.path.exists(cache_file):
            print(f"Using cached shots: {cache_file}")
            return pd.read_csv(cache_file)

        print("Fetching from NBA API (this takes ~10 sec)...")
        time.sleep(1)
        resp = shotchartdetail.ShotChartDetail(
            team_id=tid,
            player_id=player_id,
            season_type_all_star="Regular Season",
            season_nullable=season,
            context_measure_simple="FGA",
        )
        df = resp.get_data_frames()[0]
        if df.empty:
            return None

        # Normalize to our schema
        out = pd.DataFrame({
            "player_name": df["PLAYER_NAME"],
            "PLAYER_NAME": df["PLAYER_NAME"],
            "SHOT_ZONE_BASIC": df["SHOT_ZONE_BASIC"],
            "SHOT_TYPE": df["SHOT_TYPE"],
            "SHOT_DISTANCE": df["SHOT_DISTANCE"],
            "SHOT_MADE_FLAG": df["SHOT_MADE_FLAG"],
        })
        os.makedirs(CACHE_DIR, exist_ok=True)
        out.to_csv(cache_file, index=False)
        return out
    except Exception as e:
        print(f"Live fetch failed ({e}) — falling back to sample data.")
        return None
