"""Phase 1 cleaning: flag invalid games, rebuild series, check Fearless consistency.

Usage:  lol-clean <year>
Reads   data/raw/drafts_<year>.csv  (lol-crawl)  and  data/raw/meta_<year>.csv  (lol-meta)
Writes  data/interim/games_<year>.csv            one row per game, ALL games kept, with flags
        data/interim/counts_<year>_tournament.csv games / series / game-1 counts per tournament

Nothing is dropped here. Each problem becomes a column, so the choice of what to drop
stays an explicit decision made later (and is easy to revisit).
"""
import sys
from pathlib import Path

import pandas as pd

PICKS = [f"Team{t}Pick{i}" for t in (1, 2) for i in range(1, 6)]
ROLES = [f"Team{t}Role{i}" for t in (1, 2) for i in range(1, 6)]
BANS = [f"Team{t}Ban{i}" for t in (1, 2) for i in range(1, 6)]

# A remake is a game restarted in the first minutes; it carries no real outcome.
REMAKE_MAX_MINUTES = 5

# Tier 1 leagues as Leaguepedia names them in Tournaments.League (checked against the data).
TIER1_LEAGUES = {
    "LoL Champions Korea": "LCK",
    "Tencent LoL Pro League": "LPL",
    "LoL EMEA Championship": "LEC",
    "League of Legends Championship Series": "LCS",
    "Circuit Brazilian League of Legends": "CBLOL",
    "League of Legends Championship Pacific": "LCP",
}


def load(year):
    # Patch must be read as text: as a float, "26.10" becomes 26.1 and collides with "26.1".
    drafts = pd.read_csv(f"data/raw/drafts_{year}.csv", dtype={"Patch": str})
    meta = pd.read_csv(f"data/raw/meta_{year}.csv", dtype=str)
    # validate="1:1" makes pandas raise if a GameId appears twice on either side,
    # instead of silently duplicating rows.
    df = drafts.merge(meta, on="GameId", how="left", validate="1:1", indicator="in_meta")
    df["in_meta"] = df["in_meta"] == "both"
    df["DateTime UTC"] = pd.to_datetime(df["DateTime UTC"])
    return df


def flag_invalid_games(df):
    """One boolean column per reason, plus a readable summary column."""
    reasons = pd.DataFrame(index=df.index)
    reasons["missing_winner"] = df["Winner"].isna()
    reasons["bad_winner"] = df["Winner"].notna() & ~df["Winner"].isin([1, 2])
    reasons["missing_pick"] = df[PICKS].isna().any(axis=1)
    reasons["missing_role"] = df[ROLES].isna().any(axis=1)
    reasons["missing_patch"] = df["Patch"].isna()
    reasons["remake"] = df["Gamelength Number"] < REMAKE_MAX_MINUTES
    # The same champion twice in one game is impossible in a real draft: a data error.
    picks = df[PICKS]
    reasons["dup_pick_in_game"] = picks.nunique(axis=1) < picks.notna().sum(axis=1)

    df["invalid_reason"] = reasons.apply(lambda r: ";".join(r.index[r]), axis=1)
    df["is_valid_game"] = df["invalid_reason"] == ""
    # Missing bans do not invalidate a game (a team may skip a ban), but keep track of them.
    df["n_missing_bans"] = df[BANS].isna().sum(axis=1)
    return df, reasons


def add_series_columns(df):
    """series_id, game_number, best_of.

    GameId always ends in _<match>_<game>, so the series id is the GameId without its
    last token. We cross-check it with Leaguepedia's own MatchId / N_GameInMatch.
    best_of comes from MatchSchedule: it is the announced format, known before game 1.
    Deriving it from the number of games played would leak the series outcome.
    """
    parts = df["GameId"].str.rsplit("_", n=1)
    df["series_id"] = parts.str[0]
    df["game_number"] = parts.str[1].astype(int)
    df["series_id_matches_metadata"] = df["series_id"] == df["MatchId"]
    df["game_number_matches_metadata"] = df["game_number"].astype(str) == df["N_GameInMatch"]
    df["best_of"] = pd.to_numeric(df["BestOf"], errors="coerce").astype("Int64")
    return df


def check_series(df):
    """Series-level consistency, computed once per series then broadcast to its games."""
    def one(s):
        s = s.sort_values("game_number")
        teams = s.apply(lambda r: frozenset([r["Team1"], r["Team2"]]), axis=1)
        nums = s["game_number"].tolist()
        # Fearless test: a champion picked in two different games of the same series.
        picked = s[PICKS].stack()
        banned = s[BANS].stack()
        return pd.Series({
            "series_n_games_in_data": len(s),
            "series_same_teams": teams.nunique() == 1,
            "series_no_gap": nums == list(range(1, len(nums) + 1)),
            "series_chronological": s["DateTime UTC"].is_monotonic_increasing,
            "series_repeated_picks": int(picked.duplicated().sum()),
            # Bans may repeat across games under Fearless (only picks are locked): just measure it.
            "series_repeated_bans": int(banned.duplicated().sum()),
        })

    per_series = df.groupby("series_id")[["Team1", "Team2", "game_number", "DateTime UTC"] + PICKS + BANS] \
                   .apply(one)
    return df.merge(per_series, left_on="series_id", right_index=True, how="left"), per_series


