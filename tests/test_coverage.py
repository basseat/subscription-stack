import itertools, random, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coverage import title_sets, greedy_curve, best_k, cheapest_stack, exclusivity, best_within_budget
from services import normalise


def synthetic(seed=0, n=300, services=8):
    rng = random.Random(seed)
    titles = pd.DataFrame({"tmdb_id": range(n), "media_type": "movie"})
    rows = []
    for t in range(n):
        for s in range(services):
            if rng.random() < 0.08 + 0.03 * s:
                rows.append({"tmdb_id": t, "media_type": "movie", "monetization": "flatrate", "service": f"S{s}"})
        if rng.random() < 0.5:
            rows.append({"tmdb_id": t, "media_type": "movie", "monetization": "rent", "service": "Rent"})
    return titles, pd.DataFrame(rows)


def brute(sets, w, k):
    total = sum(w.values())
    return max(sum(w[t] for t in w if any(t in sets[s] for s in c)) / total for c in itertools.combinations(sets, k))


def test_best_k_matches_brute_force():
    titles, avail = synthetic()
    sets, w = title_sets(titles, avail)
    for k in (1, 2, 3, 4):
        assert abs(best_k(sets, w, k)[1] - brute(sets, w, k)) < 1e-9


def test_greedy_never_beats_optimum_and_is_monotone():
    titles, avail = synthetic(1)
    sets, w = title_sets(titles, avail)
    g = greedy_curve(sets, w)
    assert g.coverage.is_monotonic_increasing
    for k in (2, 3):
        assert g.coverage[k - 1] <= best_k(sets, w, k)[1] + 1e-9


def test_rentals_excluded_from_subscription_sets():
    titles, avail = synthetic()
    sets, _ = title_sets(titles, avail)
    assert "Rent" not in sets


def test_cheapest_stack_reaches_target():
    titles, avail = synthetic(2)
    sets, w = title_sets(titles, avail)
    price = {s: 5 + i for i, s in enumerate(sorted(sets))}
    chosen, cost, cov = cheapest_stack(sets, w, price, 0.6)
    assert cov >= 0.6 - 1e-9 and cost == sum(price[s] for s in chosen)


def test_exclusivity_counts():
    sets = {"A": {1, 2, 3}, "B": {3, 4}}
    e = exclusivity(sets).set_index("service")
    assert e.loc["A", "exclusive"] == 2 and e.loc["B", "exclusive"] == 1


def test_normalise_channels():
    assert normalise("Netflix basic with Ads") == "Netflix"
    assert normalise("Paramount Plus Apple TV Channel") == "Paramount+"
    assert normalise("Apple TV Plus Amazon Channel") == "Apple TV"
    assert normalise("Amazon Prime Video with Ads") == "Amazon Prime Video"
    assert normalise("ARD Plus Amazon channel") == "ARD Plus"
    assert normalise("WOW Presents Plus").startswith("Other: ")
    assert normalise("RTL Crime Amazon Channel").startswith("Other: ")
    assert normalise("RTL+ Max Amazon Channel") == "RTL+"
    assert normalise("Sky Go") == "WOW / Sky"
    assert normalise("JustWatch TV Plus") == "JustWatch TV Plus"
    assert normalise(" AXN White Amazon Channel") == "Other: AXN White Amazon Channel"
    assert normalise("Some Niche Service").startswith("Other: ")


def test_free_service_is_always_on_and_not_counted():
    sets = {"Free": {1, 2}, "A": {3, 4, 5}, "B": {1, 6}}
    w = {i: 1.0 for i in range(1, 7)}
    chosen, cov = best_k(sets, w, 1, always=("Free",))
    assert chosen == ["A"] and abs(cov - 5 / 6) < 1e-9
    g = greedy_curve(sets, w, 2, always=("Free",))
    assert list(g.added) == ["A", "B"] and g.coverage.iloc[-1] == 1.0


def test_budget_frontier_matches_brute_force():
    titles, avail = synthetic(4)
    sets, w = title_sets(titles, avail)
    price = {s: 4 + 2 * i for i, s in enumerate(sorted(sets))}
    total = sum(w.values())
    for budget in (5, 12, 20, 30):
        best = max((sum(w[t] for t in w if any(t in sets[s] for s in c)) / total
                    for r in range(len(sets) + 1) for c in itertools.combinations(sets, r)
                    if sum(price[s] for s in c) <= budget), default=0)
        chosen, cost, cov = best_within_budget(sets, w, price, budget)
        assert cost <= budget and abs(cov - best) < 1e-9
