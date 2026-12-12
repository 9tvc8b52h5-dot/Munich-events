# Munich Events

A mobile-first Next.js event discovery PWA for Munich, using Supabase for event storage and a daily RSS/Atom importer.

## Included
- Responsive event listing, search and category filters.
- PWA manifest for adding the deployed site to an iPhone home screen.
- Supabase schema with public read-only access to active events.
- Python RSS/Atom importer with deduplication and upserts.
- GitHub Actions scheduled workflow and manual dispatch.

## Setup
1. Create a Supabase project at https://supabase.com.
2. Run supabase/schema.sql in the Supabase SQL Editor.
3. Set GitHub Actions repository secrets SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY. Never expose the service-role key to the browser or commit it.
4. Configure permitted RSS/Atom feeds in scraper/sources.json based on scraper/sources.example.json. Enable a source only after checking its terms, feed/API license, robots policy and attribution requirements.
5. Create .env.local with NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY for local frontend development.
6. Run npm install and npm run dev. Deploy the Next.js app to Vercel or another Node.js host with the same public environment variables.
7. After deployment over HTTPS, open the site in iPhone Safari → Share → Add to Home Screen.

## Categories
Music & nightlife; Food & markets; Art & culture; Technology; Sports; Outdoor activities; Free events; Workshops & meetups.

## Important limitations
The collector is a generic RSS/Atom importer, not a fully validated event-source integration. Many feeds publish article publication dates rather than event start dates. Add source-specific parsers for event dates, venue, ticket availability and cancellations before treating imported entries as confirmed event listings. The current workflow copies the disabled example feed config; replace that step with a secure source configuration before production use.

Map view, saved events, calendar export, notifications and richer source-specific collectors are not implemented yet. Only event listings are public; use separate user-owned tables with row-level security for future personal saved-event data.