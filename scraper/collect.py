import hashlib
import json
import os
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(__file__)
OUT = os.path.join(ROOT, "..", "public", "events.json")
BERLIN = ZoneInfo("Europe/Berlin")
CATEGORIES = {
    "Music & nightlife", "Food & markets", "Art & culture", "Technology",
    "Sports", "Outdoor activities", "Free events", "Workshops & meetups"
}
HEADERS = {"User-Agent": "MunichEvents/1.0 (+https://9tvc8b52h5-dot.github.io/Munich-events/)"}


def parse_date(value):
    if not value:
        return None
    try:
        if isinstance(value, date) and not isinstance(value, datetime):
            return datetime.combine(value, datetime.min.time(), BERLIN).isoformat()
        raw = str(value).strip()
        if len(raw) == 10:
            return datetime.combine(date.fromisoformat(raw), datetime.min.time(), BERLIN).isoformat()
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=BERLIN)
        return dt.astimezone(BERLIN).isoformat()
    except (TypeError, ValueError):
        return None


def stable_id(source_id, event_id):
    return hashlib.sha256((source_id + "|" + str(event_id)).encode()).hexdigest()[:24]


def category_for_eventsimple(event):
    if event.get("free"):
        return "Free events"
    key = str(event.get("category", "")).lower()
    mapping = {
        "konzert": "Music & nightlife", "festival": "Music & nightlife",
        "party": "Music & nightlife", "theater": "Art & culture",
        "kunst": "Art & culture", "film": "Art & culture",
        "vortrag": "Workshops & meetups", "markt": "Food & markets",
        "stadtfest": "Food & markets", "sport": "Sports",
        "familie": "Outdoor activities", "essen": "Food & markets",
        "messe": "Technology", "sonstiges": "Art & culture"
    }
    return mapping.get(key, "Art & culture")


def include_in_near_term(starts_at, ends_at, all_day, start_day, end_day, now):
    start_dt = datetime.fromisoformat(starts_at)
    end_dt = datetime.fromisoformat(ends_at) if ends_at else None
    overlaps_window = start_day <= start_dt.date() <= end_day or (
        end_dt is not None and start_dt.date() < start_day <= end_dt.date()
    )
    if not overlaps_window:
        return False
    if all_day:
        return (end_dt.date() if end_dt else start_dt.date()) >= now.date()
    return start_dt >= now or (end_dt is not None and end_dt >= now)


def parse_eventsimple(source, start_day, end_day):
    params = {
        "from": start_day.isoformat(),
        "to": end_day.isoformat(),
        "city": "München",
        "country": "DE",
        "limit": 2000,
    }
    response = requests.get(source["url"], params=params, timeout=45, headers=HEADERS)
    response.raise_for_status()
    payload = response.json()
    rows = []
    for event in payload.get("events", []):
        if str(event.get("city", "")).strip().casefold() not in {"munich", "münchen"}:
            continue
        starts_at = parse_date(event.get("starts_at") or event.get("start_date"))
        if not starts_at:
            continue
        ends_at = parse_date(event.get("ends_at") or event.get("end_date"))
        all_day = bool(event.get("all_day", False))
        if not include_in_near_term(starts_at, ends_at, all_day, start_day, end_day, datetime.now(BERLIN)):
            continue
        title = str(event.get("title", "")).strip()
        organiser_url = event.get("url")
        if not title or not organiser_url:
            continue
        rows.append({
            "id": stable_id(source["id"], event.get("id") or organiser_url),
            "title": title,
            # Event descriptions are intentionally omitted; individual entries may carry different licences.
            "description": None,
            "category": category_for_eventsimple(event),
            "venue": event.get("venue") or None,
            "city": "Munich",
            "starts_at": starts_at,
            "ends_at": ends_at,
            "all_day": all_day,
            "url": organiser_url,
            "source_name": "Data: Eventsimple",
            "source_url": "https://eventsimple.de",
            "tier": "near_term",
        })
    print("Eventsimple reports", payload.get("total", len(rows)), "matching records; imported", len(rows), "Munich events for the 14-day window")
    return rows


