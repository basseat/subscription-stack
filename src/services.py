"""Map JustWatch provider names (as returned via TMDB) to the subscription a viewer actually pays for.

Free offers (TMDB monetization "free" or "ads", i.e. free with ads) are pooled in analyse.py,
so these rules only decide which paid service a flatrate offer belongs to.
"""
import re

# Order matters: first matching rule wins. Channel add-ons are mapped to the underlying service.
RULES = [
    (r"^netflix", "Netflix"),
    (r"amazon prime video|^prime video", "Amazon Prime Video"),
    (r"^disney", "Disney+"),
    (r"^apple tv", "Apple TV"),
    (r"^wow presents", None),
    (r"^(wow|sky go|sky x|sky ticket)", "WOW / Sky"),
    (r"^hbo max|^max\b", "HBO Max"),
    (r"^paramount", "Paramount+"),
    (r"^rtl (passion|crime)", None),
    (r"^rtl", "RTL+"),
    (r"^justwatch tv", "JustWatch TV Plus"),
    (r"^joyn", "Joyn"),
    (r"^magenta", "MagentaTV"),
    (r"^crunchyroll", "Crunchyroll"),
    (r"^mubi", "MUBI"),
    (r"^ard plus", "ARD Plus"),
]


def normalise(name: str) -> str:
    n = name.lower().strip()
    n = re.sub(r"\s+(amazon|apple tv|roku premium) channels?$", "", n)
    for pat, service in RULES:
        if re.search(pat, n):
            return service or "Other: " + name.strip()
    return "Other: " + name.strip()
