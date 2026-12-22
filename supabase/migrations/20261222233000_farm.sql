-- The farm (Cluck & Cog): one player at a time is the farmer. The hens lay one egg a minute, twelve at most wait in the nests.
-- The tavern buys the eggs and cooks omelettes from them; for every omelette somebody else eats, two coins go into the farmer's jar.
-- The same numbers as RULES.farm in site/net.js. Times are milliseconds, like Date.now(). Nothing runs in the background.
create table public.farm (
  id smallint primary key default 1 check (id = 1),
  owner text references public.players(id) on delete set null,
  laid_at bigint not null default 0,                -- the eggs waiting now were laid since then, one a minute
  taken integer not null default 0,                 -- eggs collected so far: says which nests are full
  kitchen integer not null default 0 check (kitchen >= 0),   -- eggs in the tavern's kitchen, one for each omelette
  jar integer not null default 0 check (jar >= 0),  -- the farmer's share, paid out with the next visit
  rev integer not null default 0
);
insert into public.farm (id) values (1);
alter table public.farm enable row level security;
create policy "everyone reads the farm" on public.farm for select to anon, authenticated using (true);
revoke insert, update, delete, truncate on public.farm from anon, authenticated;
alter publication supabase_realtime add table public.farm;

alter table public.players add column eggs integer not null default 0 check (eggs >= 0);      -- in your basket, on the way to the tavern

create function public._eggs(p_laid_at bigint) returns integer language sql stable set search_path = public as $$
  select least(12, greatest(0, (_now_ms() - p_laid_at) / 60000))::int $$;

-- how long the farmer has been away; after seven days somebody else may take over
create function public._farmer_gone(p_owner text) returns boolean language sql stable security definer set search_path = public as $$
  select not exists (select 1 from players where id = p_owner and updated_at > now() - interval '7 days') $$;

-- become the farmer: 120 coins, 25 village wood. A farmer who was away too long gets half back, like one who leaves.
create function public.farm_claim(p_id text, p_secret text) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into f from farm where id = 1 for update;
  if f.owner = p_id then raise exception 'You are the farmer already'; end if;
  if f.owner is not null and not _farmer_gone(f.owner) then raise exception 'Somebody else is the farmer'; end if;
  update village set wood = wood - 25 where id = 1 and wood >= 25;
  if not found then raise exception 'The wood workshop needs 25 wood'; end if;
  update players set coins = coins - 120, updated_at = now() where id = p_id and coins >= 120;
  if not found then raise exception 'You need 120 coins'; end if;
  update players set coins = coins + 60 + f.jar where id = f.owner;
  update farm set owner = p_id, laid_at = _now_ms(), jar = 0, rev = rev + 1 where id = 1 returning * into f;
  return f;
end $$;

-- take up to p_n eggs, the oldest first, and what is in the jar (0: only the jar). Returns the farm, your eggs and your coins.
create function public.farm_collect(p_id text, p_secret text, p_n integer) returns jsonb
language plpgsql security definer set search_path = public as $$
declare f public.farm; n int; p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into f from farm where id = 1 for update;
  if f.owner is distinct from p_id then raise exception 'Only the farmer collects here'; end if;
  n := least(greatest(p_n, 0), _eggs(f.laid_at));
  update players set eggs = eggs + n, coins = coins + f.jar, updated_at = now() where id = p_id returning * into p;
  -- full nests stop the clock: it goes on from the moment one is free
  update farm set laid_at = greatest(laid_at, _now_ms() - 12 * 60000) + n * 60000, taken = taken + n, jar = 0, rev = rev + 1 where id = 1 returning * into f;
  return jsonb_build_object('farm', to_jsonb(f), 'eggs', p.eggs, 'coins', p.coins, 'got', n);
end $$;

-- give the farm up: half the coins back, and the jar. Returns your coins.
create function public.farm_leave(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare f public.farm; c int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into f from farm where id = 1 for update;
  if f.owner is distinct from p_id then raise exception 'This is not your farm'; end if;
  update players set coins = coins + 60 + f.jar, updated_at = now() where id = p_id returning coins into c;
  update farm set owner = null, jar = 0, rev = rev + 1 where id = 1;
  return c;
end $$;

-- the tavern buys all your eggs, 3 coins each, and keeps them for omelettes. Returns your coins, null without eggs.
create function public.sell_eggs(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare n int; c int;
begin
  perform 1 from farm where id = 1 for update;                              -- always the farm first, then the player: nobody waits for each other
  select eggs into n from players where id = p_id and secret = p_secret for update;
  if coalesce(n, 0) = 0 then return null; end if;
  update players set coins = coins + n * 3, eggs = 0, updated_at = now() where id = p_id returning coins into c;
  update farm set kitchen = kitchen + n, rev = rev + 1 where id = 1;
  return c;
end $$;

-- a fresh omelette: 6 coins, one egg, all your stamina back. Returns your coins, null if there is no egg or not enough coins.
create function public.buy_omelette(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare f public.farm; c int;
begin
  select * into f from farm where id = 1 for update;
  if f.kitchen < 1 then return null; end if;
  update players set coins = coins - 6, stamina = 100, stamina_at = now(), updated_at = now()
    where id = p_id and secret = p_secret and coins >= 6 returning coins into c;
  if c is null then return null; end if;
  update farm set kitchen = kitchen - 1, jar = jar + case when owner <> p_id then 2 else 0 end, rev = rev + 1 where id = 1;
  return c;
end $$;

create function public.my_eggs(p_id text, p_secret text) returns integer
language sql stable security definer set search_path = public as $$ select eggs from players where id = p_id and secret = p_secret $$;
-- the farmer's name, and whether the farm is free again because they were away too long
create function public.farmer() returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('name', p.name, 'gone', _farmer_gone(p.id)) from farm f join players p on p.id = f.owner where f.id = 1 $$;

revoke execute on function public._eggs, public._farmer_gone from public, anon, authenticated;
revoke execute on function public.farm_claim, public.farm_collect, public.farm_leave, public.sell_eggs, public.buy_omelette, public.my_eggs, public.farmer from public;
grant execute on function public.farm_claim, public.farm_collect, public.farm_leave, public.sell_eggs, public.buy_omelette, public.my_eggs, public.farmer to anon, authenticated;