def parse_german_data_events(source, start_day, end_day):
    response = requests.get(source["url"], timeout=30, headers=HEADERS)
    response.raise_for_status()
    payload = response.json()
    last_scan = parse_date(payload.get("lastScan"))
    if not last_scan or datetime.now(BERLIN) - datetime.fromisoformat(last_scan) > timedelta(hours=source.get("max_age_hours", 48)):
        raise RuntimeError("German Data Events feed is older than its 48-hour freshness limit")

    rows = []
    for event in payload.get("events", []):
        city = str(event.get("city", "")).strip().casefold()
        if city != "munich":
            continue
        starts_at = parse_date(event.get("start"))
        if not starts_at:
            continue
        ends_at = parse_date(event.get("end"))
        all_day = bool(event.get("allDay", False))
        if not include_in_near_term(starts_at, ends_at, all_day, start_day, end_day, datetime.now(BERLIN)):
            continue
        fmt = str(event.get("format", "")).casefold()
        category = "Free events" if event.get("free") else {
            "meetup": "Workshops & meetups", "workshop": "Workshops & meetups",
            "networking": "Technology", "webinar": "Technology",
            "conference": "Technology"
        }.get(fmt, "Technology")
        title = str(event.get("title", "")).strip()
        event_url = event.get("url")
        if not title or not event_url:
            continue
        rows.append({
            "id": stable_id(source["id"], event.get("id") or event_url),
            "title": title,
            "description": (event.get("blurb_en") or event.get("description") or "")[:3000] or None,
            "category": category,
            "venue": event.get("venue") or None,
            "city": "Munich",
            "starts_at": starts_at,
            "ends_at": ends_at,
            "all_day": all_day,
            "url": event_url,
            "source_name": "German Data Events",
            "source_url": "https://germandataevents.com/en/data/",
            "tier": "near_term",
        })
    print("Imported", len(rows), "German Data Events listings for the 14-day window")
    return rows


def load_major_events(start_day, end_day):
    path = os.path.join(ROOT, "major-events.json")
    with open(path, encoding="utf-8") as file:
        records = json.load(file).get("events", [])
    rows = []
    for event in records:
        starts_at = parse_date(event.get("starts_at"))
        if not starts_at or datetime.fromisoformat(starts_at).date() < start_day:
            continue
        if not event.get("major") or not event.get("title") or not event.get("url"):
            continue
        event = dict(event)
        event["starts_at"] = starts_at
        event["ends_at"] = parse_date(event.get("ends_at"))
        event["tier"] = "near_term" if datetime.fromisoformat(starts_at).date() <= end_day else "major"
        rows.append(event)
    return rows


def main():
    today = datetime.now(BERLIN).date()
    horizon = today + timedelta(days=13)
    with open(os.path.join(ROOT, "sources.json"), encoding="utf-8") as file:
        sources = json.load(file).get("sources", [])

    events = []
    seen = set()
    successes = 0
    for source in sources:
        if not source.get("enabled"):
            continue
        try:
            kind = source.get("type")
            if kind == "eventsimple_json":
                rows = parse_eventsimple(source, today, horizon)
            elif kind == "german_data_events_json":
                rows = parse_german_data_events(source, today, horizon)
            else:
                print("Skipping unsupported source type:", kind)
                continue
            successes += 1
            for event in rows:
                if event["id"] not in seen:
                    events.append(event)
                    seen.add(event["id"])
        except Exception as exc:
            print("Source failed:", source.get("name"), str(exc))

    if successes == 0:
        raise SystemExit("No enabled source succeeded; existing public/events.json was left unchanged.")

    seen_keys = {
        (e.get("title", "").strip().casefold(), (e.get("starts_at") or "")[:10], (e.get("venue") or "").strip().casefold())
        for e in events
    }
    for event in load_major_events(today, horizon):
        key = (event.get("title", "").strip().casefold(), (event.get("starts_at") or "")[:10], (event.get("venue") or "").strip().casefold())
        if event["id"] not in seen and key not in seen_keys:
            events.append(event)
            seen.add(event["id"])
            seen_keys.add(key)

    events.sort(key=lambda e: (e.get("tier") != "near_term", e.get("starts_at") or "", e.get("title", "").lower()))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as file:
        json.dump(events, file, ensure_ascii=False, indent=2)
    print("Published", len(events), "events (14-day broad window plus curated major events).")


if __name__ == "__main__":
    main()
