"""Turn the raw snapshot into the tables behind the write-up and the dashboard."""
import json
from pathlib import Path
import pandas as pd
from services import normalise
from coverage import title_sets, greedy_curve, best_k, cheapest_stack, exclusivity, best_within_budget

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, DATA = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "data"
WATCHABLE = ("flatrate", "ads", "free")
FREE_LABEL = "Free services (no subscription)"
FREE = (FREE_LABEL,)


def load(raw=RAW):
    titles = pd.read_csv(raw / "titles.csv")
    avail = pd.read_csv(raw / "availability.csv")
    avail["service"] = avail.provider_name.map(normalise)
    # TMDB "ads" = free with ads (Pluto TV, Joyn Free, Freevee); paid ad tiers are listed as flatrate
    avail.loc[avail.monetization.isin(["free", "ads"]), "service"] = FREE_LABEL
    return titles, avail


def curve(titles, avail, label, k_max=6):
    sets, w = title_sets(titles, avail, WATCHABLE)
    g = greedy_curve(sets, w, k_max, FREE)
    opt = [best_k(sets, w, k, FREE) for k in g.k]
    g["optimal_stack"] = [" + ".join(c) for c, _ in opt]
    g["optimal_coverage"] = [c for _, c in opt]
    g["segment"] = label
    return g


def main(dataset=""):
    """dataset "" = the top 1,000; "2026" = titles first released in 2026 (data/raw_2026 -> data/processed_2026)."""
    suffix = f"_{dataset}" if dataset else ""
    raw, OUT = RAW.parent / f"raw{suffix}", RAW.parent / f"processed{suffix}"
    OUT.mkdir(parents=True, exist_ok=True)
    titles, avail = load(raw)
    snap = json.loads((raw / "snapshot.json").read_text())
    unmapped = sorted(avail.loc[avail.service.str.startswith("Other: ") & (avail.monetization == "flatrate"), "provider_name"].str.strip().unique())

    segments = {"all": titles, "movies": titles[titles.media_type == "movie"], "series": titles[titles.media_type == "tv"]}
    curves = pd.concat([curve(t, avail, k) for k, t in segments.items()], ignore_index=True)
    curves.to_csv(OUT / "coverage_curve.csv", index=False)

    pop = titles.assign(weight=titles.popularity)
    curve(pop, avail, "all, popularity-weighted").to_csv(OUT / "coverage_curve_weighted.csv", index=False)

    sets, w = title_sets(titles, avail, WATCHABLE)
    ex = exclusivity(sets)
    ex["coverage"] = ex.titles / len(w)
    ex.to_csv(OUT / "exclusivity.csv", index=False)

    keys = titles.media_type + ":" + titles.tmdb_id.astype(str)
    a = avail.assign(key=avail.media_type + ":" + avail.tmdb_id.astype(str))
    watchable = set(a.loc[a.monetization.isin(WATCHABLE), "key"])
    buyable = set(a.loc[a.monetization.isin(["rent", "buy"]), "key"])
    t = titles.assign(key=keys)
    t["status"] = ["subscription/free" if k in watchable else "rent/buy only" if k in buyable else "not available" for k in t.key]
    dead = t[t.status != "subscription/free"].sort_values("popularity_rank")
    dead[["media_type", "title", "original_title", "release_date", "popularity_rank", "status"]].to_csv(OUT / "dead_ends.csv", index=False)

    share = pd.read_csv(DATA / "justwatch_market_share_de_q3_2026.csv")
    # comparable to JustWatch's SVOD shares: paid services only, smaller ones pooled as "Other"
    cat = ex[~ex.service.isin(FREE)][["service", "titles", "coverage"]].copy()
    named = set(share.service) - {"Other"}
    cat.loc[~cat.service.isin(named), "service"] = "Other"
    cat = cat.groupby("service", as_index=False).agg(titles=("titles", "sum"), coverage=("coverage", "max"))
    cat.loc[cat.service == "Other", "coverage"] = None
    cat["catalogue_share_pct"] = 100 * cat.titles / cat.titles.sum()
    sv = share.merge(cat, on="service", how="left")
    sv["interest_minus_catalogue_pp"] = sv.share_pct - sv.catalogue_share_pct
    sv.to_csv(OUT / "share_vs_catalogue.csv", index=False)

    prices = pd.read_csv(DATA / "prices_de.csv")
    stacks = []
    if len(prices):
        price = dict(zip(prices.service, prices.monthly_eur))
        price.update({s: 0.0 for s in sets if s in FREE})
        frontier, last = [], None
        for budget in range(0, 91):
            chosen, cost, cov = best_within_budget(sets, w, price, budget, FREE)
            if last is None or cov > last + 1e-9:
                frontier.append({"budget_eur": budget, "stack": " + ".join(chosen), "monthly_eur": cost, "coverage": round(cov, 4)})
                last = cov
        pd.DataFrame(frontier).to_csv(OUT / "budget_frontier.csv", index=False)
        stacks = frontier

    all_curve = curves[curves.segment == "all"].set_index("k")
    summary = {
        **snap,
        "titles": len(titles),
        "share_watchable_on_any_subscription_or_free": round(len(watchable & set(keys)) / len(keys), 3),
        "share_rent_buy_only": round((t.status == "rent/buy only").mean(), 3),
        "share_not_available": round((t.status == "not available").mean(), 3),
        "coverage_free_only": round(greedy_curve(sets, w, 1, FREE).coverage[0] - greedy_curve(sets, w, 1, FREE).gain[0], 3),
        "best_single_service": all_curve.loc[1, "optimal_stack"],
        "coverage_by_k_optimal": {int(k): round(v, 3) for k, v in all_curve.optimal_coverage.items()},
        "budget_frontier": stacks,
        "unmapped_providers": unmapped,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "")
