"""Archive this week's results so the project builds a real history over time.

Run after analyse.py. Writes:
  data/history/weekly_metrics.csv   one row per snapshot: headline numbers
  data/history/service_titles.csv   one row per snapshot and service: popular titles carried, exclusives
  data/history/<date>/              copies of this week's result tables
  data/history/<date>/gap_changes.csv  titles that joined or left the "no subscription" list since the last snapshot
"""
import json, shutil
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P, H = ROOT / "data" / "processed", ROOT / "data" / "history"
KEEP = ["summary.json", "coverage_curve.csv", "budget_frontier.csv", "exclusivity.csv", "dead_ends.csv"]


def upsert(path, df, date):
    if path.exists():
        old = pd.read_csv(path)
        df = pd.concat([old[old.date != date], df], ignore_index=True)
    df.sort_values(list(df.columns[:2])).to_csv(path, index=False)


def main():
    s = json.loads((P / "summary.json").read_text())
    date = s["snapshot_date"]
    H.mkdir(parents=True, exist_ok=True)
    previous = sorted(d.name for d in H.iterdir() if d.is_dir() and d.name < date)
    folder = H / date
    folder.mkdir(exist_ok=True)
    for f in KEEP:
        shutil.copy(P / f, folder / f)

    curve = pd.read_csv(P / "coverage_curve.csv").query("segment == 'all'").set_index("k")
    gaps = pd.read_csv(P / "dead_ends.csv")
    upsert(H / "weekly_metrics.csv", pd.DataFrame([{
        "date": date, "titles": s["titles"],
        "subscription_or_free": s["share_watchable_on_any_subscription_or_free"],
        "rent_buy_only": s["share_rent_buy_only"], "not_available": s["share_not_available"],
        "free_only": s["coverage_free_only"], "best_1": curve.loc[1, "optimal_coverage"],
        "best_2": curve.loc[2, "optimal_coverage"], "best_3": curve.loc[3, "optimal_coverage"],
        "best_3_stack": curve.loc[3, "optimal_stack"], "gap_titles": len(gaps)}]), date)

    ex = pd.read_csv(P / "exclusivity.csv")[["service", "titles", "exclusive"]]
    upsert(H / "service_titles.csv", ex.assign(date=date)[["date", "service", "titles", "exclusive"]], date)

    if previous:
        before = pd.read_csv(H / previous[-1] / "dead_ends.csv")
        key = lambda d: d.media_type + ":" + d.title
        joined = gaps[~key(gaps).isin(key(before))].assign(change="new gap")
        left = before[~key(before).isin(key(gaps))].assign(change="no longer a gap")
        pd.concat([joined, left])[["change", "media_type", "title", "popularity_rank", "status"]].to_csv(
            folder / "gap_changes.csv", index=False)
        print(f"{len(joined)} new gaps, {len(left)} closed since {previous[-1]}")
    print(f"snapshot {date} archived to {folder}")


if __name__ == "__main__":
    main()
