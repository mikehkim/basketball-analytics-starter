# Basketball Analytics Starter — Shot Quality + Lineup Net Rating

Built for Micheal Kim — a .NET / SQL dev moving into sports analytics.
This is a portfolio project hiring managers actually read: real NBA data,
a clear question, a reproducible model, and charts a coach or GM can understand
in 30 seconds.

## What it answers

1. **Shot Quality:** Is a player / team taking good shots?
   Expected Points per shot = league FG% for that zone x points (2 or 3).
   Shot Quality Added = Actual Points - Expected Points.

2. **Lineup Net Rating:** Which 5-man units win their minutes?
   Net Rating = (Points For - Points Against) per 100 possessions.

## The stack — why this fits you

- **Python + pandas** — the language NBA / MLB teams list first, after SQL.
  You already have the SQL brain, this is just pandas as SQL in Python.
- **nba_api** — free, no key, pulls the same play-by-play / shot data teams use.
- **SQLite / CSV** — start with CSVs, the SQL logic transfers 1:1 to SQL Server.
- **matplotlib** — simple, honest charts. No fancy dashboard needed for a portfolio.

If you want a .NET version later, the logic is identical: ShotQuality.cs =
zone lookup + expected points, Lineup.cs = group by 5-man unit.

## Quick start — 10 minutes

```bash
cd basketball-analytics-starter
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 main.py
```

That runs in **sample mode** first (no internet needed) so you see output
immediately. Then it tries the live NBA API.

Output:
- `output/shot_quality.csv` — every shot, zone, expected points
- `output/shot_quality_summary.csv` — by player / zone
- `output/lineup_net_rating.csv` — by 5-man unit
- `output/shot_chart.png` — Expected vs Actual by zone
- `output/lineup_chart.png` — Net Rating by lineup
- `output/report.html` — one-page report you can link on GitHub / resume

## Live data mode

```bash
python3 main.py --live --team Lakers --season 2024-25
python3 main.py --live --player "LeBron James" --season 2024-25
```

Live mode uses `nba_api.stats.endpoints.ShotChartDetail`.
It is rate-limited, so it sleeps 1 sec between calls and caches to `data/`.
If the API fails, it falls back to sample data and tells you.

## Project map

```
main.py                     # run this
requirements.txt
src/
  fetch_nba.py              # nba_api wrapper + cache
  shot_quality.py           # zone logic + expected points model
  lineup.py                 # stint parsing + net rating per 100 poss
  make_sample_data.py       # deterministic sample data so it runs offline
data/                       # cached API pulls (gitignored if large)
output/                     # CSVs, PNGs, report.html — your portfolio artifacts
```

## The model — keep it honest

League FG% used for Expected Points (2023-25 league averages, rounded):

| Zone | FG% | Points | Expected |
|---|---|---|---|
| Restricted Area | 0.65 | 2 | 1.30 |
| Paint (non-RA) | 0.42 | 2 | 0.84 |
| Mid-Range | 0.41 | 2 | 0.82 |
| Corner 3 | 0.39 | 3 | 1.17 |
| Above Break 3 | 0.355 | 3 | 1.07 |

This is a *baseline* model, not a claim you solved basketball.
In interviews, say exactly that: "I started with zone baselines, next step
is defender distance + shot clock from tracking data."

That honesty is what separates a good portfolio from hype.

## What to add next (in order)

1. **Defender distance:** join ShotChartDetail `CLOSE_DEF_DIST` — open 3s are worth more.
2. **Shot clock:** late-clock shots are worse, even from good zones.
3. **Player tracking:** Second Spectrum / NBA tracking data if you get access.
4. **A second team:** run the same script for Clippers vs Lakers, compare.
5. **Write it up:** 300 words on GitHub README — what you found, what you would
   tell a coach, what the model gets wrong.

## For your resume / LinkedIn

> Built a basketball shot-quality and lineup model in Python (pandas, nba_api)
> using NBA play-by-play and shot data. Calculated Expected Points by shot
> zone and Net Rating per 100 possessions by 5-man unit. Published reproducible
> charts and a one-page report.

Link the GitHub repo, not just the report.

## Troubleshooting

- `nba_api` timeout: run `python3 main.py` without `--live`, sample mode works.
- `pip install` fails on `nba_api`: upgrade pip, `pip install --upgrade pip`.
- Charts look empty: check `output/` — sample data has 500 shots, 12 lineups.
