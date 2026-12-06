# The Subscription Stack

*How many streaming subscriptions do you actually need in Germany?*

I saw Christopher Nolan's *The Odyssey* in IMAX this summer. Five months later it's the second most popular film on TMDB in Germany, and you still can't stream it on a single subscription here. You can rent it or buy it, and that's it.

My own favourites aren't much better off. *Breaking Bad* is on Netflix, *The Americans* on Disney+, *The Expanse* and *Bosch* on Prime Video, and *True Detective* on HBO Max. Five shows, four services.

You hear it a lot: streaming is so split up now that you need five or more subscriptions to keep up. I write [Against the Narrative](https://basseat.substack.com), where I check popular claims like that against the data, so I tested this one. I took Germany's 1,000 most popular films and series, looked up where each one can be watched today, and worked out the best combination of services at every budget.

![What each monthly budget buys](figures/02_what_money_buys.png)

## What I found

For most people, three subscriptions is enough. Disney+, HBO Max and Netflix together cost €19.97 a month and cover 65% of the list. If you add every other big service on top, you pay €80.90 a month and only get to 80%. Most of what those extra services carry, you could already watch somewhere else.

| Subscriptions | Best combination | Share of popular titles you can watch |
|---|---|---|
| 1 | Disney+ | 41% |
| 2 | Disney+, HBO Max | 55% |
| 3 | Disney+, HBO Max, Netflix | 65% |
| 5 | + Prime Video, WOW | 73% |

But some things you can't get at any price. About 1 in 6 popular titles isn't on any subscription in Germany: 7% can only be rented or bought, like *The Odyssey* and *Oppenheimer*, and 9% aren't offered here at all.

![Where popular titles can be watched](figures/01_availability_split.png)

Series turned out to be harder to collect than films. With the best six services you can watch 85% of the popular films but only 70% of the popular series. Of the 161 titles with no subscription home, 116 are series, old favourites like *Doctor Who*, *Midsomer Murders* and *3rd Rock from the Sun* among them.

![Films vs series](figures/03_coverage_by_k.png)

If you could only pick one service, Disney+ carries the most of what's popular: 286 of the 1,000 titles, and more than half of those are on no other service.

![Who has what](figures/04_exclusivity.png)

The part I found most interesting is how little a big catalogue seems to matter for attention. I set each service's share of JustWatch users' interest (from JustWatch's own quarterly reports) next to its share of the popular titles. Prime Video, Netflix and Apple TV get far more interest than their catalogues would suggest. HBO Max, MagentaTV and RTL+ carry a lot of popular titles but get much less interest. People seem to follow the brand.

![Interest vs catalogue](figures/05_interest_vs_catalogue.png)

## 2026 so far

One day's snapshot felt too thin, so I also looked at how the year went. Public data doesn't record where titles were streaming back in January, so I came at it from three angles that can be measured.

**Interest moved away from the big three.** Between the end of 2025 and Q3 2026, Prime Video, Netflix and Disney+ each lost 2 points of user interest, and so did RTL+. HBO Max only launched in Germany in January and is already at 4%. Apple TV and WOW each picked up a point.

![Interest change in 2026](figures/07_interest_change_2026.png)

**The best-value stack got €2 more expensive.** Netflix raised its ad plan from €4.99 to €6.99 in September, so Disney+, HBO Max and Netflix went from €17.97 a month in January to €19.97 now. HBO Max adds another euro on 1 January 2027. (This keeps today's catalogues fixed and only changes the prices.)

![Stack cost January vs now](figures/08_stack_cost_2026.png)

**This year's own titles are the hardest to stream.** I ran the same analysis on the 600 most popular titles released in 2026 (300 films from January to early August, and 300 series). Only 73% are on a subscription or free service, against 84% for the all-time list. 23% of this year's films can only be rented or bought for now. And the same €19.97 stack covers just 44% of them.

![2026 titles vs all-time](figures/09_compare_2026.png)

This is where the "you need everything" feeling comes from, I think. For new releases, Netflix is the best single service, and almost every new hit sits on one service only: 95% of Netflix's 2026 titles and all of HBO Max's can't be found anywhere else. The older catalogue is spread out and overlapping; the new stuff is locked in.

![Who has 2026's titles](figures/10_who_has_2026.png)

*A note on the 2026 numbers: about half of the titles with no offer at all are international films that may never come out in Germany, and anime is so popular on TMDB worldwide that Crunchyroll shows up more than I expected.*

Since one snapshot can't show change, the project now saves a new one every Monday. The [latest weekly numbers](data/history/LATEST.md) are compared with this snapshot from 6 December 2026, which is what everything else on this page describes.

## If I were looking at this from inside JustWatch

JustWatch sits right in the middle of this problem: it sees what people want to watch, and since October it runs its own streaming service. These are the things I'd look at first.

**What JustWatch TV could license next.** There are 161 popular titles with no subscription home in Germany, and right now JustWatch TV carries 8 of the top 1,000, all of which are also available elsewhere. Ranked by popularity, the gap list is a good starting point for licensing, especially the older series nobody streams, which would sit well in the free, ad-supported tier. The 67 rent-only titles would fit the JustWatch TV Store, and for new releases that window matters even more: almost a quarter of this year's popular films can only be rented right now.

**A "best plan for my watchlist" feature.** People already keep their watchlists on JustWatch, and most of them have no easy way to know which two or three services cover their list for the least money. The same calculation I ran on the top 1,000 could run on each person's watchlist, with a sign-up link for every service it suggests.

**Campaigns for streamers that are hard to find.** HBO Max carries 10% of the popular titles but gets 4% of the interest, and 52 of its popular titles aren't on any other service. MagentaTV and RTL+ show the same pattern. The content is there; viewers just aren't finding it. People who have those titles on their watchlist but don't subscribe would be an obvious audience for a campaign.

**Bundles and press stories.** Disney+ and HBO Max share only 11 popular titles, which makes them a strong pair for a bundle. And "three subscriptions are enough" is a story I'd happily read next to JustWatch's quarterly market-share reports.

With JustWatch's own data this would get a lot sharper. I'd swap TMDB popularity for watchlist adds and searches that end without a result in Germany, run the calculation per user instead of on a top-1,000 list, and run the weekly snapshot daily and across countries.

These are ideas from public data, not tested recommendations.

## How I did it

I pulled the 500 most popular films and the 500 most popular series from TMDB, leaving out films still in cinemas and daily TV like news, talk shows and soaps. For each title I looked up where it can be watched in Germany today, using JustWatch's availability data through the TMDB API. I grouped the offers by what you actually pay for (an "HBO Max Amazon Channel" counts as HBO Max) and treated anything free as free. Then, for every number of subscriptions and every monthly budget, I let an optimiser find the combination that covers the most titles. I checked a few titles by hand on JustWatch to make sure the data matched; *Oppenheimer* and *Jaws* did.

A few things to keep in mind. Popularity here is TMDB's ranking, because JustWatch's own isn't public. The main results come from one day, 6 December 2026, and catalogues change every week. Prices are the cheapest monthly plan for each service, with ads where that's offered. The 2026 interest figures come from JustWatch's quarterly reports as published in the press, and every price has a source in `data/price_history_de_2026.csv`.

Streaming availability data: [JustWatch](https://www.justwatch.com), via the TMDB API. This project uses the TMDB API but is not endorsed or certified by TMDB.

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
| `src/year2026.py` | The "2026 so far" tables: interest change, stack cost, 2026 releases vs all-time |
| `src/snapshot.py` | Adds each week's results to `data/history/` (`weekly_metrics.csv`, `service_titles.csv`, per-week tables, `LATEST.md`) |
| `.github/workflows/weekly-snapshot.yml` | Runs the download, analysis and archive every Monday on GitHub and commits only `data/history/` (needs a `TMDB_API_KEY` repository secret) |
| `notebooks/subscription_stack.ipynb` | The full walk-through with tables |

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then paste your TMDB key into .env
python src/fetch.py           # ~1,000 API calls, a few minutes
python src/analyse.py         # writes data/processed/
python src/fetch.py --year 2026 --n 300 --min-votes 20   # this year's releases
python src/analyse.py 2026    # writes data/processed_2026/
python src/year2026.py        # 2026 so far tables
python src/snapshot.py        # add this week to data/history/
python src/figures.py         # writes figures/
pytest -q
```

</details>
