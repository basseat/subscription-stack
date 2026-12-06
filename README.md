# The Subscription Stack

### How many streaming subscriptions do you really need in Germany?

People often say streaming is now so split up that you need five or more subscriptions to keep up. I tested that with real data: Germany's 1,000 most popular films and series, and where each one can be watched today.

## The short answer

- **You don't need five. Three is the sweet spot.** With Disney+, HBO Max and Netflix (€19.97 a month) you can watch 65% of popular titles.
- **More subscriptions add very little.** Paying for all 10 big services (€80.90 a month) only gets you to 80%.
- **Some titles you can't stream at all.** 1 in 6 popular titles is not on any subscription in Germany.

![What each monthly budget buys](figures/02_what_money_buys.png)

## Five things I found

### 1. One in six popular titles can't be streamed on a subscription

- 84% are on at least one subscription or free service.
- 7% can only be rented or bought, for example *Oppenheimer*.
- 9% are not offered in Germany at all.

![Where popular titles can be watched](figures/01_availability_split.png)

### 2. After three subscriptions, each extra one adds little

| Subscriptions | Best combination | Popular titles you can watch |
|---|---|---|
| 1 | Disney+ | 41% |
| 2 | Disney+, HBO Max | 55% |
| 3 | Disney+, HBO Max, Netflix | 65% |
| 5 | + Prime Video, WOW | 73% |

Series are harder to collect than films. With the best six services you can watch 85% of popular films but only 70% of popular series.

![Films vs series](figures/03_coverage_by_k.png)

### 3. Disney+ is the best single subscription

- It has 286 of the 1,000 popular titles, more than any other service.
- 57% of those are only on Disney+.

![Who has what](figures/04_exclusivity.png)

### 4. People follow the brand, not the size of the catalogue

For each service, compare two numbers: its share of JustWatch users' interest, and its share of popular titles.

- **Prime Video, Netflix and Apple TV** get much more interest than their number of titles would suggest.
- **HBO Max, MagentaTV and RTL+** carry plenty of popular titles but get little interest.

![Interest vs catalogue](figures/05_interest_vs_catalogue.png)

### 5. The gaps are mostly series

- 161 popular titles aren't on any subscription in Germany. You can only rent or buy them, or not get them at all. 116 of them are series.
- Examples: *Doctor Who*, *Midsomer Murders*, *3rd Rock from the Sun*.
- JustWatch TV, JustWatch's new streaming service, carries 8 of the 1,000 titles today, and all 8 can also be found elsewhere.

## What this could mean for JustWatch

JustWatch sits in the middle of this problem. It sees what people want to watch, and it now runs its own streaming service. Here is how each part of the business could use these findings.

### JustWatch TV: which titles to license next

- **What the data shows:** 161 popular titles aren't on any subscription in Germany. 67 can only be rented or bought (like *Oppenheimer*), and 94 are not offered at all (like *3rd Rock from the Sun*). Most of the gaps are series. JustWatch TV currently carries 8 of the 1,000 popular titles, and all 8 are also on other services.
- **Why it matters:** JustWatch TV's promise is to fill the gaps the other services leave. This list shows exactly where those gaps are among titles people already want.
- **What JustWatch could do:** use the list as a licensing shortlist, ranked by popularity. Older library series that nobody streams are natural candidates for the free, ad-supported tier. The 67 rent-only titles are a natural fit for the JustWatch TV Store, so the rental happens inside JustWatch.

### The streaming guide: a "best plan for my watchlist" feature

- **What the data shows:** three well-chosen services cover 65% of popular titles for €19.97 a month. After that, every extra subscription adds very little.
- **Why it matters:** users already keep watchlists on JustWatch. Most of them don't know which combination of services covers their list best, and many pay for more than they need.
- **What JustWatch could do:** run the same calculation on each user's watchlist and show the answer, for example: "These 2 services cover 80% of your list for €13 a month." Every answer is a sign-up click to a partner service, and a reason to keep the watchlist up to date.

### JustWatch Media: which streamers need campaigns

