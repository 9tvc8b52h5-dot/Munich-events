# Munich Events

A mobile-first event discovery PWA for Munich. GitHub Actions runs the collector every day and publishes a shared JSON event catalogue. Each visitor's saved events are stored locally on their own device.

## What is included
- Responsive event listing, search and category filters.
- Daily GitHub Actions collection job plus a manual Run workflow option.
- Shared catalogue published as `public/events.json`; no Supabase account or database required.
- Saved events stored privately in the browser on each device.
- Cached catalogue fallback for previously loaded events when temporarily offline.
- PWA manifest for adding the site to an iPhone home screen.

## Event sources and test coverage
The initial pilot uses the public German Data Events JSON feed for Munich AI/data meetups, workshops, networking and conferences:
- Feed: https://germandataevents.com/events.json
- Reuse terms: https://germandataevents.com/data/
- Listings link to their individual German Data Events pages as required by that source.
- Only exact-city Munich entries with a real future start timestamp are imported. The collector does not infer an event date from a publication date.
- The collector checks the feed's generated timestamp and rejects data older than 48 hours. If every enabled source fails, it leaves the existing catalogue untouched rather than publishing an empty list.

This is deliberately a small first test, not full coverage of Munich nightlife, food, arts, sports or outdoor activities. More sources will be added only after their feed/API terms and attribution requirements are checked. Eventsimple's API is technically accessible, but its published fair-use terms prohibit making and redistributing complete copies of its event inventory, so it is not used as a bulk catalogue source.

## Setup and operations
1. Review permitted feeds/APIs and add them to `scraper/sources.json`.
2. Each source needs a unique `id`, name, URL, supported type, and `"enabled": true`.
3. Check each provider's terms, feed/API licence, robots policy and attribution requirements before enabling it.
4. In GitHub, open **Settings → Actions → General** and ensure workflows have permission to read and write repository contents (the workflow also requests `contents: write`).
5. GitHub Pages should use **Settings → Pages → Source: GitHub Actions**.
6. Changes to `scraper/` automatically trigger a collection run. You can also use **Actions → Daily event collection → Run workflow**.
7. Open `https://9tvc8b52h5-dot.github.io/Munich-events/` in iPhone Safari → Share → Add to Home Screen.

## Daily schedule
The workflow runs at 05:00 UTC. That corresponds to 06:00 in Munich during winter and 07:00 during summer time because GitHub cron schedules use UTC.

## Categories
Music & nightlife; Food & markets; Art & culture; Technology; Sports; Outdoor activities; Free events; Workshops & meetups.

## Data quality and limitations
The collector supports RSS/Atom feeds and the German Data Events JSON format. RSS event dates are only populated when a feed supplies a recognisable event-start field; publication dates are never substituted. Individual providers may need a source-specific parser. The collector does not yet detect cancellations independently or guarantee completeness.

Saved events are local to each browser/device and are not shared between users. The event catalogue itself is shared by everyone who visits the deployed app.


## Event coverage policy
- **Next 14 days:** broad discovery from permitted event feeds, including smaller concerts, nightlife, markets, exhibitions, talks, meetups, workshops and sports.
- **Beyond 14 days:** curated major highlights only. The initial 2027 list is seeded from the Tourismus Initiative München highlights calendar and linked to organiser pages where available.
- The collector only imports exact Munich city results from the short-term feeds; it does not silently widen the area to all of Bavaria.
- Eventsimple is queried only for the rolling 14-day window (not its complete inventory). The collector makes one request per daily run, stores a partial date-filtered subset, omits descriptions because entry-level text licences can vary, links to the original organiser URL, and displays the required “Data: Eventsimple” attribution with a link. Its terms require no more than one request per second, at least 15 minutes of caching, and prohibit copying/redistributing the complete inventory.
- German Data Events explicitly permits reuse in apps and asks that each reused listing link to its event page. Its feed is checked for freshness before import.
- Long-range major events are maintained in `scraper/major-events.json`; dates without confirmation are not added as fixed events.

## Source references
- German Data Events reuse terms and feed schema: https://germandataevents.com/en/data/
- Eventsimple API, endpoints and fair-use terms: https://eventsimple.de/api
- Tourismus Initiative München 2027 highlights: https://tim-muenchen.de/highlights/
