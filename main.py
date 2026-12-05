#!/usr/bin/env python3
"""
Basketball Analytics Starter — run this.

Usage:
  python3 main.py                          # sample mode, works offline
  python3 main.py --live                   # Lakers 2024-25, live NBA API
  python3 main.py --live --player "LeBron James"
  python3 main.py --live --season 2023-24

Output in output/:
  shot_quality.csv, shot_quality_summary.csv, lineup_net_rating.csv
  shot_chart.png, lineup_chart.png, report.html
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from src.shot_quality import add_expected_points, summarize_by_player, summarize_by_zone
from src.lineup import lineup_net_rating
from src.make_sample_data import make_shots, make_stints
from src.fetch_nba import fetch_shot_chart


def make_charts(zone_summary, lineup_df, out_dir):
    # Chart 1: Expected vs Actual PPP by zone
    plt.figure(figsize=(9, 5))
    x = zone_summary["zone"]
    plt.bar(x, zone_summary["expected_ppp"], alpha=0.6, label="Expected PPP (league baseline)")
    plt.bar(x, zone_summary["actual_ppp"], alpha=0.9, label="Actual PPP (this sample)")
    plt.ylabel("Points per shot")
    plt.title("Shot Quality by Zone — Expected vs Actual")
    plt.xticks(rotation=15, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "shot_chart.png"), dpi=150)
    plt.close()

    # Chart 2: Net Rating by lineup (short labels)
    plt.figure(figsize=(10, 5))
    labels = [f"Lineup {i+1}" for i in range(len(lineup_df))]
    colors = ["green" if v >= 0 else "red" for v in lineup_df["net_rtg"]]
    plt.barh(labels, lineup_df["net_rtg"], color=colors)
    plt.axvline(0, color="black", linewidth=1)
    plt.xlabel("Net Rating per 100 possessions")
    plt.title("Lineup Net Rating")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "lineup_chart.png"), dpi=150)
    plt.close()


def make_report(player_summary, zone_summary, lineup_df, mode, out_dir):
    best_player = player_summary.iloc[0]
    best_lineup = lineup_df.iloc[0]
    worst_lineup = lineup_df.iloc[-1]

    # Map lineup number to full name for the report
    lineup_rows = ""
    for i, r in lineup_df.iterrows():
        lineup_rows += f"<tr><td>Lineup {list(lineup_df.index).index(i)+1}</td><td>{r['minutes']:.1f}</td><td>{r['off_rtg']:.1f}</td><td>{r['def_rtg']:.1f}</td><td><b>{r['net_rtg']:.1f}</b></td></tr>\n"

    player_rows = ""
    for _, r in player_summary.iterrows():
        player_rows += f"<tr><td>{r['player_name']}</td><td>{int(r['shots'])}</td><td>{r['fg_pct']:.3f}</td><td>{r['actual_ppp']:.2f}</td><td>{r['expected_ppp']:.2f}</td><td>{r['added_per_shot']:+.3f}</td></tr>\n"

    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Basketball Analytics — Shot Quality + Lineups</title>
<style>body{{font-family:system-ui,Arial,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;line-height:1.5}} table{{border-collapse:collapse;width:100%}} th,td{{border:1px solid #ddd;padding:8px;text-align:left}} th{{background:#f2f2f2}} img{{max-width:100%}}</style>
</head><body>
<h1>Basketball Analytics Starter</h1>
<p><b>Mode:</b> {mode} &nbsp;|&nbsp; <b>Model:</b> Expected Points = league FG% by zone x shot value. Baseline only — defender distance and shot clock are next steps.</p>
<h2>What I found</h2>
<p>Best shooter by Shot Quality Added per shot: <b>{best_player['player_name']}</b> ({best_player['added_per_shot']:+.3f} per shot, {best_player['actual_ppp']:.2f} actual vs {best_player['expected_ppp']:.2f} expected PPP).</p>
<p>Best lineup: <b>{best_lineup['net_rtg']:.1f} per 100 possessions</b> ({best_lineup['minutes']:.1f} min). Worst: <b>{worst_lineup['net_rtg']:.1f}</b>. That gap is the coaching question — what is the best unit doing differently on defense and shot selection?</p>
<h2>Shot Quality by Player</h2>
<table><tr><th>Player</th><th>Shots</th><th>FG%</th><th>Actual PPP</th><th>Expected PPP</th><th>Added / Shot</th></tr>{player_rows}</table>
<h2>Lineups</h2>
<table><tr><th>Lineup</th><th>Minutes</th><th>Off Rtg</th><th>Def Rtg</th><th>Net Rtg</th></tr>{lineup_rows}</table>
<p><i>Lineup details (full 5-man units) are in lineup_net_rating.csv</i></p>
<h2>Charts</h2>
<img src="shot_chart.png"><img src="lineup_chart.png">
<p>Files: shot_quality.csv, shot_quality_summary.csv, lineup_net_rating.csv — reproducible from main.py</p>
</body></html>"""
    with open(os.path.join(out_dir, "report.html"), "w") as f:
        f.write(html)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="Try live NBA API")
    ap.add_argument("--player", default=None)
    ap.add_argument("--season", default="2024-25")
    args = ap.parse_args()

    os.makedirs("output", exist_ok=True)
    os.makedirs("data", exist_ok=True)

    mode = "SAMPLE (offline, deterministic)"
    shots = None
    if args.live:
        shots = fetch_shot_chart(player_name=args.player, season=args.season)
        if shots is not None:
            mode = f"LIVE — NBA API, season {args.season}" + (f", {args.player}" if args.player else ", Lakers")
    if shots is None:
        shots = make_shots(n=500, seed=42)

    shots = add_expected_points(shots)
    player_summary = summarize_by_player(shots)
    zone_summary = summarize_by_zone(shots)

    stints = make_stints(seed=7)
    lineup_df = lineup_net_rating(stints)

    # Save outputs
    shots.to_csv("output/shot_quality.csv", index=False)
    player_summary.to_csv("output/shot_quality_summary.csv", index=False)
    zone_summary.to_csv("output/shot_quality_by_zone.csv", index=False)
    lineup_df.to_csv("output/lineup_net_rating.csv", index=False)

    make_charts(zone_summary, lineup_df, "output")
    make_report(player_summary, zone_summary, lineup_df, mode, "output")

    print(f"Mode: {mode}")
    print(f"Shots: {len(shots)}, made: {int(shots['made'].sum())}, FG%: {shots['made'].mean():.3f}")
    print(f"Actual PPP: {shots['points'].sum()/len(shots):.3f}, Expected PPP: {shots['expected_points'].mean():.3f}")
    print("\nBy player (Added per shot):")
    print(player_summary[["player_name", "shots", "fg_pct", "actual_ppp", "expected_ppp", "added_per_shot"]].to_string(index=False))
    print("\nBy zone:")
    print(zone_summary.to_string(index=False))
    print("\nLineups (Net Rtg per 100):")
    print(lineup_df[["lineup", "minutes", "off_rtg", "def_rtg", "net_rtg"]].to_string(index=False))
    print("\nDone. See output/report.html, output/shot_chart.png, output/lineup_chart.png")


if __name__ == "__main__":
    main()
