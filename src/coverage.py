"""Coverage maths: how many subscriptions does it take to watch what Germany wants?

Maximum coverage with k services and minimum-cost cover are solved exactly as integer programmes;
the greedy curve is kept alongside as the intuitive baseline.
"""
import pandas as pd
import pulp

SUBSCRIPTION = ("flatrate", "ads")


def _var(m, name, lo=0, hi=1, cat="Continuous"):
    if hasattr(m, "add_variable"):  # PuLP >= 4
        return m.add_variable(name, lo, hi, cat)
    return pulp.LpVariable(name, lo, hi, cat=cat)


def title_sets(titles, avail, monetization=SUBSCRIPTION, exclude=()):
    a = avail[avail.monetization.isin(monetization) & ~avail.service.isin(exclude)]
    a = a.assign(key=a.media_type + ":" + a.tmdb_id.astype(str))
    keys = (titles.media_type + ":" + titles.tmdb_id.astype(str))
    w = dict(zip(keys, titles.get("weight", pd.Series(1.0, index=titles.index))))
    sets = a.groupby("service")["key"].apply(lambda s: set(s) & set(w)).to_dict()
    return sets, w


def greedy_curve(sets, w, k_max=10, always=()):
    """always: free services that are on by default and do not count towards k."""
    total, rows = sum(w.values()), []
    covered = set().union(*(sets[a] for a in always if a in sets))
    left = {s: v for s, v in sets.items() if s not in always}
    for k in range(1, min(k_max, len(left)) + 1):
        best = max(left, key=lambda s: sum(w[t] for t in left[s] - covered))
        gain = sum(w[t] for t in left[best] - covered)
        covered |= left.pop(best)
        rows.append({"k": k, "added": best, "gain": gain / total, "coverage": sum(w[t] for t in covered) / total})
    return pd.DataFrame(rows)


def best_k(sets, w, k, always=()):
    m = pulp.LpProblem("max_cover", pulp.LpMaximize)
    x = {s: _var(m, f"x_{i}", cat="Binary") for i, s in enumerate(sets)}
    reach = {t: [s for s in sets if t in sets[s]] for t in w}
    y = {t: _var(m, f"y_{i}") for i, t in enumerate(w) if reach[t]}
    m += pulp.lpSum(w[t] * y[t] for t in y)
    for t in y:
        m += y[t] <= pulp.lpSum(x[s] for s in reach[t])
    m += pulp.lpSum(x[s] for s in x if s not in always) == k
    for a in always:
        if a in x:
            m += x[a] == 1
    m.solve(pulp.PULP_CBC_CMD(msg=False))
    on = [s for s in x if x[s].value() > 0.5]
    cov = sum(w[t] for t in w if any(t in sets[s] for s in on)) / sum(w.values())
    return sorted(s for s in on if s not in always), cov


def cheapest_stack(sets, w, price, target):
    sets = {s: v for s, v in sets.items() if s in price}
    m = pulp.LpProblem("min_cost", pulp.LpMinimize)
    x = {s: _var(m, f"x_{i}", cat="Binary") for i, s in enumerate(sets)}
    reach = {t: [s for s in sets if t in sets[s]] for t in w}
    y = {t: _var(m, f"y_{i}") for i, t in enumerate(w) if reach[t]}
    m += pulp.lpSum(price[s] * x[s] for s in x)
    for t in y:
        m += y[t] <= pulp.lpSum(x[s] for s in reach[t])
    m += pulp.lpSum(w[t] * y[t] for t in y) >= target * sum(w.values())
    if m.solve(pulp.PULP_CBC_CMD(msg=False)) != 1:
        return None, None, None
    chosen = sorted(s for s in x if x[s].value() > 0.5)
    cov = sum(w[t] for t in w if any(t in sets[s] for s in chosen)) / sum(w.values())
    return chosen, sum(price[s] for s in chosen), cov


def exclusivity(sets):
    rows = []
    for s, ts in sets.items():
        others = set().union(*(v for o, v in sets.items() if o != s))
        rows.append({"service": s, "titles": len(ts), "exclusive": len(ts - others),
                     "exclusive_share": len(ts - others) / len(ts) if ts else 0})
    return pd.DataFrame(rows).sort_values("titles", ascending=False)


def best_within_budget(sets, w, price, budget, always=()):
    """Maximum coverage for a monthly budget; services without a price cannot be bought."""
    sets = {s: v for s, v in sets.items() if s in price or s in always}
    m = pulp.LpProblem("max_cover_budget", pulp.LpMaximize)
    x = {s: _var(m, f"x_{i}", cat="Binary") for i, s in enumerate(sets)}
    reach = {t: [s for s in sets if t in sets[s]] for t in w}
    y = {t: _var(m, f"y_{i}") for i, t in enumerate(w) if reach[t]}
    m += pulp.lpSum(w[t] * y[t] for t in y) - 1e-4 * pulp.lpSum(price.get(s, 0) * x[s] for s in x)
    for t in y:
        m += y[t] <= pulp.lpSum(x[s] for s in reach[t])
    m += pulp.lpSum(price.get(s, 0) * x[s] for s in x if s not in always) <= budget
    for a in always:
        if a in x:
            m += x[a] == 1
    m.solve(pulp.PULP_CBC_CMD(msg=False))
    on = [s for s in x if x[s].value() > 0.5]
    cov = sum(w[t] for t in w if any(t in sets[s] for s in on)) / sum(w.values())
    paid = sorted(s for s in on if s not in always)
    return paid, round(sum(price[s] for s in paid), 2), cov
