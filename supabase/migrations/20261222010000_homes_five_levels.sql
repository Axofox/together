-- Homes, level 1 to 5: one home per player, upgraded on its plot with coins (yours) and wood (the village's).
-- Old 'hut' rows stay as they are; the game only draws 'home'.

alter table public.buildings add column level smallint not null default 1 check (level between 1 and 5);
alter table public.buildings drop constraint buildings_kind_check;
alter table public.buildings add constraint buildings_kind_check check (kind in ('hut', 'home'));
create unique index one_home_per_player on public.buildings (owner) where kind = 'home';

-- what each level costs, the same numbers as RULES.homes in site/net.js
create function public.home_costs() returns table (level int, coins int, wood int)
language sql immutable set search_path = public as $$
  values (1, 30, 10), (2, 60, 15), (3, 120, 25), (4, 220, 40), (5, 400, 60);
$$;

-- takes the price of one level, or stops with a reason (both updates roll back together)
create function public._pay_home(p_id text, p_level int) returns void
language plpgsql security definer set search_path = public as $$
declare c record;
begin
  select * into c from home_costs() h where h.level = p_level;
  update village set wood = wood - c.wood where village.id = 1 and wood >= c.wood;
  if not found then raise exception 'The wood workshop needs % wood', c.wood; end if;
  update players set coins = coins - c.coins, updated_at = now() where id = p_id and coins >= c.coins;
  if not found then raise exception 'You need % coins', c.coins; end if;
end $$;
revoke execute on function public._pay_home from public, anon, authenticated;

create or replace function public.build(p_id text, p_secret text, p_kind text, p_x real, p_y real, p_yaw real)
returns public.buildings
language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_kind <> 'home' then raise exception 'unknown building'; end if;
  perform 1 from village where village.id = 1 for update;                     -- one build at a time
  if exists (select 1 from buildings where owner = p_id and kind = 'home') then raise exception 'You already have a home'; end if;
  if exists (select 1 from buildings where kind = 'home' and (x - p_x) ^ 2 + (y - p_y) ^ 2 < 12.5 ^ 2) then raise exception 'Too close to another home'; end if;
  perform _pay_home(p_id, 1);
  insert into buildings (owner, kind, x, y, yaw) values (p_id, p_kind, p_x, p_y, p_yaw) returning * into b;
  return b;
end $$;

create function public.upgrade_home(p_id text, p_secret text, p_building uuid)
returns public.buildings
language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into b from buildings where id = p_building and owner = p_id and kind = 'home' for update;
  if not found then raise exception 'This is not your home'; end if;
  if b.level >= 5 then raise exception 'This home is already the finest'; end if;
  if b.done_at > now() then raise exception 'The builders are still busy'; end if;
  perform _pay_home(p_id, b.level + 1);
  update buildings set level = level + 1, done_at = now() + interval '20 seconds' where id = p_building returning * into b;
  return b;
end $$;
grant execute on function public.upgrade_home to anon, authenticated;

create or replace function public.remove_building(p_id text, p_secret text, p_building uuid)
returns integer
language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if not _me(p_id, p_secret) then return null; end if;
  delete from buildings where id = p_building and owner = p_id returning * into b;
  if not found then return null; end if;
  update players set updated_at = now(), coins = coins + case when b.kind = 'home'
    then (select sum(h.coins) / 2 from home_costs() h where h.level <= b.level) else 15 end   -- half of what you put in
  where id = p_id;
  return (select coins from players where id = p_id);
end $$;
