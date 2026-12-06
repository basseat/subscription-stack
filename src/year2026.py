"""2026 so far: how interest and prices moved during the year, and where 2026's own titles stream.

Writes to data/processed/: interest_change_2026.csv, stack_cost_2026.csv
and, if data/processed_2026/ exists, compare_2026.csv.
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "data" / "processed"


def interest_change():
    ms = pd.read_csv(DATA / "justwatch_market_share_de_history.csv")
    wide = ms.pivot_table(index="service", columns="quarter", values="share_pct")
    first, last = wide.columns.min(), wide.columns.max()
    out = wide.assign(change_pp=wide[last] - wide[first].fillna(0)).reset_index()
    out = out.dropna(subset=[first]).sort_values("change_pp")
    out.to_csv(OUT / "interest_change_2026.csv", index=False)
    return out, first, last


def stack_cost():
    prices = pd.read_csv(DATA / "price_history_de_2026.csv").set_index("service")
    curve = pd.read_csv(OUT / "coverage_curve.csv")
    frontier = pd.read_csv(OUT / "budget_frontier.csv")
    a = curve[curve.segment == "all"].set_index("k")
    stacks = [(f"Best {k}", a.loc[k, "optimal_stack"], a.loc[k, "optimal_coverage"]) for k in (1, 2, 3)]
    top = frontier.iloc[-1]
    stacks.append(("All 10 big services", top.stack, top.coverage))
    rows = []
    for label, stack, cov in stacks:
        services = [x.strip() for x in stack.split(" + ") if x.strip()]
        jan = sum(prices.loc[s, "price_jan_2026"] for s in services)
        dec = sum(prices.loc[s, "price_dec_2026"] for s in services)
        rows.append({"stack": label, "services": ", ".join(services), "coverage_today": round(cov, 3),
                     "cost_jan_2026": round(jan, 2), "cost_dec_2026": round(dec, 2),
                     "change_eur": round(dec - jan, 2), "change_pct": round(100 * (dec - jan) / jan, 1)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "stack_cost_2026.csv", index=False)
    return out


def compare_2026():
    p26 = DATA / "processed_2026"
    if not (p26 / "summary.json").exists():
        return None
    rows = []
    for label, folder in (("Top 1,000 (all years)", OUT), ("2026 releases", p26)):
        s = json.loads((folder / "summary.json").read_text())
        rows.append({"set": label, "titles": s["titles"],
                     "subscription_or_free": s["share_watchable_on_any_subscription_or_free"],
                     "rent_buy_only": s["share_rent_buy_only"], "not_available": s["share_not_available"],
                     "free_only": s["coverage_free_only"], "best_single_service": s["best_single_service"],
                     "best_1": s["coverage_by_k_optimal"]["1"], "best_3": s["coverage_by_k_optimal"]["3"]})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "compare_2026.csv", index=False)
    return out


if __name__ == "__main__":
    ic, first, last = interest_change()
    print(f"interest change {first} -> {last}\n", ic.to_string(index=False))
    print(stack_cost().to_string(index=False))
    c = compare_2026()
    print(c.to_string(index=False) if c is not None else "no 2026 dataset yet")
