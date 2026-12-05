"""
Deterministic sample data so the project runs offline.
500 shots, 5 players, realistic zone mix. Seed fixed so
every run gives the same output — good for a portfolio.
"""

import numpy as np
import pandas as pd

PLAYERS = [
    "LeBron James",
    "Anthony Davis",
    "Austin Reaves",
    "D'Angelo Russell",
    "Rui Hachimura",
]

ZONES = [
    ("Restricted Area", 0.28, 0.65),
    ("Paint (Non-RA)", 0.12, 0.42),
    ("Mid-Range", 0.18, 0.41),
    ("Corner 3", 0.12, 0.39),
    ("Above Break 3", 0.30, 0.355),
]

# Give each player a small true skill offset so the summary is interesting
PLAYER_SKILL = {
    "LeBron James": 0.03,
    "Anthony Davis": 0.04,
    "Austin Reaves": 0.02,
    "D'Angelo Russell": -0.01,
    "Rui Hachimura": 0.00,
}


def make_shots(n=500, seed=42):
    rng = np.random.default_rng(seed)
    zones = [z[0] for z in ZONES]
    probs = [z[1] for z in ZONES]
    base_pct = {z[0]: z[2] for z in ZONES}

    rows = []
    for i in range(n):
        player = PLAYERS[i % len(PLAYERS)]
        zone = rng.choice(zones, p=probs)
        p_make = max(0.05, min(0.95, base_pct[zone] + PLAYER_SKILL[player]))
        made = int(rng.random() < p_make)
        points = (3 if "3" in zone else 2) * made
        # Approximate distance for the zone
        dist = {
            "Restricted Area": rng.uniform(0, 4),
            "Paint (Non-RA)": rng.uniform(4, 10),
            "Mid-Range": rng.uniform(10, 22),
            "Corner 3": 22.0,
            "Above Break 3": rng.uniform(23, 28),
        }[zone]
        rows.append({
            "player_name": player,
            "PLAYER_NAME": player,
            "SHOT_ZONE_BASIC": zone,
            "SHOT_TYPE": "3PT Field Goal" if "3" in zone else "2PT Field Goal",
            "SHOT_DISTANCE": round(float(dist), 1),
            "SHOT_MADE_FLAG": made,
            "made": made,
            "points": points,
        })
    return pd.DataFrame(rows)


def make_stints(seed=7):
    """12 stints across 4 lineups. Numbers are plausible, not real games."""
    rng = np.random.default_rng(seed)
    lineups = [
        "LeBron James | Anthony Davis | Austin Reaves | D'Angelo Russell | Rui Hachimura",
        "LeBron James | Anthony Davis | Austin Reaves | Max Christie | Jaxson Hayes",
        "Anthony Davis | Austin Reaves | D'Angelo Russell | Rui Hachimura | Cam Reddish",
        "LeBron James | Austin Reaves | D'Angelo Russell | Rui Hachimura | Christian Wood",
    ]
    # True net rating per lineup, so the ranking is stable
    true_net = [8.5, 3.2, -2.1, -6.4]
    rows = []
    for idx, lineup in enumerate(lineups):
        for _ in range(3):
            minutes = float(rng.uniform(4, 12))
            poss = int(minutes * 2.0)  # ~2 poss per minute per team
            pts_for = int(poss * (1.12 + true_net[idx] / 200 + rng.normal(0, 0.05)))
            pts_against = int(poss * (1.12 - true_net[idx] / 200 + rng.normal(0, 0.05)))
            rows.append({
                "lineup": lineup,
                "minutes": round(minutes, 1),
                "pts_for": pts_for,
                "pts_against": pts_against,
                "fga": int(poss * 0.88),
                "orb": int(poss * 0.10),
                "tov": int(poss * 0.13),
                "fta": int(poss * 0.22),
            })
    return pd.DataFrame(rows)
