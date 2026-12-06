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

## Why this matters

| For | What the data shows | How it could be used |
|---|---|---|
| **Viewers** | Three well-chosen services cover most of what's popular | A "best plan for your watchlist" tool that tells each person which 2 or 3 subscriptions cover their list for the least money |
| **JustWatch TV** | 161 popular titles aren't on any subscription | A shortlist of titles to license, ranked by how popular they are |
| **Streaming services** | HBO Max, MagentaTV and RTL+ have the titles but not the interest | Campaigns that help viewers discover what is already in the catalogue |
| **Bundle deals** | Disney+ and HBO Max share only 11 popular titles | A strong pair for a bundle: together they cover 55% for €12.98 |

These are ideas the data points to, not tested recommendations.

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
