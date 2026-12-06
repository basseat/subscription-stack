"""Generates subscription_stack.ipynb (run, then execute with nbconvert)."""
from pathlib import Path
import nbformat as nbf

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
md("""# The Subscription Stack
**How many streaming subscriptions does it take to watch what Germany actually wants to watch, and what is left that nobody streams?**

This notebook walks through the analysis step by step. Each section starts with the question, shows the chart, and ends with **what it means**. The code cells only load results and draw charts; you can skip them.

*Data: Germany's 500 most popular films and 500 most popular series (TMDB popularity), with where each can be watched in Germany today. Streaming availability data provided by [JustWatch](https://www.justwatch.com), via the TMDB API. This product uses the TMDB API but is not endorsed or certified by TMDB.*"""),
code("""import sys, json
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path.cwd().parent / "src"))
import figures as F
%matplotlib inline
P = Path.cwd().parent / "data" / "processed"
s = json.loads((P / "summary.json").read_text())
pd.set_option("display.max_colwidth", 90)
print(f"Snapshot {s['snapshot_date']}, {s['titles']} titles, region {s['region']}")"""),
md("""## 1. Can people stream what's popular at all?
Every title gets its best option in Germany: on a subscription or free service, rent/buy only, or not offered at all. "Free" covers services like ARD/ZDF, Pluto TV, Joyn Free and Freevee."""),
code("""F.availability_split(s);"""),
md("""**What it means:** 84% of popular titles are on some subscription or free service, but **one in six (16%) can't be streamed on any subscription in Germany**. Free services alone already cover 16%."""),
md("""## 2. How many subscriptions do you need?
For 1, 2, 3 … 6 paid subscriptions, the computer checks the combinations and keeps the one that covers the most popular titles. Free services are always counted as available."""),
code("""c = pd.read_csv(P / "coverage_curve.csv")
F.coverage_by_k(c, s)
c[c.segment == "all"][["k", "optimal_stack", "optimal_coverage"]].rename(
    columns={"k": "subscriptions", "optimal_stack": "best combination", "optimal_coverage": "share covered"})"""),
md("""**What it means:** one well-chosen service covers 41%, three cover 65%, and after that each extra subscription adds only a few points. **Series are harder to collect than films** (70% vs. 85% with six services), because series rights are spread more thinly."""),
md("""## 3. What does coverage cost?
Same idea, but with prices: for every monthly budget from €0 to €90, which combination covers the most? Prices are the cheapest monthly plan per service in Germany, ad tiers included (sources in `data/prices_de.csv`)."""),
code("""fr = pd.read_csv(P / "budget_frontier.csv")
F.what_money_buys(fr, s)
F.budget_frontier(fr, s)
fr.rename(columns={"monthly_eur": "cost per month (€)", "coverage": "share covered"})[["stack", "cost per month (€)", "share covered"]]"""),
md("""**What it means:** €20 a month (Disney+, HBO Max, Netflix) gets you 65% of popular titles. Paying four times as much, for all 10 big services, only gets you to 80%. For most viewers three subscriptions are the sweet spot; beyond that they pay a lot for little."""),
md("""## 4. Who has what, and who has it alone?
A title is "exclusive" if no other subscription or free service in Germany carries it."""),
code("""e = pd.read_csv(P / "exclusivity.csv")
F.exclusivity(e, s)
e[~e.service.str.startswith("Other")].head(12)[["service", "titles", "exclusive", "exclusive_share"]]"""),
md("""**What it means:** Disney+ carries the most popular titles and more than half of them are exclusive, which is why it is the best single subscription. MagentaTV, RTL+ and WOW mostly carry titles that can also be found elsewhere."""),
md("""## 5. Does user interest follow the catalogue?
JustWatch's own Q3 2026 market shares show where German users' interest goes. Here they sit next to each service's share of popular titles on paid services. The two measure different things (interest vs. supply), so read this as a comparison, not cause and effect."""),
code("""sv = pd.read_csv(P / "share_vs_catalogue.csv")
F.interest_vs_catalogue(sv, s)
sv[sv.service != "Other"][["service", "share_pct", "catalogue_share_pct"]].round(1).rename(
    columns={"share_pct": "interest share %", "catalogue_share_pct": "popular-title share %"})"""),
