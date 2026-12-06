"""Static charts for the write-up. Run after analyse.py; writes PNGs to figures/."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
P, FIG = ROOT / "data" / "processed", ROOT / "figures"
BLUE, ORANGE, AQUA, GRAY, LIGHT = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#cce3fd"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SOURCE = "Data: JustWatch via TMDB API, Germany, snapshot {date}. Top 500 movies + 500 series by TMDB popularity."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def _finish(fig, ax, title, subtitle, date, name, foot=0.62):
    h, box = fig.get_figheight(), ax.get_position()
    x = 0.02
    fig.text(x, box.y1 + 0.52 / h, title, fontsize=13, weight="bold", ha="left")
    fig.text(x, box.y1 + 0.22 / h, subtitle, fontsize=9.5, color=INK2, ha="left")
    fig.text(x, box.y0 - foot / h, SOURCE.format(date=date), fontsize=7.5, color=INK2, ha="left")
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{name}.png", facecolor="white")
    return fig


def availability_split(s):
    parts = [("On a subscription or free", s["share_watchable_on_any_subscription_or_free"], BLUE),
             ("Rent or buy only", s["share_rent_buy_only"], ORANGE),
             ("Not available at all", s["share_not_available"], GRAY)]
    fig, ax = plt.subplots(figsize=(8, 2.0))
    left = 0
    for i, (label, v, c) in enumerate(parts):
        ax.barh(0, v, left=left, color=c, height=0.5, edgecolor="white", linewidth=2)
        if i == 0:
            ax.text(v / 2, 0, f"{label}  {v:.0%}", ha="center", va="center", color="white", fontsize=9.5, weight="bold")
        else:
            xs, ha = (left, "right") if i == 1 else (1.0, "right")
            ax.plot([left + v / 2] * 2, [-0.27, -0.42 - 0.28 * (i - 1)], color=GRAY, linewidth=0.8)
            ax.text(left + v / 2 - 0.01, -0.47 - 0.28 * (i - 1), f"{label}  {v:.0%}", ha="right", va="center", fontsize=9)
        left += v
    ax.set_xlim(0, 1); ax.set_ylim(-1.05, 0.3); ax.axis("off")
    return _finish(fig, ax, "1 in 6 popular titles can't be streamed on any subscription",
                   "Where Germany's 1,000 most popular titles can be watched", s["snapshot_date"],
                   "01_availability_split", foot=0.15)


def budget_frontier(fr, s):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = list(fr.monthly_eur) + [90]
    y = list(fr.coverage) + [fr.coverage.iloc[-1]]
    ax.step(x, y, where="post", color=BLUE, linewidth=2)
    ax.axhline(s["share_watchable_on_any_subscription_or_free"], color=GRAY, linestyle=(0, (4, 3)), linewidth=1)
    ax.text(90, s["share_watchable_on_any_subscription_or_free"] + 0.012, "ceiling: every service combined",
            ha="right", fontsize=8.5, color=INK2)
    for eur, note in [(0, "free only"), (12.98, "Disney+ + HBO Max"), (19.97, "+ Netflix"), (fr.monthly_eur.max(), "10 services")]:
        r = fr.loc[(fr.monthly_eur - eur).abs().idxmin()]
        ax.plot(r.monthly_eur, r.coverage, "o", color=BLUE, markersize=6, markeredgecolor="white", markeredgewidth=1.5)
        ax.annotate(f"€{r.monthly_eur:.2f}: {r.coverage:.0%}\n{note}", (r.monthly_eur, r.coverage),
                    xytext=(6, -26 if eur else 8), textcoords="offset points", fontsize=8.5, color=INK)
    ax.set_xlim(-2, 90); ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Monthly budget (€, cheapest plan per service)"); ax.set_ylabel("Share of top titles you can watch")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    return _finish(fig, ax, "The first €20 buys 65% of what's popular. The next €60 adds only 15 points",
                   "Share of popular titles you can watch with the best combination of services at each monthly price",
                   s["snapshot_date"], "02_budget_frontier")


def coverage_by_k(c, s):
    fig, ax = plt.subplots(figsize=(8, 4))
    for seg, col, lab in [("movies", BLUE, "Movies"), ("series", ORANGE, "Series"), ("all", AQUA, "All titles")]:
        d = c[c.segment == seg]
        ax.plot(d.k, d.optimal_coverage, color=col, linewidth=2, marker="o", markersize=6,
                markeredgecolor="white", markeredgewidth=1.5, label=lab)
        ax.text(d.k.iloc[-1] + 0.12, d.optimal_coverage.iloc[-1], f"{lab} {d.optimal_coverage.iloc[-1]:.0%}",
                va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0.8, 7.0); ax.set_ylim(0, 1); ax.set_xticks(range(1, 7))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Number of paid subscriptions (best possible combination)"); ax.set_ylabel("Coverage")
    ax.grid(axis="y", color=GRID, linewidth=0.8); ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "Series are harder to collect than films",
                   "Share of popular titles covered by the best 1 to 6 paid services (free services included)",
                   s["snapshot_date"], "03_coverage_by_k")


def exclusivity(e, s):
    e = e[~e.service.str.startswith("Other") & (e.service != "Free services (no subscription)")].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(e.service, e.exclusive, color=BLUE, height=0.6, edgecolor="white", linewidth=2, label="Only on this service")
    ax.barh(e.service, e.titles - e.exclusive, left=e.exclusive, color=LIGHT, height=0.6, edgecolor="white",
            linewidth=2, label="Also elsewhere")
    for i, r in enumerate(e.itertuples()):
        ax.text(r.titles + 3, i, f"{r.titles}  ({r.exclusive_share:.0%} exclusive)", va="center", fontsize=8.5)
    ax.set_xlim(0, e.titles.max() * 1.35); ax.set_xlabel("Top titles available")
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "Disney+ carries the most popular titles, and most of them only it has",
                   "Titles from the top 1,000 on each service's subscription tier", s["snapshot_date"], "04_exclusivity")


def interest_vs_catalogue(sv, s):
    sv = sv[sv.service != "Other"].dropna(subset=["catalogue_share_pct"]).sort_values("share_pct")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, r in enumerate(sv.itertuples()):
        ax.plot([r.catalogue_share_pct, r.share_pct], [i, i], color=GRID, linewidth=3, zorder=1)
    ax.scatter(sv.share_pct, range(len(sv)), s=60, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3,
               label="Share of user interest (JustWatch, Q3 2026)")
    ax.scatter(sv.catalogue_share_pct, range(len(sv)), s=60, color=ORANGE, edgecolor="white", linewidth=1.5, zorder=3,
               label="Share of popular titles on paid services (this snapshot)")
    ax.set_yticks(range(len(sv))); ax.set_yticklabels(sv.service)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(100, decimals=0)); ax.set_xlim(0, 27)
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    return _finish(fig, ax, "Interest follows the brand, not the size of the catalogue",
                   "Prime Video, Netflix and Apple TV draw far more interest than their share of popular titles",
                   s["snapshot_date"], "05_interest_vs_catalogue")


def main():
    s = json.loads((P / "summary.json").read_text())
    availability_split(s)
    budget_frontier(pd.read_csv(P / "budget_frontier.csv"), s)
    coverage_by_k(pd.read_csv(P / "coverage_curve.csv"), s)
    exclusivity(pd.read_csv(P / "exclusivity.csv"), s)
    interest_vs_catalogue(pd.read_csv(P / "share_vs_catalogue.csv"), s)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
