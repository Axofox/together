-- Picking in someone else's garden. Whatever is ripe on a bed can be taken by anyone; what the robot has put in its
-- crate is safe. The owner is told who took what, right away or when they next enter the island.
-- The list is private: the game reaches it only through garden_thefts, which checks the owner's secret.

create table island_private.garden_thefts (
  id bigint generated always as identity primary key,
  owner text not null references public.players(id) on delete cascade,
  thief text not null references public.players(id) on delete cascade,
  crop text not null,
  at timestamptz not null default now()
);
create index garden_thefts_owner on island_private.garden_thefts (owner, id);
create index garden_thefts_thief on island_private.garden_thefts (thief);
alter table island_private.garden_thefts enable row level security;
revoke all on island_private.garden_thefts from public, anon, authenticated;

-- the same as garden_pick (one ripe bed, 5 seconds of grace), but in a friend's garden and into your own basket
create function public.garden_steal(p_id text, p_secret text, p_garden uuid, p_bed int) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens; b jsonb; c record;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into g from gardens where id = p_garden for update;                   -- the garden first, then the player: the same order everywhere
  if not found then raise exception 'This garden is gone'; end if;
  if g.owner = p_id then raise exception 'This is your own garden'; end if;
  g := _tend(g, _now_ms());
  b := case when p_bed between 0 and 8 then g.beds -> p_bed end;
  select * into c from crops() where crop = b ->> 'crop';
  if not found then raise exception 'Nothing grows here'; end if;
  if (b ->> 'at')::bigint + c.minutes * 60000 > _now_ms() + 5000 then raise exception 'Not ripe yet'; end if;
  g.beds := jsonb_set(g.beds, array[p_bed::text], case when c.fruit
    then b || jsonb_build_object('at', _now_ms(), 'n', (b ->> 'n')::int + 1) else 'null'::jsonb end);
  update players set basket = _put(basket, c.crop, 1), updated_at = now() where id = p_id;
  insert into island_private.garden_thefts (owner, thief, crop) values (g.owner, p_id, c.crop);
  return _save_garden(g);
end $$;

-- Who took what from your garden, oldest first. Pass the last id you have shown to forget everything up to it.
create function public.garden_thefts(p_id text, p_secret text, p_seen bigint default 0)
returns table (id bigint, name text, crop text, at timestamptz)
language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select from public.players p where p.id = p_id and p.secret = p_secret) then return; end if;
  delete from island_private.garden_thefts t where t.owner = p_id and t.id <= p_seen;
  return query select t.id, p.name, t.crop, t.at from island_private.garden_thefts t join public.players p on p.id = t.thief
    where t.owner = p_id order by t.id limit 300;
end $$;

revoke all on function public.garden_steal, public.garden_thefts from public;
grant execute on function public.garden_steal, public.garden_thefts to anon, authenticated;
