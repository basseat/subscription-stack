"""Generates subscription_stack.ipynb (run, then execute with nbconvert)."""
from pathlib import Path
import nbformat as nbf

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
md("""# The Subscription Stack
**How many streaming subscriptions does it take to watch what Germany actually wants to watch?**

The popular claim is that streaming has fragmented so badly you need five or more services to keep up. This notebook tests it on Germany's 1,000 most popular titles (top 500 movies, top 500 series by TMDB popularity) and asks what is left that no subscription covers.

*Streaming availability data provided by [JustWatch](https://www.justwatch.com), via the TMDB API. This product uses the TMDB API but is not endorsed or certified by TMDB.*"""),
code("""import sys, json
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path.cwd().parent / "src"))
import figures as F
%matplotlib inline
P = Path.cwd().parent / "data" / "processed"
s = json.loads((P / "summary.json").read_text())
pd.set_option("display.max_colwidth", 90)
{k: s[k] for k in ["snapshot_date", "region", "titles", "movie_release_cutoff_days", "tv_excluded_genres"]}"""),
md("""## 1. Where can popular titles be watched at all?
Each title is classed by its best option in Germany: a subscription or free service, rent/buy only, or nothing. Free means free with or without ads (public broadcasters, Joyn Free, Pluto TV, Freevee, JustWatch TV Free)."""),
code("""F.availability_split(s);"""),
md("""## 2. How many subscriptions do you need?
For each number of paid services *k*, the best combination is found exactly as a maximum-coverage integer programme (PuLP/CBC). Free services are always on and do not count towards *k*. The greedy pick is shown for comparison; it matches the optimum until k = 6."""),
code("""c = pd.read_csv(P / "coverage_curve.csv")
F.coverage_by_k(c, s)
c[c.segment == "all"][["k", "optimal_stack", "optimal_coverage", "added", "coverage"]].rename(
    columns={"added": "greedy_adds", "coverage": "greedy_coverage"})"""),
md("""## 3. What does coverage cost?
Monthly prices are the cheapest plan per service in Germany, ad tiers included, without annual discounts (sources in `data/prices_de.csv`). For every budget from €0 to €90 the solver finds the stack with the highest coverage."""),
code("""fr = pd.read_csv(P / "budget_frontier.csv")
F.budget_frontier(fr, s)
fr"""),
md("""## 4. How exclusive is each catalogue?
A title is exclusive to a service if no other subscription or free service in Germany carries it."""),
code("""e = pd.read_csv(P / "exclusivity.csv")
F.exclusivity(e, s)
e[~e.service.str.startswith("Other")].head(12)"""),
md("""## 5. Does interest follow the catalogue?
JustWatch's Q3 2026 SVOD market shares for Germany measure where users' interest goes (2.3M+ interactions, July to September 2026). Here they are set against each service's share of popular titles on paid services in this snapshot. The two measure different things (interest vs. supply), so the comparison is descriptive."""),
code("""sv = pd.read_csv(P / "share_vs_catalogue.csv")
F.interest_vs_catalogue(sv, s)
sv.round(1)"""),
md("""## 6. The dead ends
Popular titles with no subscription or free option in Germany. These are the gaps a service like JustWatch TV sets out to fill."""),
code("""d = pd.read_csv(P / "dead_ends.csv")
print(d.groupby(["status", "media_type"]).size().unstack())
d.head(20)"""),
md("""## 7. Robustness: weight by popularity
Counting every title equally treats rank 1 and rank 480 the same. Weighting by TMDB popularity score instead:"""),
code("""pd.read_csv(P / "coverage_curve_weighted.csv")[["k", "optimal_stack", "optimal_coverage"]]"""),
md("""## Limitations
- TMDB popularity is TMDB's own activity measure, not JustWatch's internal popularity. It is a proxy for what people want to watch.
- Availability is a snapshot; catalogues change weekly.
- Films released in the last 120 days are excluded (cinema window), as are news, talk and soap formats.
- Channel add-ons (e.g. *HBO Max Amazon Channel*) count as the underlying service. Small channels without a listed price cannot be bought in the cost analysis, which is why the cost curve stops below the all-services ceiling.
- Prices change (HBO Max rises by €1 on 1 January 2027)."""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
nbf.write(nb, Path(__file__).with_name("subscription_stack.ipynb"))
print("written")
