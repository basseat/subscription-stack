"""Snapshot Germany's most popular movies and series and where they stream.

Availability data comes from JustWatch via the TMDB API (attribution required).
Set TMDB_API_KEY (v3 key or v4 read access token) in the environment or in a .env file.
"""
import argparse, datetime as dt, json, os, time
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BASE = "https://api.themoviedb.org/3"
REGION = "DE"
MONETIZATION = ["flatrate", "ads", "free", "rent", "buy"]
THEATRICAL_WINDOW_DAYS = 120          # films still in cinemas are not a streaming gap
TV_EXCLUDED_GENRES = "10763,10767,10766"  # news, talk, soap: daily broadcast formats


def load_key():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith("TMDB_API_KEY="):
                os.environ.setdefault("TMDB_API_KEY", line.split("=", 1)[1].strip().strip('"'))
    key = os.environ.get("TMDB_API_KEY")
    if not key:
        raise SystemExit("TMDB_API_KEY missing: add it to .env (see README)")
    return key


class TMDB:
    def __init__(self, key):
        self.s = requests.Session()
        self.params = {}
        if key.startswith("eyJ"):
            self.s.headers["Authorization"] = f"Bearer {key}"
        else:
            self.params["api_key"] = key

    def get(self, path, **params):
        for attempt in range(5):
            r = self.s.get(f"{BASE}{path}", params={**self.params, **params}, timeout=20)
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", 2)))
                continue
            r.raise_for_status()
            return r.json()
        r.raise_for_status()


def discover(api, media, n, today, min_votes, year=None):
    if media == "movie":
        cutoff = (dt.date.fromisoformat(today) - dt.timedelta(days=THEATRICAL_WINDOW_DAYS)).isoformat()
        extra = {"primary_release_date.lte": cutoff}
        if year:
            extra["primary_release_date.gte"] = f"{year}-01-01"
    else:
        extra = {"first_air_date.lte": today, "without_genres": TV_EXCLUDED_GENRES}
        if year:
            extra["first_air_date.gte"] = f"{year}-01-01"
    rows, page = [], 1
    while len(rows) < n:
        d = api.get(f"/discover/{media}", sort_by="popularity.desc", page=page, language="de-DE",
                    watch_region=REGION, **extra, **{"vote_count.gte": min_votes})
        for t in d["results"]:
            rows.append({
                "tmdb_id": t["id"], "media_type": media,
                "title": t.get("title") or t.get("name"),
                "original_title": t.get("original_title") or t.get("original_name"),
                "release_date": t.get("release_date") or t.get("first_air_date"),
                "original_language": t.get("original_language"),
                "genre_ids": "|".join(map(str, t.get("genre_ids", []))),
                "popularity": t.get("popularity"), "vote_average": t.get("vote_average"),
                "vote_count": t.get("vote_count"),
            })
        if page >= d["total_pages"]:
            break
        page += 1
    df = pd.DataFrame(rows[:n])
    df["popularity_rank"] = range(1, len(df) + 1)
    return df


def availability(api, titles):
    rows = []
    for i, t in enumerate(titles.itertuples(), 1):
        d = api.get(f"/{t.media_type}/{t.tmdb_id}/watch/providers")
        de = d.get("results", {}).get(REGION, {})
        for m in MONETIZATION:
            for p in de.get(m, []):
                rows.append({"tmdb_id": t.tmdb_id, "media_type": t.media_type, "monetization": m,
                             "provider_id": p["provider_id"], "provider_name": p["provider_name"]})
        if i % 100 == 0:
            print(f"  availability {i}/{len(titles)}")
    return pd.DataFrame(rows)


def providers(api):
    out = []
    for media in ("movie", "tv"):
        for p in api.get(f"/watch/providers/{media}", watch_region=REGION, language="de-DE")["results"]:
            out.append({"provider_id": p["provider_id"], "provider_name": p["provider_name"],
                        "display_priority": p.get("display_priorities", {}).get(REGION)})
    return pd.DataFrame(out).drop_duplicates("provider_id")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=500, help="titles per media type")
    ap.add_argument("--min-votes", type=int, default=50)
    ap.add_argument("--year", type=int, help="only titles first released in this year (writes data/raw_<year>/)")
    a = ap.parse_args()
    raw = RAW.parent / f"raw_{a.year}" if a.year else RAW
    api = TMDB(load_key())
    today = dt.date.today().isoformat()
    raw.mkdir(parents=True, exist_ok=True)
    titles = pd.concat([discover(api, m, a.n, today, a.min_votes, a.year) for m in ("movie", "tv")], ignore_index=True)
    print(f"{len(titles)} titles")
    avail = availability(api, titles)
    provs = providers(api)
    titles.to_csv(raw / "titles.csv", index=False)
    avail.to_csv(raw / "availability.csv", index=False)
    provs.to_csv(raw / "providers.csv", index=False)
    (raw / "snapshot.json").write_text(json.dumps({
        "release_year": a.year,
        "snapshot_date": today, "region": REGION, "titles_per_type": a.n, "min_votes": a.min_votes,
        "movie_release_cutoff_days": THEATRICAL_WINDOW_DAYS, "tv_excluded_genres": "news, talk, soap",
        "source": "TMDB API; watch-provider data by JustWatch"}, indent=2))
    print(f"saved to {raw}  ({len(avail)} availability rows)")


if __name__ == "__main__":
    main()
