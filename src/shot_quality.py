"""
Shot Quality model.

Question: Is a shot a good shot, before we know if it went in?

Expected Points = league FG% for that zone * points (2 or 3)
Shot Quality Added = actual points - expected points

Zones are the standard NBA zones. Keep the model simple and honest:
this is a zone baseline. Defender distance and shot clock are the
next upgrades, not part of v1.
"""

import pandas as pd

# League averages 2023-25, rounded. Cite this in your write-up.
LEAGUE_FG_PCT = {
    "Restricted Area": 0.65,
    "Paint (Non-RA)": 0.42,
    "Mid-Range": 0.41,
    "Corner 3": 0.39,
    "Above Break 3": 0.355,
}

ZONE_POINTS = {
    "Restricted Area": 2,
    "Paint (Non-RA)": 2,
    "Mid-Range": 2,
    "Corner 3": 3,
    "Above Break 3": 3,
}


def classify_zone(shot_zone_basic, shot_zone_area=None, shot_distance=None):
    """Map nba_api SHOT_ZONE_BASIC to our 5 zones."""
    if pd.isna(shot_zone_basic):
        return "Mid-Range"
    z = str(shot_zone_basic)
    if z == "Restricted Area":
        return "Restricted Area"
    if z in ("In The Paint (Non-RA)", "Paint (Non-RA)", "Paint"):
        return "Paint (Non-RA)"
    if z == "Mid-Range":
        return "Mid-Range"
    if z in ("Left Corner 3", "Right Corner 3", "Corner 3"):
        return "Corner 3"
    if "Corner 3" in z:
        return "Corner 3"
    if "3" in z:
        return "Above Break 3"
    # Fallback by distance, for sample data that only has distance
    if shot_distance is not None:
        if shot_distance <= 4:
            return "Restricted Area"
        if shot_distance <= 10:
            return "Paint (Non-RA)"
        if shot_distance < 22:
            return "Mid-Range"
        return "Above Break 3"
    return "Mid-Range"


def add_expected_points(df):
    """Add zone, expected_points, shot_quality_added to a shots DataFrame.

    Expects columns: SHOT_MADE_FLAG (1/0) or made (bool),
    SHOT_TYPE ("2PT Field Goal" / "3PT Field Goal") or points,
    SHOT_ZONE_BASIC, and optionally SHOT_DISTANCE.
    Returns a copy with new columns.
    """
    df = df.copy()

    # Normalize made / points
    if "SHOT_MADE_FLAG" in df.columns:
        df["made"] = df["SHOT_MADE_FLAG"].astype(int)
    elif "made" not in df.columns:
        df["made"] = 0

    if "points" not in df.columns:
        if "SHOT_TYPE" in df.columns:
            df["points"] = df.apply(
                lambda r: (3 if "3PT" in str(r["SHOT_TYPE"]) else 2) * int(r["made"]),
                axis=1,
            )
        else:
            df["points"] = df["made"] * 2

    # Zone
    if "SHOT_ZONE_BASIC" in df.columns:
        df["zone"] = df["SHOT_ZONE_BASIC"].apply(classify_zone)
    elif "shot_distance" in df.columns:
        df["zone"] = df["shot_distance"].apply(
            lambda d: classify_zone(None, shot_distance=d)
        )
    else:
        df["zone"] = "Mid-Range"

    df["league_fg_pct"] = df["zone"].map(LEAGUE_FG_PCT)
    df["shot_value"] = df["zone"].map(ZONE_POINTS)
    df["expected_points"] = df["league_fg_pct"] * df["shot_value"]
    df["shot_quality_added"] = df["points"] - df["expected_points"]
    return df


def summarize_by_player(df):
    """One row per player: shots, FG%, actual PPP, expected PPP, added."""
    g = df.groupby("player_name", dropna=False) if "player_name" in df.columns else df.groupby("PLAYER_NAME", dropna=False)
    out = g.agg(
        shots=("made", "size"),
        made=("made", "sum"),
        actual_points=("points", "sum"),
        expected_points=("expected_points", "sum"),
        added=("shot_quality_added", "sum"),
    ).reset_index()
    out["fg_pct"] = out["made"] / out["shots"]
    out["actual_ppp"] = out["actual_points"] / out["shots"]
    out["expected_ppp"] = out["expected_points"] / out["shots"]
    out["added_per_shot"] = out["added"] / out["shots"]
    return out.sort_values("added_per_shot", ascending=False)


def summarize_by_zone(df):
    """One row per zone: league baseline vs actual in this sample."""
    g = df.groupby("zone")
    out = g.agg(
        shots=("made", "size"),
        made=("made", "sum"),
        actual_points=("points", "sum"),
        expected_points=("expected_points", "sum"),
    ).reset_index()
    out["fg_pct"] = out["made"] / out["shots"]
    out["actual_ppp"] = out["actual_points"] / out["shots"]
    out["expected_ppp"] = out["expected_points"] / out["shots"]
    return out.sort_values("expected_ppp", ascending=False)
