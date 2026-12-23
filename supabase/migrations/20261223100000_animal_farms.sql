-- The cow, pig and goat farm are for sale: one owner each, and nobody owns more than one farm, the hen farm (table farm) counts too.
-- Each farm makes one thing (milk, truffles, wool) that waits there until its owner collects it. The tavern buys it.
-- The same numbers as RULES.pastures in site/net.js. Times are milliseconds. Nothing runs in the background. Whoever locks more than one thing
-- takes them in this order: farm, pasture, player.
create table public.pasture (
  id text primary key check (id in ('cow', 'pig', 'goat')),
  owner text unique references public.players(id) on delete set null,
  made_at bigint not null default 0,                -- what waits now was made since then
  rev integer not null default 0
);
insert into public.pasture (id) values ('cow'), ('pig'), ('goat');
alter table public.pasture enable row level security;
create policy "everyone reads the animal farms" on public.pasture for select to anon, authenticated using (true);
revoke insert, update, delete, truncate on public.pasture from anon, authenticated;
grant select on public.pasture to anon, authenticated;
alter publication supabase_realtime add table public.pasture;

alter table public.players add column goods jsonb not null default '{}';               -- milk, truffle and wool in your basket: {good: how many}

-- what each farm costs, what it makes, how many wait there at most, minutes for one, coins for one at the tavern
create function public.pasture_kinds() returns table (id text, coins int, wood int, good text, most int, minutes int, pay int) language sql immutable set search_path = public as $$
  values ('cow', 150, 25, 'milk', 4, 3, 9), ('pig', 180, 25, 'truffle', 3, 5, 16), ('goat', 120, 25, 'wool', 5, 2, 6) $$;

-- buy a farm: a level 2 home, coins and village wood. One whose owner was away for a week can be taken over, the old owner gets half the coins back.
create function public.pasture_buy(p_id text, p_secret text, p_farm text) returns public.pasture
language plpgsql security definer set search_path = public as $$
declare f public.pasture; k record;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform 1 from farm order by id for update;
  perform 1 from pasture order by id for update;
  select * into k from pasture_kinds() q where q.id = p_farm;
  if not found then raise exception 'There is no such farm'; end if;
  if exists (select 1 from farm where owner = p_id) or exists (select 1 from pasture where owner = p_id) then raise exception 'You have a farm already. One is all a farmer can manage.'; end if;
  select * into f from pasture where id = p_farm;
  if f.owner is not null and not _farmer_gone(f.owner) then raise exception 'This farm belongs to somebody already'; end if;
  perform _need_home(p_id, 2, 'The ' || p_farm || ' farm');
  update village set wood = wood - k.wood where id = 1 and wood >= k.wood;
  if not found then raise exception 'The wood workshop needs % wood', k.wood; end if;
  update players set coins = coins - k.coins, updated_at = now() where id = p_id and coins >= k.coins;
  if not found then raise exception 'You need % coins', k.coins; end if;
  update players set coins = coins + k.coins / 2 where id = f.owner;
  update pasture set owner = p_id, made_at = _now_ms(), rev = rev + 1 where id = p_farm returning * into f;
  return f;
end $$;

-- take everything that waits at your farm. Returns the farm, your goods and how many you got.
create function public.pasture_collect(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare f public.pasture; k record; n int; g jsonb;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into f from pasture where owner = p_id for update;
  if not found then raise exception 'This is not your farm'; end if;
  select * into k from pasture_kinds() q where q.id = f.id;
  n := least(k.most, greatest(0, (_now_ms() - f.made_at) / (k.minutes * 60000)))::int;
  update players set goods = case when n > 0 then _put(goods, k.good, n) else goods end, updated_at = now() where id = p_id returning goods into g;
  -- a full farm stops the clock: it goes on from now
  if n > 0 then
    update pasture set made_at = greatest(made_at, _now_ms() - k.most * k.minutes * 60000) + n * k.minutes * 60000, rev = rev + 1 where id = f.id returning * into f;
  end if;
  return jsonb_build_object('farm', to_jsonb(f), 'goods', g, 'got', n);
end $$;

-- sell your farm back: half the coins. What you carry stays yours. Returns your coins.
create function public.pasture_leave(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare f public.pasture; c int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into f from pasture where owner = p_id for update;
  if not found then raise exception 'This is not your farm'; end if;
  update players set coins = coins + (select k.coins / 2 from pasture_kinds() k where k.id = f.id), updated_at = now() where id = p_id returning coins into c;
  update pasture set owner = null, rev = rev + 1 where id = f.id;
  return c;
end $$;

-- the tavern buys all your milk, truffles and wool. Returns your coins, null if you have none.
create function public.sell_goods(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare p public.players; total int; c int;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then return null; end if;
  select coalesce(sum(e.value::int * k.pay), 0) into total from jsonb_each_text(p.goods) e join pasture_kinds() k on k.good = e.key;
  if total = 0 then return null; end if;
  update players set coins = coins + total, goods = '{}', updated_at = now() where id = p_id returning coins into c;
  return c;
end $$;

create function public.my_goods(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select goods from players where id = p_id and secret = p_secret $$;
-- the owners' names, and whether a farm is free again because its owner was away too long
create function public.pasture_owners() returns table (id text, name text, gone boolean)
language sql stable security definer set search_path = public as $$
  select f.id, p.name, _farmer_gone(p.id) from pasture f join players p on p.id = f.owner order by f.id $$;

-- the hen farm: as before, but not for somebody who has the cow, pig or goat farm
create or replace function public.farm_claim(p_id text, p_secret text) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform 1 from farm order by id for update;
  if exists (select 1 from farm where owner = p_id) then raise exception 'You are a farmer already'; end if;
  if exists (select 1 from pasture where owner = p_id) then raise exception 'You have a farm already. One is all a farmer can manage.'; end if;
  select * into f from farm where owner is null or _farmer_gone(owner) order by owner is not null, id limit 1;
  if not found then raise exception 'The island has two farmers already'; end if;
  perform _need_home(p_id, 2, 'The farm');
  update village set wood = wood - 25 where id = 1 and wood >= 25;
  if not found then raise exception 'The wood workshop needs 25 wood'; end if;
  update players set coins = coins - 120, updated_at = now() where id = p_id and coins >= 120;
  if not found then raise exception 'You need 120 coins'; end if;
  update players set coins = coins + 60 + f.jar where id = f.owner;
  update farm set owner = p_id, laid_at = _now_ms(), jar = 0, beds = default, rev = rev + 1 where id = f.id returning * into f;
  return f;
end $$;

revoke execute on function public.pasture_buy, public.pasture_collect, public.pasture_leave, public.sell_goods, public.my_goods, public.pasture_owners from public;
grant execute on function public.pasture_kinds, public.pasture_buy, public.pasture_collect, public.pasture_leave, public.sell_goods, public.my_goods, public.pasture_owners to anon, authenticated;
