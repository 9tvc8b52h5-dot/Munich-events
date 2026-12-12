import hashlib
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import requests

ROOT = os.path.dirname(__file__)
OUT = os.path.join(ROOT, "..", "public", "events.json")
CATS = {
    "Music & nightlife", "Food & markets", "Art & culture", "Technology",
    "Sports", "Outdoor activities", "Free events", "Workshops & meetups"
}
HEADERS = {"User-Agent": "MunichEvents/1.0 (public event feed reader)"}


def local(tag):
    return tag.rsplit("}", 1)[-1].lower()


def text(node, names):
    for child in node.iter():
        if local(child.tag) in names and child.text and child.text.strip():
            return re.sub(r"\s+", " ", child.text).strip()
    return ""


def parse_date(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError):
        return None


def parse_rss(source):
    response = requests.get(source["url"], timeout=30, headers=HEADERS)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    rows = []
    for item in (node for node in root.iter() if local(node.tag) in {"item", "entry"}):
        title = text(item, {"title"})
        link = text(item, {"link"})
        if not link:
            for child in list(item):
                if local(child.tag) == "link":
                    link = child.attrib.get("href", "")
                    break
        if not title or not link:
            continue
        uid = text(item, {"guid", "id"}) or link
        starts = text(item, {"startdate", "eventstart", "eventstartdate", "dtstart", "x-start-date"})
        category = source.get("category", "Art & culture")
        rows.append({
            "id": hashlib.sha256((source["id"] + "|" + uid).encode()).hexdigest()[:24],
            "title": title,
            "description": text(item, {"description", "summary"})[:3000] or None,
            "category": category if category in CATS else "Art & culture",
            "venue": text(item, {"venue", "location"}) or None,
            "city": source.get("city", "Munich"),
            "starts_at": parse_date(starts),
            "url": link,
            "source_name": source["name"],
        })
    return rows


def parse_german_data_events(source):
    response = requests.get(source["url"], timeout=30, headers=HEADERS)
    response.raise_for_status()
    payload = response.json()

    generated_at = parse_date(payload.get("generatedAt"))
    max_age = timedelta(hours=source.get("max_age_hours", 48))
    if not generated_at or datetime.now(timezone.utc) - datetime.fromisoformat(generated_at) > max_age:
        raise RuntimeError("German Data Events JSON is older than the permitted freshness window; refusing stale listings")

    now = datetime.now(timezone.utc)
    rows = []
    for event in payload.get("events", []):
        if str(event.get("city", "")).strip().casefold() != source.get("city", "Munich").casefold():
            continue
        starts_at = parse_date(event.get("start"))
        if not starts_at or datetime.fromisoformat(starts_at) < now:
            continue

        fmt = str(event.get("format", "")).casefold()
        category = "Workshops & meetups" if fmt in {"meetup", "workshop", "networking", "webinar"} else "Technology"
        event_url = event.get("url")
        title = str(event.get("title", "")).strip()
        if not event_url or not title:
            continue

        event_id = str(event.get("id") or event_url)
        description = event.get("blurb_en") or event.get("description") or event.get("blurb_de")
        rows.append({
            "id": hashlib.sha256((source["id"] + "|" + event_id).encode()).hexdigest()[:24],
            "title": title,
            "description": str(description).strip()[:3000] or None,
            "category": category,
            "venue": event.get("venue") or None,
            "city": "Munich",
            "starts_at": starts_at,
            "all_day": bool(event.get("allDay", False)),
            "url": event_url,
            "source_name": source["name"],
        })
    return rows


def main():
    with open(os.path.join(ROOT, "sources.json"), encoding="utf-8") as file:
        sources = json.load(file).get("sources", [])

    events = []
    seen = set()
    successful_sources = 0

    for source in sources:
        if not source.get("enabled"):
            continue
        try:
            if source.get("type") == "rss":
                rows = parse_rss(source)
            elif source.get("type") == "german_data_events_json":
                rows = parse_german_data_events(source)
            else:
                print("Skipping unsupported source type:", source.get("type"))
                continue

            successful_sources += 1
            added = 0
            for row in rows:
                if not row.get("title") or not row.get("url") or row["id"] in seen:
                    continue
                events.append(row)
                seen.add(row["id"])
                added += 1
            print("Read", len(rows), "entries;", added, "unique future events from", source["name"])
        except Exception as exc:
            print("Source failed:", source.get("name"), str(exc))

    if successful_sources == 0:
        raise SystemExit("No enabled source could be collected; existing public/events.json was left unchanged.")

    events.sort(key=lambda event: (event["starts_at"] is None, event["starts_at"] or "", event["title"].lower()))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as file:
        json.dump(events, file, ensure_ascii=False, indent=2)
    print("Wrote", len(events), "events to", OUT)


if __name__ == "__main__":
    main()
