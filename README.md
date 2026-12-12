# Munich Events

A mobile-first event discovery PWA for Munich. GitHub Actions runs the collector every day and publishes a shared JSON event catalogue. Each visitor's saved events are stored locally on their own device.

## What is included
- Responsive event listing, search and category filters.
- Daily GitHub Actions collection job plus a manual Run workflow option.
- Shared catalogue published as `public/events.json`; no Supabase account or database required.
- Saved events stored privately in the browser on each device.
- Cached catalogue fallback for previously loaded events when temporarily offline.
- PWA manifest for adding the site to an iPhone home screen.

## First-time setup
1. Add permitted RSS/Atom event feeds to `scraper/sources.json`.
2. For each source, set a unique `id`, a name, its feed URL, one of the categories below, and `"enabled": true`.
3. Check each provider's terms, feed/API licence, robots policy and attribution requirements before enabling it.
4. In GitHub, open **Settings → Actions → General** and ensure workflows have permission to read and write repository contents (the workflow also requests `contents: write`).
5. Make the repository public (GitHub Free requires a public repository for GitHub Pages), then enable GitHub Pages under **Settings → Pages** and choose **GitHub Actions** as the build and deployment source. The `Deploy Munich Events to GitHub Pages` workflow builds and publishes the static site automatically. No Supabase credentials or frontend environment variables are needed.
6. In GitHub, open **Actions → Daily event collection → Run workflow** to test a collection manually.
7. Open `https://9tvc8b52h5-dot.github.io/Munich-events/` in iPhone Safari → Share → Add to Home Screen.

## Daily schedule
The workflow runs at 05:00 UTC. That corresponds to 06:00 in Munich during winter and 07:00 during summer time because GitHub cron schedules use UTC.

## Categories
Music & nightlife; Food & markets; Art & culture; Technology; Sports; Outdoor activities; Free events; Workshops & meetups.

## Data quality and limitations
The starter collector supports RSS/Atom feeds. It deliberately does not treat publication dates as event start dates; a feed must provide a recognisable event-start field for a date to appear. RSS fields vary, so individual providers may need a small source-specific parser. The example feed is intentionally disabled and is not a real source: the app will show an empty catalogue until real, permitted feeds are configured. The collector does not yet detect cancellations or guarantee completeness.

Saved events are local to each browser/device and are not shared between users. The event catalogue itself is shared by everyone who visits the deployed app.
