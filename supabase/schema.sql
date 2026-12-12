create extension if not exists pgcrypto;
create table if not exists public.events(id uuid primary key default gen_random_uuid(),source_id text not null,source_name text not null,source_event_id text not null,title text not null,description text,category text not null default 'Art & culture',venue text,city text not null default 'Munich',starts_at timestamptz,ends_at timestamptz,url text,image_url text,is_free boolean not null default false,status text not null default 'active' check(status in ('active','cancelled')),first_seen_at timestamptz not null default now(),last_seen_at timestamptz not null default now(),created_at timestamptz not null default now(),unique(source_id,source_event_id));
create index if not exists events_starts_at_idx on public.events(starts_at);
create index if not exists events_category_idx on public.events(category);
alter table public.events enable row level security;
drop policy if exists "Public can read active events" on public.events;
create policy "Public can read active events" on public.events for select using(status='active');
grant select on public.events to anon,authenticated;