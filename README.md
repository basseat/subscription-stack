# The Subscription Stack

**How many streaming subscriptions does it take to watch what Germany actually wants to watch, and what is left that nobody streams?**

A data investigation for [Against the Narrative](https://basseat.substack.com), built on JustWatch's streaming availability data for Germany's 1,000 most popular films and series (snapshot: 6 December 2026).

## In one minute

- **Three subscriptions get you most of the way.** Disney+, HBO Max and Netflix together (€19.97 a month) cover **65%** of popular titles. Paying for every other service on top (€80.90 a month in total) only lifts that to **80%**.
- **One in six popular titles can't be streamed on any subscription in Germany.** They are rent/buy only (Oppenheimer, Spider-Man: Across the Spider-Verse) or not offered at all.
- **Series are the hard part.** Six services cover 85% of popular films but only 70% of popular series, and 7 in 10 of the missing titles are series.
- **Disney+ is the single best subscription**: 41% of popular titles, and more than half of its titles are on no other service.
- **Interest follows the brand, not the catalogue.** Prime Video and Netflix attract far more user interest than their share of popular titles; HBO Max, RTL+ and MagentaTV carry plenty of popular titles but attract little interest.

![Best coverage for each monthly budget](figures/02_budget_frontier.png)

*How to read it: for every monthly budget along the bottom, the line shows the highest share of popular titles you can get with the best combination of services at that price. The steep part on the left is where each euro buys the most; the flat part on the right is where extra subscriptions add very little.*

## What we found

**1. Where can popular titles be watched?** 84% are on at least one subscription or free service. 7% can only be rented or bought, and 9% are not offered in Germany at all. Free services alone (ARD/ZDF, Pluto TV, Joyn Free, Freevee and similar) cover 16%.

![Availability split](figures/01_availability_split.png)

**2. How many subscriptions do you need?** The best single service covers 41%, the best two 55%, the best three 65%, the best five 73%. After three, each extra subscription adds only a few percentage points.

![Coverage by number of services](figures/03_coverage_by_k.png)

**3. Who has what?** Disney+ carries the most popular titles (286 of 1,000) and 57% of them are exclusive. Netflix (28% exclusive) and HBO Max (33%) follow. MagentaTV, RTL+ and WOW mostly carry titles that are also available elsewhere.

![Exclusivity](figures/04_exclusivity.png)

**4. Does interest match the catalogue?** JustWatch's own Q3 2026 market shares show where German users' interest goes. Prime Video (24% of interest vs. about 10% of popular titles), Netflix (23% vs. 11%) and Apple TV (10% vs. under 1%) punch far above their catalogue. HBO Max (4% vs. 10%), MagentaTV (2% vs. 8%) and RTL+ (3% vs. 7%) are the opposite.

![Interest vs catalogue](figures/05_interest_vs_catalogue.png)

**5. The gaps.** 161 of the 1,000 titles have no subscription home in Germany: 45 films and 116 series, from recent films like *The Odyssey* to library series like *Doctor Who*, *Midsomer Murders* and *3rd Rock from the Sun*. JustWatch TV currently carries 8 of the top 1,000, all of which are also available elsewhere.

## What this could mean for the business

These are ideas the data points to, not tested recommendations.

1. **A "best plan for your watchlist" feature.** The same calculation, run on a user's own watchlist instead of the top 1,000, tells them which two or three subscriptions cover the most of what they want for the least money. That is useful advice for viewers and a natural moment to send them to a sign-up.
2. **A licensing shortlist for JustWatch TV.** The 161 gap titles are popular titles that no subscription in Germany serves today, ranked by demand. They are a ready-made shortlist for what JustWatch TV could license to fill those gaps, with series as the bigger opportunity.
3. **Campaign targeting for streamers.** Services whose popular catalogue is much bigger than the interest they attract (HBO Max, MagentaTV, RTL+) have an awareness gap: the content is there, viewers are not finding it. That is the kind of problem data-driven discovery campaigns are built for.
4. **Bundle partners.** The data shows which services complement each other rather than overlap. Disney+ and HBO Max share only 11 popular titles and together cover 55% for €12.98, which makes them a strong pair for a bundle or telco package.

## How it works, in plain words

1. **Pick the titles.** The 500 most popular films and 500 most popular series on TMDB, leaving out films still in cinemas (released in the last 120 days) and daily TV formats such as news, talk shows and soaps.
2. **Look up where each one streams in Germany today**, using JustWatch's availability data (delivered through the TMDB API).
3. **Group offers by what a viewer actually pays for.** "HBO Max Amazon Channel" counts as HBO Max; free services, with or without ads, count as free and cost nothing.
4. **Find the best combination.** For every number of subscriptions (1 to 6) and every monthly budget (€0 to €90), the computer checks the combinations and returns the one that covers the most titles. The answer is exact, not a rule of thumb.
5. **Check the result** against JustWatch's own website for sample titles (e.g. *Oppenheimer*: rent/buy only; *Jaws*: Prime Video, WOW, HBO Max).

**Keep in mind:** popularity is TMDB's measure, not JustWatch's; catalogues change weekly; prices are the cheapest monthly plan per service (ad tiers included, no annual discounts), and HBO Max goes up by €1 on 1 January 2027.

---

## For the technical reader

**Data.** Titles from TMDB `/discover` (sorted by popularity, at least 50 votes). Availability per title from TMDB `/watch/providers` for region DE (flatrate, free, ads, rent, buy). **Streaming availability data provided by [JustWatch](https://www.justwatch.com).** JustWatch SVOD market shares for Germany, Q3 2026, in `data/justwatch_market_share_de_q3_2026.csv`. Prices with sources and dates in `data/prices_de.csv`. This product uses the TMDB API but is not endorsed or certified by TMDB. Raw API responses are not committed (`data/raw/` is git-ignored); only derived tables are.

**Method.** Provider names are mapped to paid services in `src/services.py`. TMDB's `ads` and `free` offers are pooled as free services, which are always on and do not count as a subscription. "Best k services" is a maximum-coverage problem and "best for a budget" a budgeted maximum-coverage problem; both are solved exactly as integer programmes with PuLP/CBC (`src/coverage.py`), with the greedy pick reported alongside. Results are computed for all titles, films only, series only, and a popularity-weighted variant. Solvers are tested against brute force on synthetic data (`tests/`).

**Repo map.**

| Path | What it does |
|---|---|
| `src/fetch.py` | Downloads the title list and German availability (needs a TMDB key in `.env`) |
| `src/services.py` | Maps provider names to the service a viewer pays for |
| `src/coverage.py` | Coverage maths and the optimisation models |
| `src/analyse.py` | Builds every results table in `data/processed/` |
| `src/figures.py` | Draws the charts in `figures/` |
| `notebooks/subscription_stack.ipynb` | The full walk-through with tables |

**Run it.**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then paste your TMDB key into .env
python src/fetch.py           # ~1,000 API calls, a few minutes
python src/analyse.py         # writes data/processed/
python src/figures.py         # writes figures/
pytest -q
```
