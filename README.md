# The Subscription Stack

**How many streaming subscriptions does it take to watch what Germany actually wants to watch?**

A data investigation for [Against the Narrative](https://basseat.substack.com). The popular claim: streaming has fragmented so badly that you need five or more services to keep up. This project tests that claim on Germany's most popular movies and series, and asks the follow-up question the claim skips: what is left over that *no* subscription covers?

## Results (snapshot 6 December 2026)

![Budget frontier](figures/02_budget_frontier.png)

- **The claim is half right.** Five well-chosen services reach 73% of Germany's 1,000 most popular titles, but returns flatten fast: the best three (Disney+, HBO Max, Netflix) already reach **65% for €19.97 a month**, and adding every remaining priced service (€80.90 a month) only lifts that to **80%**.
- **One in six popular titles can't be streamed on any subscription.** 84% are on a subscription or free service, 7% are rent/buy only (Oppenheimer, The Odyssey) and 9% are not offered at all.
- **Free services alone cover 16%.**
- **Series are harder to collect than films:** six services reach 85% of popular movies but only 70% of popular series.
- **Disney+ is the single best subscription** (41% of titles) and the most exclusive: 57% of its popular titles are on no other service.
- **Interest follows the brand, not the catalogue.** Prime Video and Netflix draw 24% and 23% of JustWatch users' interest with about 10% and 11% of popular titles on paid services; Apple TV draws 10% with under 1%. HBO Max shows the opposite: 10% of popular titles, 4% of interest.

The full walk-through is in [`notebooks/subscription_stack.ipynb`](notebooks/subscription_stack.ipynb).

## Questions

1. **Coverage curve.** With the best 1, 2, 3 … services, what share of Germany's top titles can you watch? Is there a clear point of diminishing returns?
2. **Cheapest stack.** What is the lowest monthly cost to reach 50%, 75% and 90% of the top titles?
3. **Exclusivity.** How much of each service's slice of the popular catalogue can you get nowhere else?
4. **Interest vs. catalogue.** JustWatch's Q3 2026 market shares measure where German users' interest goes. Does that line up with each service's share of the popular catalogue, or do some services punch above their catalogue?
5. **Dead ends.** Which popular titles have no subscription or free option at all, only rent/buy or nothing? These are exactly the gaps a service like JustWatch TV sets out to fill.

## Data

- **Titles:** the top 500 movies and top 500 series by TMDB popularity (released, at least 50 votes), fetched via the TMDB API.
- **Availability in Germany:** per-title flatrate, ad-supported, free, rent and buy offers. **Streaming availability data provided by [JustWatch](https://www.justwatch.com)**, delivered through the TMDB API.
- **Interest:** JustWatch SVOD market shares for Germany, Q3 2026 (from 2.3M+ user interactions, July–September 2026), in `data/justwatch_market_share_de_q3_2026.csv`.
- **Prices:** monthly prices of the cheapest standard plan per service, with source and date, in `data/prices_de.csv`.

This product uses the TMDB API but is not endorsed or certified by TMDB. Raw API responses are not committed (`data/raw/` is git-ignored); only derived tables are.

## Method

- Provider entries are mapped to the subscription a viewer pays for (`src/services.py`): ad tiers count as the service, and Amazon/Apple TV channel add-ons count as the underlying service. Anything offered free, with or without ads (public broadcasters, Joyn Free, Pluto TV, Freevee, JustWatch TV Free), is pooled as "free services": always on, costing nothing and not counted as a subscription. Prices are the cheapest monthly plan, ad tiers included, without annual-plan discounts.
- **Best k services** is a maximum-coverage problem, solved exactly as an integer programme with PuLP/CBC; the greedy curve is reported alongside as the intuitive baseline. **Cheapest stack** is a weighted set-cover problem with a coverage target.
- Every result is computed for all titles, movies only and series only, plus a popularity-weighted variant where a blockbuster counts more than rank 480.
- Solvers are tested against brute force on synthetic data (`tests/`).

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then paste your TMDB key into .env
python src/fetch.py           # ~1,000 API calls, a few minutes
python src/analyse.py         # writes data/processed/ and summary.json
python src/figures.py         # writes figures/*.png
pytest -q
```

## Limitations

- TMDB popularity is TMDB's own activity measure, not JustWatch's internal popularity; it is a proxy for "what people want to watch".
- Availability is a snapshot on the fetch date; catalogues change weekly.
- Market share and catalogue share measure different things (interest vs. supply); the comparison is descriptive, not causal.
