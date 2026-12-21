-- Island Studio edits live in the database: the Studio saves the 'draft' row as you work,
-- Publish copies it to 'live', which everyone can read (the game loads it).
create or replace function public.is_studio_developer() returns boolean
  language sql stable security definer set search_path = '' as
$$ select exists (select 1 from public.studio_developers where user_id = (select auth.uid())) $$;
revoke all on function public.is_studio_developer() from public, anon;
grant execute on function public.is_studio_developer() to authenticated;

create table public.island_edits (
  slot text primary key check (slot in ('draft', 'live')),
  state jsonb not null,
  updated_at timestamptz not null default now(),
  updated_by uuid references auth.users(id) on delete set null
);
alter table public.island_edits enable row level security;
revoke all on public.island_edits from anon, authenticated;
grant select on public.island_edits to anon, authenticated;
grant insert, update on public.island_edits to authenticated;

create policy island_live_read on public.island_edits
  for select to anon, authenticated using (slot = 'live');
create policy island_dev_read on public.island_edits
  for select to authenticated using ((select public.is_studio_developer()));
create policy island_dev_write_draft on public.island_edits
  for insert to authenticated with check (slot = 'draft' and (select public.is_studio_developer()));
create policy island_dev_update_draft on public.island_edits
  for update to authenticated using (slot = 'draft' and (select public.is_studio_developer()))
  with check (slot = 'draft' and (select public.is_studio_developer()));

-- Publish: the draft becomes the live island. Only Studio developers.
create or replace function public.publish_island() returns timestamptz
  language plpgsql security definer set search_path = '' as
$$
declare d public.island_edits;
begin
  if not public.is_studio_developer() then raise exception 'not a studio developer'; end if;
  select * into d from public.island_edits where slot = 'draft';
  if not found then raise exception 'no draft to publish'; end if;
  insert into public.island_edits (slot, state, updated_at, updated_by)
    values ('live', d.state, now(), auth.uid())
    on conflict (slot) do update set state = excluded.state, updated_at = excluded.updated_at, updated_by = excluded.updated_by;
  return now();
end $$;
revoke all on function public.publish_island() from public, anon;
grant execute on function public.publish_island() to authenticated;