md("""**What it means:** Prime Video, Netflix and Apple TV attract far more interest than their share of popular titles: their brand does the work. HBO Max, MagentaTV and RTL+ are the opposite: plenty of popular titles, little interest. For them the content is there but viewers aren't finding it, which is an awareness problem marketing can solve."""),
md("""## 6. The gaps: popular titles nobody streams
Popular titles with no subscription or free option in Germany, most popular first."""),
code("""d = pd.read_csv(P / "dead_ends.csv")
print(d.groupby(["status", "media_type"]).size().unstack())
d.head(20)[["media_type", "original_title", "release_date", "popularity_rank", "status"]]"""),
md("""**What it means:** 161 popular titles aren't on any subscription in Germany (you can only rent or buy them, or not get them at all), and 116 of them are series. JustWatch TV currently carries 8 of the top 1,000, all also available elsewhere. Ranked by demand, this list is a ready-made shortlist of what a service like JustWatch TV could license to fill the gaps."""),
md("""## 7. Does it hold if bigger hits count more?
So far rank 1 and rank 480 count the same. Weighting each title by its popularity score instead:"""),
code("""pd.read_csv(P / "coverage_curve_weighted.csv")[["k", "optimal_stack", "optimal_coverage"]].rename(
    columns={"k": "subscriptions", "optimal_stack": "best combination", "optimal_coverage": "share covered (weighted)"})"""),
md("""**What it means:** the picture barely changes. Disney+ is still the best first pick, the best three services are the same (Disney+, HBO Max, Netflix), and the curve still flattens after three, so the findings don't depend on how titles are weighted."""),
md("""## 8. 2026 so far
A single day can't show how the year went, and public data doesn't record where titles were streaming in January. Three angles that can be measured: how user interest moved (JustWatch's quarterly reports), how prices moved, and where this year's own releases can be streamed."""),
code("""ic = pd.read_csv(P / "interest_change_2026.csv")
F.interest_change_2026(ic, s)
ic"""),
md("""**What it means:** Prime Video, Netflix and Disney+ each lost 2 points of interest during 2026, while HBO Max went from launch in January to 4%."""),
code("""sc = pd.read_csv(P / "stack_cost_2026.csv")
F.stack_cost_2026(sc, s)
sc[["stack", "services", "cost_jan_2026", "cost_dec_2026", "change_eur"]]"""),
md("""**What it means:** with today's catalogues, the best-value stack costs €2 more than in January, all because Netflix raised its ad plan in September."""),
code("""cmp = pd.read_csv(P / "compare_2026.csv")
F.compare_2026_split(cmp, s)
e26 = pd.read_csv(P.parent / "processed_2026" / "exclusivity.csv")
F.who_has_2026(e26, s)
cmp"""),
md("""**What it means:** this year's titles are harder to stream. 23% of 2026's popular films can only be rented or bought, the same €19.97 stack covers 44% instead of 65%, and almost every new hit is exclusive to one service. Fragmentation is mainly a new-release problem."""),
md("""## Keep in mind
- Popularity is TMDB's measure, not JustWatch's own; it stands in for what people want to watch.
- This is a snapshot from one day; catalogues change weekly.
- Films released in the last 120 days are left out (still in cinemas), as are daily TV formats like news, talk shows and soaps.
- Add-on channels (e.g. *HBO Max Amazon Channel*) count as the main service. Small channels without a listed price can't be "bought" in the cost analysis, which is why the cost curve stops just below the all-services ceiling.
- Prices change; HBO Max rises by €1 on 1 January 2027."""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
nbf.write(nb, Path(__file__).with_name("subscription_stack.ipynb"))
print("written")
