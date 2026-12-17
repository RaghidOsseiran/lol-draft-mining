"""Download per-game series and tournament metadata from Leaguepedia's Cargo API.

Usage:  lol-meta <year> data/raw/meta_<year>.csv

Why a separate file: drafts_<year>.csv is raw crawler output and stays untouched.
This adds what the draft table lacks, keyed on the same GameId:
  - MatchId, N_GameInMatch, BestOf  (the series format is announced BEFORE the series,
    so BestOf is safe to use as a feature; the number of games actually played is not)
  - League, Region, TournamentLevel, IsQualifier, IsPlayoffs (to define the population)
Same date filter as the draft crawler, so the two files cover the same games.
"""
import sys, time, requests, pandas as pd

API = "https://lol.fandom.com/api.php"
FIELDS = ["SG.GameId", "MSG.MatchId", "MSG.N_GameInMatch", "MS.BestOf", "SG.OverviewPage",
          "T.League", "T.Region", "T.TournamentLevel", "T.IsQualifier", "T.IsPlayoffs", "T.IsOfficial"]


def crawl(year):
    rows, offset = [], 0
    while True:
        # Cargo joins are LEFT joins: a game without schedule info still comes back, with blanks.
        params = dict(action="cargoquery", format="json", limit=500, offset=offset,
                      tables="ScoreboardGames=SG,MatchScheduleGame=MSG,MatchSchedule=MS,Tournaments=T",
                      join_on="SG.GameId=MSG.GameId,MSG.MatchId=MS.MatchId,SG.OverviewPage=T.OverviewPage",
                      fields=",".join(FIELDS), order_by="SG.DateTime_UTC,SG.GameId",
                      where=f"SG.DateTime_UTC >= '{year}-01-01' AND SG.DateTime_UTC < '{int(year)+1}-01-01'")
        for attempt in range(8):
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
    df = crawl(year)
    # Cargo renames "N_GameInMatch" to "N GameInMatch"; use snake-ish names without spaces.
    df.columns = [c.replace(" ", "_") for c in df.columns]
    df.to_csv(out, index=False)
    print(f"\nsaved {len(df)} rows to {out}")


if __name__ == "__main__":
    main()
