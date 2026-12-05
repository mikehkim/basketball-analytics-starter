"""
Lineup Net Rating.

Net Rating = (Points For - Points Against) per 100 possessions.

We work from stints: a continuous stretch with the same 5-man unit
on the floor. Each stint has points for, points against, and possessions.

Possessions (simple estimate, the standard one):
  Poss = FGA - ORB + TOV + 0.44 * FTA

For the starter we use the sample play-by-play stints in
make_sample_data.py. In live mode, you would parse NBA play-by-play
and split on substitutions — same logic, more rows.
"""

import pandas as pd


def possessions(fga, orb, tov, fta):
    return fga - orb + tov + 0.44 * fta


def lineup_net_rating(stints_df):
    """stints_df columns: lineup (str, 5 names joined by ' | '),
    pts_for, pts_against, fga, orb, tov, fta, minutes

    Returns one row per lineup with net rating per 100.
    """
    df = stints_df.copy()
    df["poss"] = df.apply(
        lambda r: possessions(r["fga"], r["orb"], r["tov"], r["fta"]),
        axis=1,
    )
    # Guard against zero possessions
    df = df[df["poss"] > 0]

    g = df.groupby("lineup").agg(
        minutes=("minutes", "sum"),
        poss=("poss", "sum"),
        pts_for=("pts_for", "sum"),
        pts_against=("pts_against", "sum"),
        stints=("lineup", "size"),
    ).reset_index()

    g["off_rtg"] = g["pts_for"] / g["poss"] * 100
    g["def_rtg"] = g["pts_against"] / g["poss"] * 100
    g["net_rtg"] = g["off_rtg"] - g["def_rtg"]
    return g.sort_values("net_rtg", ascending=False)
