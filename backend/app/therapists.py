"""Find mental health professionals near a location using OpenStreetMap.

Data: © OpenStreetMap contributors (ODbL). Results are real places mapped by
the community; the app tells users to verify credentials before booking.
"""
import math
import time

import httpx

from .config import get_settings

_CACHE: dict[tuple, tuple[float, list]] = {}
_TTL = 3600

KIND_LABELS = {
    "psychiatry": "Psychiatrist",
    "psychotherapist": "Psychotherapist",
    "psychology": "Psychologist",
    "psychologist": "Psychologist",
    "counselling": "Counselling centre",
}


def _query(lat: float, lon: float, radius_m: int) -> str:
    a = f"(around:{radius_m},{lat},{lon})"
    sel = [
        f'nwr["healthcare"="psychotherapist"]{a};',
        f'nwr["healthcare"="psychologist"]{a};',
        f'nwr["healthcare"="counselling"]{a};',
        f'nwr["healthcare:speciality"~"psychiatry|psychotherapy|psychology|mental_health"]{a};',
        f'nwr["amenity"~"doctors|clinic|hospital"]["healthcare:speciality"~"psychiatry"]{a};',
        f'nwr["name"~"psychiatr|psycholog|mental health|counsel|manas",i]["amenity"~"doctors|clinic|hospital"]{a};',
    ]
    return f"[out:json][timeout:25];({''.join(sel)});out center tags 80;"


def _km(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def _kind(tags: dict) -> str:
    spec = tags.get("healthcare:speciality", "")
    for key, label in (("psychiatry", "Psychiatrist"), ("psychotherapy", "Psychotherapist"), ("psychology", "Psychologist")):
        if key in spec:
            return label
    hc = tags.get("healthcare", "")
    if hc in KIND_LABELS:
        return KIND_LABELS[hc]
    name = tags.get("name", "").lower()
    if "psychiatr" in name:
        return "Psychiatrist"
    if "psycholog" in name:
        return "Psychologist"
    return "Mental health clinic"


def parse(elements: list[dict], lat: float, lon: float) -> list[dict]:
    seen, out = set(), []
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name") or tags.get("name:en")
        if not name:
            continue
        plat = el.get("lat") or el.get("center", {}).get("lat")
        plon = el.get("lon") or el.get("center", {}).get("lon")
        if plat is None or plon is None:
            continue
        key = (name.lower(), round(plat, 3), round(plon, 3))
        if key in seen:
            continue
        seen.add(key)
        addr = ", ".join(
            v for v in (
                " ".join(filter(None, [tags.get("addr:housenumber"), tags.get("addr:street")])),
                tags.get("addr:suburb"),
                tags.get("addr:city"),
            ) if v
        )
        out.append({
            "name": name,
            "kind": _kind(tags),
            "address": addr or None,
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "website": tags.get("website") or tags.get("contact:website"),
            "opening_hours": tags.get("opening_hours"),
            "lat": plat,
            "lon": plon,
            "distance_km": round(_km(lat, lon, plat, plon), 1),
            "osm_url": f"https://www.openstreetmap.org/{el['type']}/{el['id']}",
        })
    return sorted(out, key=lambda x: x["distance_km"])


def geocode(city: str) -> tuple[float, float, str] | None:
    s = get_settings()
    r = httpx.get(
        s.nominatim_url,
        params={"q": city, "format": "json", "limit": 1},
        headers={"User-Agent": s.osm_user_agent},
        timeout=15,
    )
    r.raise_for_status()
    hits = r.json()
    if not hits:
        return None
    return float(hits[0]["lat"]), float(hits[0]["lon"]), hits[0].get("display_name", city)


def nearby(lat: float, lon: float, radius_km: int = 10) -> list[dict]:
    key = (round(lat, 2), round(lon, 2), radius_km)
    hit = _CACHE.get(key)
    if hit and time.time() - hit[0] < _TTL:
        return hit[1]
    s = get_settings()
    r = httpx.post(
        s.overpass_url,
        data={"data": _query(lat, lon, radius_km * 1000)},
        headers={"User-Agent": s.osm_user_agent},
        timeout=40,
    )
    r.raise_for_status()
    results = parse(r.json().get("elements", []), lat, lon)
    _CACHE[key] = (time.time(), results)
    return results