- **What the data shows:** some services carry far more popular titles than the interest they get. HBO Max carries 10% of popular titles but gets 4% of user interest, MagentaTV 8% vs. 2%, and RTL+ 7% vs. 3%. HBO Max alone has 52 popular titles that no other service carries.
- **Why it matters:** these services don't have a content problem. They have a discovery problem: viewers don't know the titles are there. That is exactly what data-driven campaigns solve.
- **What JustWatch could do:** pitch these services campaigns aimed at users who have their exclusive titles on a watchlist but don't subscribe yet. The numbers above are a ready-made opening for that conversation.

### Partnerships and PR: new data stories

- **What the data shows:** Disney+ and HBO Max share only 11 popular titles, so together they cover 55% for €12.98. Some pairs of services overlap a lot, others hardly at all.
- **Why it matters:** this shows which services complement each other, which is useful for bundle partners such as telcos. "You only need three subscriptions" is also an easy story for the press, and it sits naturally next to JustWatch's quarterly market-share reports.
- **What JustWatch could do:** add a "value for money" angle to the quarterly reports, and use the overlap figures in partner and bundle conversations.

### What I would do next with JustWatch's own data

This project uses public data only. With JustWatch's internal data it gets much sharper:

1. **Measure demand directly.** Replace TMDB popularity with JustWatch watchlist adds and searches that end without a result in Germany.
2. **Run it per user.** Calculate the best plan for each watchlist, not just for the top 1,000.
3. **Track it over time.** Re-run monthly to see which titles move between services and when new gaps open up.

*These are ideas based on public data, not tested recommendations.*

## How I did it

1. Took the 500 most popular films and the 500 most popular series.
2. Looked up where each one can be watched in Germany today, using JustWatch's data.
3. Grouped the offers by what a viewer actually pays for. For example, "HBO Max via Amazon" counts as HBO Max.
4. For every monthly budget, let the computer find the combination of services that covers the most titles.
5. Checked some titles by hand on JustWatch's website to make sure the data was right.

## Good to know

- This is a snapshot from one day (6 December 2026). Catalogues change every week.
- "Popular" means TMDB's popularity ranking, not JustWatch's own.
- Films still in cinemas are left out, and so are daily TV shows like news, talk shows and soaps.
- Prices are the cheapest monthly plan for each service, with ads where that is offered.
- Streaming availability data: [JustWatch](https://www.justwatch.com), via the TMDB API. This project uses the TMDB API but is not endorsed or certified by TMDB.

The full walk-through, with every table, is in [`notebooks/subscription_stack.ipynb`](notebooks/subscription_stack.ipynb).

<details>
<summary><b>Technical details: data, method and how to run it</b></summary>

<br>

**Data.** Titles from TMDB `/discover`, sorted by popularity, at least 50 votes, films released at least 120 days before the snapshot, TV excluding news, talk and soap genres. Availability per title from TMDB `/watch/providers` for region DE (flatrate, free, ads, rent, buy), which TMDB sources from JustWatch. JustWatch SVOD market shares for Germany, Q3 2026, in `data/justwatch_market_share_de_q3_2026.csv`. Prices with sources and dates in `data/prices_de.csv`. Raw API responses are not committed (`data/raw/` is git-ignored).

**Method.** Provider names are mapped to the paid service a viewer subscribes to (`src/services.py`). TMDB's `ads` and `free` offers are pooled as free services, which are always on and cost nothing. "Best k services" is a maximum-coverage problem and "best for a budget" a budgeted maximum-coverage problem; both are solved exactly as integer programmes with PuLP/CBC (`src/coverage.py`). Results are also computed for films only, series only and a popularity-weighted variant. The solvers are tested against brute force on synthetic data (`tests/`).

| Path | What it does |
|---|---|
| `src/fetch.py` | Downloads the title list and German availability (needs a TMDB key in `.env`) |
| `src/services.py` | Maps provider names to the service a viewer pays for |
| `src/coverage.py` | Coverage maths and the optimisation models |
| `src/analyse.py` | Builds every results table in `data/processed/` |
| `src/figures.py` | Draws the charts in `figures/` |
| `notebooks/subscription_stack.ipynb` | The full walk-through with tables |

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then paste your TMDB key into .env
python src/fetch.py           # ~1,000 API calls, a few minutes
python src/analyse.py         # writes data/processed/
python src/figures.py         # writes figures/
pytest -q
```

</details>
