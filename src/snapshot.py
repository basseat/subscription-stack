"""Archive this week's results so the project builds a real history over time.

Run after analyse.py (and `analyse.py <year>` for the current year's releases). Writes only to data/history/:
  weekly_metrics.csv    one row per snapshot and title set: headline numbers
  service_titles.csv    one row per snapshot, title set and service: popular titles carried, exclusives
  <date>/               copies of this week's result tables (current-year releases in <date>/releases_<year>/)
  <date>/gap_changes.csv  titles that joined or left the "no subscription" list since the last snapshot
  LATEST.md             the newest numbers in plain words, compared with the first snapshot

The README and the charts in figures/ stay tied to the dated snapshot they describe.
"""
import json, shutil
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, H = ROOT / "data", ROOT / "data" / "history"
KEEP = ["summary.json", "coverage_curve.csv", "budget_frontier.csv", "exclusivity.csv", "dead_ends.csv"]
LABELS = {"top_1000": "Top 1,000 popular titles (all years)"}


def sets():
    """(set name, processed folder) for the top 1,000 and any current-year release sets."""
    out = [("top_1000", DATA / "processed")]
    for p in sorted(DATA.glob("processed_*")):
        if (p / "summary.json").exists():
            out.append((f"releases_{p.name.split('_', 1)[1]}", p))
    return out


def upsert(path, df, keys):
    if path.exists():
        old = pd.read_csv(path)
        if "set" not in old.columns:
            old.insert(1, "set", "top_1000")
        mask = pd.Series(True, index=old.index)
        for k in keys:
            mask &= old[k].isin(df[k].unique())
        df = pd.concat([old[~mask], df], ignore_index=True)
    df.sort_values(list(df.columns[:3])).to_csv(path, index=False)


def metrics(date, name, folder):
    s = json.loads((folder / "summary.json").read_text())
    curve = pd.read_csv(folder / "coverage_curve.csv").query("segment == 'all'").set_index("k")
    return {"date": date, "set": name, "titles": s["titles"],
            "subscription_or_free": s["share_watchable_on_any_subscription_or_free"],
            "rent_buy_only": s["share_rent_buy_only"], "not_available": s["share_not_available"],
            "free_only": s["coverage_free_only"], "best_1": curve.loc[1, "optimal_coverage"],
            "best_2": curve.loc[2, "optimal_coverage"], "best_3": curve.loc[3, "optimal_coverage"],
            "best_3_stack": curve.loc[3, "optimal_stack"], "gap_titles": len(pd.read_csv(folder / "dead_ends.csv"))}


def latest_md(m):
    pct = lambda v: f"{v:.0%}"
    lines = ["# Latest weekly numbers", "",
             "Updated automatically every Monday. The README describes the snapshot of 6 December 2026; "
             "this page shows how things have moved since.", ""]
    order = ["top_1000"] + sorted(n for n in m.set.unique() if n != "top_1000")
    for name in order:
        g = m[m.set == name].sort_values("date")
        first, last = g.iloc[0], g.iloc[-1]
        lines += [f"## {LABELS.get(name, 'Popular titles released in ' + name.split('_')[-1])}", "",
                  f"| | {first.date} | {last.date} |", "|---|---|---|",
                  f"| On a subscription or free service | {pct(first.subscription_or_free)} | {pct(last.subscription_or_free)} |",
                  f"| Rent or buy only | {pct(first.rent_buy_only)} | {pct(last.rent_buy_only)} |",
                  f"| Not available at all | {pct(first.not_available)} | {pct(last.not_available)} |",
                  f"| Best single service | {pct(first.best_1)} | {pct(last.best_1)} |",
                  f"| Best three services | {pct(first.best_3)} | {pct(last.best_3)} |",
                  f"| Best three are | {first.best_3_stack} | {last.best_3_stack} |",
                  f"| Popular titles with no subscription option | {first.gap_titles} | {last.gap_titles} |", ""]
    return "\n".join(lines)


def main():
    date = json.loads((DATA / "processed" / "summary.json").read_text())["snapshot_date"]
    H.mkdir(parents=True, exist_ok=True)
    previous = sorted(d.name for d in H.iterdir() if d.is_dir() and d.name < date)
    rows, svc = [], []
    for name, folder in sets():
        dest = H / date if name == "top_1000" else H / date / name
        dest.mkdir(parents=True, exist_ok=True)
        for f in KEEP:
            shutil.copy(folder / f, dest / f)
        rows.append(metrics(date, name, folder))
        ex = pd.read_csv(folder / "exclusivity.csv")[["service", "titles", "exclusive"]]
        svc.append(ex.assign(date=date, set=name)[["date", "set", "service", "titles", "exclusive"]])
    upsert(H / "weekly_metrics.csv", pd.DataFrame(rows), ["date", "set"])
    upsert(H / "service_titles.csv", pd.concat(svc), ["date", "set"])

    if previous:
        gaps, before = pd.read_csv(H / date / "dead_ends.csv"), pd.read_csv(H / previous[-1] / "dead_ends.csv")
        key = lambda d: d.media_type + ":" + d.title
        joined = gaps[~key(gaps).isin(key(before))].assign(change="new gap")
        left = before[~key(before).isin(key(gaps))].assign(change="no longer a gap")
        pd.concat([joined, left])[["change", "media_type", "title", "popularity_rank", "status"]].to_csv(
            H / date / "gap_changes.csv", index=False)
        print(f"{len(joined)} new gaps, {len(left)} closed since {previous[-1]}")

    (H / "LATEST.md").write_text(latest_md(pd.read_csv(H / "weekly_metrics.csv")))
    print(f"snapshot {date} archived to {H / date}")


if __name__ == "__main__":
    main()