def flag_fearless_context(df):
    """fearless_context_ok: every earlier game of the series is present and valid.

    The set of champions still available in game N depends on ALL picks of games 1..N-1.
    If one of them is missing or invalid, game N's Fearless context is wrong even when
    game N itself is clean. So this flag is cumulative within a series.
    """
    df = df.sort_values(["series_id", "game_number"])
    series_ok = df["series_same_teams"] & df["series_chronological"]
    # cummin over booleans = "all previous rows (and this one) were True".
    prev_valid = df.groupby("series_id")["is_valid_game"].transform(
        lambda v: v.shift(fill_value=True).cummin())
    # game_number counts from 1, so game N needs N-1 earlier games in the data.
    earlier_present = df.groupby("series_id").cumcount() == df["game_number"] - 1
    df["fearless_context_ok"] = series_ok & prev_valid & earlier_present
    return df.sort_index()


def add_population_group(df):
    """Candidate population group. Nothing is filtered: this is only a label to count with."""
    name = df["Tournament"].fillna("")
    league = df["League"].fillna("")
    group = pd.Series("other", index=df.index)
    group[league.isin(TIER1_LEAGUES)] = "tier1:" + league.map(TIER1_LEAGUES)
    # A regional Worlds qualifier (e.g. "LPL 2026 Regional Finals") is filed under the
    # "World Championship" league, but it is played by the tier 1 league's teams.
    # The regex needs the year right after the acronym, so "LCK CL 2026" (tier 2) is not caught.
    acronym = name.str.extract(r"^(LCK|LPL|LEC|LCS|CBLOL|LCP) \d{4}", expand=False)
    qualifier = acronym.notna() & (league == "World Championship")
    group[qualifier] = "tier1:" + acronym[qualifier]
    # Leaguepedia labels some events by name only; match on the tournament name for these.
    group[name.str.startswith("First Stand")] = "First Stand"
    group[name.str.startswith("MSI")] = "MSI"
    group[name.str.startswith("Worlds")] = "Worlds"
    # The EWC online qualifiers are a different competition from the main event.
    group[name.str.startswith("Esports World Cup") & ~name.str.contains("Qualifier")] = "EWC"
    group[name.str.startswith("Demacia Cup")] = "Demacia Cup"
    df["population_group"] = group
    return df


def counts_by_tournament(df):
    g1 = (df["game_number"] == 1) & df["best_of"].isin([3, 5])
    out = df.assign(g1_bo3_bo5=g1, g1_bo3_bo5_valid=g1 & df["is_valid_game"]) \
        .groupby(["population_group", "League", "TournamentLevel", "Tournament"], dropna=False) \
        .agg(games=("GameId", "size"), series=("series_id", "nunique"),
             g1_bo3_bo5=("g1_bo3_bo5", "sum"), g1_bo3_bo5_valid=("g1_bo3_bo5_valid", "sum"),
             first_game=("DateTime UTC", "min"), patches=("Patch", lambda p: ",".join(sorted(p.dropna().unique()))))
    return out.reset_index().sort_values(["population_group", "games"], ascending=[True, False])


def summarize(df, reasons, per_series):
    print(f"games: {len(df)}   series: {df['series_id'].nunique()}")
    print(f"missing from metadata: {(~df['in_meta']).sum()}")
    print("\ninvalid games by reason (a game can have several):")
    print(reasons.sum().to_string())
    print(f"invalid games in total: {(~df['is_valid_game']).sum()}")
    print(f"\nseries id == Leaguepedia MatchId: {df['series_id_matches_metadata'].mean():.1%}"
          f"   game number == N_GameInMatch: {df['game_number_matches_metadata'].mean():.1%}")
    print("\nbest_of:", df["best_of"].value_counts(dropna=False).to_dict())
    print("\nseries checks (number of series failing):")
    print(f"  teams change within series: {(~per_series['series_same_teams']).sum()}")
    print(f"  gap in game numbers:        {(~per_series['series_no_gap']).sum()}")
    print(f"  not chronological:          {(~per_series['series_chronological']).sum()}")
    print(f"  series with a repeated pick (Fearless violated): {(per_series['series_repeated_picks'] > 0).sum()}")
    print(f"  series with a repeated ban:  {(per_series['series_repeated_bans'] > 0).sum()}")
    print(f"\ngames with a broken Fearless context: {(~df['fearless_context_ok']).sum()}")

    g = df[df["is_valid_game"]]
    print("\nVALID games per population group and game number (Bo3/Bo5 only):")
    sub = g[g["best_of"].isin([3, 5])]
    print(pd.crosstab([sub["population_group"]], [sub["best_of"], sub["game_number"]], margins=True).to_string())


def main():
    year = sys.argv[1]
    df = load(year)
    df, reasons = flag_invalid_games(df)
    df = add_series_columns(df)
    df, per_series = check_series(df)
    df = flag_fearless_context(df)
    df = add_population_group(df)

    Path("data/interim").mkdir(parents=True, exist_ok=True)
    df.to_csv(f"data/interim/games_{year}.csv", index=False)
    counts_by_tournament(df).to_csv(f"data/interim/counts_{year}_tournament.csv", index=False)
    summarize(df, reasons, per_series)


if __name__ == "__main__":
    main()
