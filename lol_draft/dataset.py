"""Download every pro game's draft (picks, bans, roles, winner, patch) from Leaguepedia's Cargo API.

Usage:  lol-crawl <year> data/raw/drafts_<year>.csv

No API key needed. Leaguepedia rate-limits anonymous queries (we hit it a few times
for a full year), so the script backs off and retries. A full year is ~12,500 games
and takes ~5-10 minutes.
Team1 = blue side, Team2 = red side. TeamXPick1..5 / TeamXBan1..5 are in draft order.
"""
import sys, time, requests, pandas as pd

# Leaguepedia MediaWiki API. Cargo is the SQL-like query layer on top of it.
API = "https://lol.fandom.com/api.php"
FIELDS = ["PB.GameId", "SG.Tournament", "SG.Patch", "SG.DateTime_UTC", "SG.Gamelength_Number",
          "SG.Team1", "SG.Team2", "PB.Winner"]
for t in (1, 2):
    for i in range(1, 6):
        FIELDS += [f"PB.Team{t}Ban{i}", f"PB.Team{t}Pick{i}", f"PB.Team{t}Role{i}"]

def crawl(year):
    rows, offset = [], 0
    while True:
        # Build query parameters.
        params = dict(action="cargoquery", format="json", limit=500, offset=offset,
                      tables="PicksAndBansS7=PB,ScoreboardGames=SG", join_on="PB.GameId=SG.GameId",
                      fields=",".join(FIELDS), order_by="SG.DateTime_UTC",
                      where=f"SG.DateTime_UTC >= '{year}-01-01' AND SG.DateTime_UTC < '{int(year)+1}-01-01'")
        for attempt in range(8):
            # Send the GET request
            j = requests.get(API, params=params, headers={"User-Agent": "course-project-draft-crawler"}).json()
            if "cargoquery" in j:
                break
            time.sleep(10 * (attempt + 1))  # rate limited: back off
        else:
            raise RuntimeError(f"gave up at offset {offset}: {j}")
        batch = [x["title"] for x in j["cargoquery"]]
        rows += batch
        print(f"{len(rows)} games", end="\r")
        if len(batch) < 500:
            return pd.DataFrame(rows)
        offset += 500
        time.sleep(2)

def main():
    from pathlib import Path
    year, out = sys.argv[1], sys.argv[2]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    
    # drop useless helper columns returned by cargoquery. 
    df = crawl(year).pipe(lambda d: d[[c for c in d.columns if not c.endswith("__precision")]])
    df.to_csv(out, index=False)
    print(f"\nsaved {len(df)} games to {out}")
