"""Static charts for the write-up. Run after analyse.py; writes PNGs to figures/.

Wording is kept consistent on purpose: "popular titles" = the 1,000 titles in the snapshot,
"share you can watch" = share of those titles on a subscription or free service.
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
P, FIG = ROOT / "data" / "processed", ROOT / "figures"
BLUE, ORANGE, AQUA, GRAY, LIGHT = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#cce3fd"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SOURCE = "Source: JustWatch streaming data for Germany (via TMDB), {date}. Popular titles = top 500 films + top 500 series."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def _finish(fig, ax, title, subtitle, date, name, foot=0.62, source=None):
    h, box = fig.get_figheight(), ax.get_position()
    x = 0.02
    fig.text(x, box.y1 + 0.52 / h, title, fontsize=13, weight="bold", ha="left")
    fig.text(x, box.y1 + 0.22 / h, subtitle, fontsize=9.5, color=INK2, ha="left")
    fig.text(x, box.y0 - foot / h, source or SOURCE.format(date=date), fontsize=7.5, color=INK2, ha="left")
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{name}.png", facecolor="white")
    return fig


def _row(fr, eur):
    return fr.loc[(fr.monthly_eur - eur).abs().idxmin()]


def what_money_buys(fr, s):
    """The headline chart: five budgets, one bar each."""
    picks = [(0, "Free services only"), (6.99, "Disney+"), (12.98, "Disney+ and HBO Max"),
             (19.97, "Disney+, HBO Max and Netflix"), (fr.monthly_eur.max(), "All 10 big services")]
    rows = [(_row(fr, e), label) for e, label in picks]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for i, (r, label) in enumerate(rows[::-1]):
        sweet = abs(r.monthly_eur - 19.97) < 0.01
        ax.barh(i, r.coverage, color=BLUE if sweet else LIGHT, height=0.62, edgecolor="white", linewidth=2)
        ax.text(r.coverage + 0.012, i, f"{r.coverage:.0%}", va="center", fontsize=11, weight="bold")
        if sweet:
            ax.text(r.coverage + 0.075, i, "best value", va="center", fontsize=9, color=BLUE)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{label}\n€{r.monthly_eur:.2f} a month" for r, label in rows[::-1]], fontsize=9.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xlabel("Share of popular titles you can watch")
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    return _finish(fig, ax, "€20 a month gets you 65% of popular titles. €81 gets you only 80%",
                   "What each monthly budget buys, using the best combination of services at that price",
                   s["snapshot_date"], "02_what_money_buys")


def availability_split(s):
    parts = [("You can stream it on a subscription or free", s["share_watchable_on_any_subscription_or_free"], BLUE),
             ("Rent or buy only", s["share_rent_buy_only"], ORANGE),
             ("Not available in Germany", s["share_not_available"], GRAY)]
    fig, ax = plt.subplots(figsize=(8, 2.0))
    left = 0
    for i, (label, v, c) in enumerate(parts):
        ax.barh(0, v, left=left, color=c, height=0.5, edgecolor="white", linewidth=2)
        if i == 0:
            ax.text(v / 2, 0, f"{label}: {v:.0%}", ha="center", va="center", color="white", fontsize=9.5, weight="bold")
        else:
            ax.plot([left + v / 2] * 2, [-0.27, -0.42 - 0.28 * (i - 1)], color=GRAY, linewidth=0.8)
            ax.text(left + v / 2 - 0.01, -0.47 - 0.28 * (i - 1), f"{label}: {v:.0%}", ha="right", va="center", fontsize=9)
        left += v
    ax.set_xlim(0, 1); ax.set_ylim(-1.05, 0.3); ax.axis("off")
    return _finish(fig, ax, "1 in 6 popular titles can't be streamed on any subscription",
                   "Where Germany's 1,000 most popular films and series can be watched today", s["snapshot_date"],
                   "01_availability_split", foot=0.15)


def budget_frontier(fr, s):
    """Detailed version for the notebook: every budget from €0 to €90."""
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = list(fr.monthly_eur) + [90]
    y = list(fr.coverage) + [fr.coverage.iloc[-1]]
    ax.step(x, y, where="post", color=BLUE, linewidth=2)
    for eur, note, dx, dy in [(0, "free services only", 8, 14), (12.98, "Disney+ and HBO Max", 8, -16),
                              (19.97, "+ Netflix", -8, 0), (fr.monthly_eur.max(), "all 10 big services", 0, 16)]:
        r = _row(fr, eur)
        ax.plot(r.monthly_eur, r.coverage, "o", color=BLUE, markersize=6, markeredgecolor="white", markeredgewidth=1.5)
        ax.annotate(f"€{r.monthly_eur:.2f}: {r.coverage:.0%}, {note}", (r.monthly_eur, r.coverage),
                    xytext=(dx, dy), textcoords="offset points", fontsize=8.5, color=INK,
                    ha="right" if dx <= 0 else "left", va="center")
    ax.set_xlim(-2, 90); ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xlabel("Monthly budget (€, cheapest plan per service)"); ax.set_ylabel("Share of popular titles you can watch")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    return _finish(fig, ax, "Every euro after the first €20 buys less and less",
                   "Best share of popular titles you can watch at every monthly budget from €0 to €90",
                   s["snapshot_date"], "06_budget_curve_detail")


def coverage_by_k(c, s):
    fig, ax = plt.subplots(figsize=(8, 4))
    for seg, col, lab in [("movies", BLUE, "Films"), ("all", AQUA, "All titles"), ("series", ORANGE, "Series")]:
        d = c[c.segment == seg]
        ax.plot(d.k, d.optimal_coverage, color=col, linewidth=2, marker="o", markersize=6,
                markeredgecolor="white", markeredgewidth=1.5, label=lab)
        ax.text(d.k.iloc[-1] + 0.12, d.optimal_coverage.iloc[-1], f"{lab} {d.optimal_coverage.iloc[-1]:.0%}",
                va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0.8, 7.0); ax.set_ylim(0, 1); ax.set_xticks(range(1, 7))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xlabel("Number of paid subscriptions (best combination for each number)")
    ax.set_ylabel("Share of popular titles you can watch")
    ax.grid(axis="y", color=GRID, linewidth=0.8); ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "Series are harder to collect than films",
                   "With the best six services you can watch 85% of popular films but only 70% of popular series",
                   s["snapshot_date"], "03_coverage_by_k")


def exclusivity(e, s):
    e = e[~e.service.str.startswith("Other") & (e.service != "Free services (no subscription)")].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(e.service, e.exclusive, color=BLUE, height=0.6, edgecolor="white", linewidth=2, label="Only on this service")
    ax.barh(e.service, e.titles - e.exclusive, left=e.exclusive, color=LIGHT, height=0.6, edgecolor="white",
            linewidth=2, label="Also on another service")
    for i, r in enumerate(e.itertuples()):
        ax.text(r.titles + 3, i, f"{r.titles} titles, {r.exclusive_share:.0%} only here", va="center", fontsize=8.5)
    ax.set_xlim(0, e.titles.max() * 1.45); ax.set_xlabel("Popular titles on the service")
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "Disney+ has the most popular titles, and most of them only Disney+ has",
                   "How many of the 1,000 popular titles each service carries, and how many you can't get elsewhere",
                   s["snapshot_date"], "04_exclusivity")


def interest_vs_catalogue(sv, s):
    sv = sv[sv.service != "Other"].dropna(subset=["catalogue_share_pct"]).sort_values("share_pct")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, r in enumerate(sv.itertuples()):
        ax.plot([r.catalogue_share_pct, r.share_pct], [i, i], color=GRID, linewidth=3, zorder=1)
    ax.scatter(sv.share_pct, range(len(sv)), s=60, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3,
               label="Share of JustWatch users' interest")
    ax.scatter(sv.catalogue_share_pct, range(len(sv)), s=60, color=ORANGE, edgecolor="white", linewidth=1.5, zorder=3,
               label="Share of popular titles it carries")
    ax.set_yticks(range(len(sv))); ax.set_yticklabels(sv.service); ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0)); ax.set_xlim(0, 27)
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "People follow the brand, not the size of the catalogue",
                   "Blue: where JustWatch users' interest goes (Q3 2026). Orange: share of popular titles each paid service carries",
                   s["snapshot_date"], "05_interest_vs_catalogue")


def interest_change_2026(ic, s):
    first, last = [c for c in ic.columns if c[:2] == "20"][0], [c for c in ic.columns if c[:2] == "20"][-1]
    ic = ic.sort_values("change_pp")
    fig, ax = plt.subplots(figsize=(8, 3.8))
    colors = [ORANGE if v < 0 else BLUE if v > 0 else GRAY for v in ic.change_pp]
    ax.barh(ic.service, ic.change_pp, color=colors, height=0.6, edgecolor="white", linewidth=2)
    ax.axvline(0, color=INK2, linewidth=0.8)
    for i, r in enumerate(ic.itertuples()):
        v, end = r.change_pp, ic.iloc[i][last]
        label = f"{v:+.0f} points  ({ic.iloc[i][first]:.0f}% to {end:.0f}%)" if v else f"no change ({end:.0f}%)"
        if r.service == "HBO Max":
            label = f"+{v:.0f} points  (launched Jan 2026, now {end:.0f}%)"
        ax.text(v + (0.12 if v >= 0 else -0.12), i, label, va="center", ha="left" if v >= 0 else "right", fontsize=8.5)
    ax.set_xlim(-5.5, 7.5); ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Change in share of JustWatch users' interest (percentage points)")
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    return _finish(fig, ax, "2026 so far: the big three lost ground, HBO Max and Apple TV gained",
                   f"Change in each service's share of JustWatch users' interest in Germany, end of 2025 to Q3 2026",
                   s["snapshot_date"], "07_interest_change_2026",
                   source="Source: JustWatch quarterly SVOD market-share reports for Germany (Q4 2025 to Q3 2026), as published in the press.")


def stack_cost_2026(sc, s):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    sc = sc.iloc[::-1].reset_index(drop=True)
    h = 0.36
    for i, r in sc.iterrows():
        ax.barh(i + h / 2, r.cost_jan_2026, height=h, color=LIGHT, edgecolor="white", linewidth=1.5)
        ax.barh(i - h / 2, r.cost_dec_2026, height=h, color=BLUE, edgecolor="white", linewidth=1.5)
        ax.text(r.cost_jan_2026 + 0.8, i + h / 2, f"€{r.cost_jan_2026:.2f} in January", va="center", fontsize=8.5, color=INK2)
        ax.text(r.cost_dec_2026 + 0.8, i - h / 2, f"€{r.cost_dec_2026:.2f} now" + (f"  (+€{r.change_eur:.2f})" if r.change_eur else "  (no change)"),
                va="center", fontsize=8.5, weight="bold")
    ax.set_yticks(range(len(sc)))
    names = {"Best 1": "Disney+", "Best 2": "Disney+ and HBO Max", "Best 3": "Disney+, HBO Max and Netflix"}
    ax.set_yticklabels([f"{names.get(r.stack, r.stack)}\n{r.coverage_today:.0%} of popular titles" for r in sc.itertuples()], fontsize=9)
    ax.tick_params(axis="y", length=0); ax.set_xlim(0, sc.cost_dec_2026.max() * 1.45)
    ax.set_xlabel("Monthly cost (€, cheapest plan per service)")
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    return _finish(fig, ax, "The best-value stack got €2 more expensive this year",
                   "Same services, January vs. December 2026 prices. Netflix's ad plan went from €4.99 to €6.99 in September",
                   s["snapshot_date"], "08_stack_cost_2026",
                   source="Prices: cheapest monthly plan per service in Germany, sources in data/price_history_de_2026.csv. HBO Max launched on 13 Jan 2026.")


def compare_2026_split(cmp, s):
    fig, ax = plt.subplots(figsize=(8, 2.4))
    cmp = cmp.iloc[::-1].reset_index(drop=True)
    for i, r in cmp.iterrows():
        left = 0
        for v, c, lab in [(r.subscription_or_free, BLUE, "on a subscription or free"),
                          (r.rent_buy_only, ORANGE, "rent or buy only"), (r.not_available, GRAY, "not available")]:
            ax.barh(i, v, left=left, color=c, height=0.55, edgecolor="white", linewidth=2, label=lab if i == 0 else None)
            if v >= 0.06:
                ax.text(left + v / 2, i, f"{v:.0%}", ha="center", va="center", color="white", fontsize=9, weight="bold")
            left += v
    ax.set_yticks(range(len(cmp))); ax.set_yticklabels([f"{r.set}\n({r.titles} titles)" for r in cmp.itertuples()], fontsize=9)
    ax.tick_params(axis="y", length=0); ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.25), fontsize=8.5)
    return _finish(fig, ax, "This year's titles are harder to stream than older ones",
                   "Where you can watch 2026's most popular releases, compared with the all-time top 1,000", s["snapshot_date"],
                   "09_compare_2026", foot=0.95, source="Source: JustWatch streaming data for Germany (via TMDB), {d}. 2026 releases = top 300 films (Jan to early Aug) + top 300 series first released in 2026.".format(d=s["snapshot_date"]))


def who_has_2026(e26, s):
    e = e26[~e26.service.str.startswith("Other") & (e26.service != "Free services (no subscription)")].head(8).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.barh(e.service, e.exclusive, color=BLUE, height=0.6, edgecolor="white", linewidth=2, label="Only on this service")
    ax.barh(e.service, e.titles - e.exclusive, left=e.exclusive, color=LIGHT, height=0.6, edgecolor="white",
            linewidth=2, label="Also on another service")
    for i, r in enumerate(e.itertuples()):
        ax.text(r.titles + 1.5, i, f"{r.titles} titles, {r.exclusive_share:.0%} only here", va="center", fontsize=8.5)
    ax.set_xlim(0, e.titles.max() * 1.5); ax.set_xlabel("2026 releases on the service"); ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "Almost every 2026 hit is exclusive to one service",
                   "How many of this year's 600 popular releases each service carries, and how many only it has",
                   s["snapshot_date"], "10_who_has_2026", source="Source: JustWatch streaming data for Germany (via TMDB), {d}. 2026 releases = top 300 films (Jan to early Aug) + top 300 series first released in 2026.".format(d=s["snapshot_date"]))


def main():
    s = json.loads((P / "summary.json").read_text())
    fr = pd.read_csv(P / "budget_frontier.csv")
    availability_split(s)
    what_money_buys(fr, s)
    coverage_by_k(pd.read_csv(P / "coverage_curve.csv"), s)
    exclusivity(pd.read_csv(P / "exclusivity.csv"), s)
    interest_vs_catalogue(pd.read_csv(P / "share_vs_catalogue.csv"), s)
    budget_frontier(fr, s)
    if (P / "interest_change_2026.csv").exists():
        interest_change_2026(pd.read_csv(P / "interest_change_2026.csv"), s)
        stack_cost_2026(pd.read_csv(P / "stack_cost_2026.csv"), s)
    if (P / "compare_2026.csv").exists():
        compare_2026_split(pd.read_csv(P / "compare_2026.csv"), s)
        who_has_2026(pd.read_csv(P.parent / "processed_2026" / "exclusivity.csv"), s)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
