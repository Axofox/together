-- Fairness and prices. The same numbers as RULES in site/net.js.
-- Trees: every kind pays its own price, an oak needs an axe, and trees grow back faster when more friends are on the island.
-- Homes: the upper levels cost more, and the robots ask for a home. Pip sows from your own seeds.

-- ---------------------------------------------------------------- trees
alter table public.players add column log text;                         -- the kind of wood in your hands (null: unknown, pays 5)
alter table public.cut_trees add column regrow_at timestamptz;
update public.cut_trees set regrow_at = cut_at + interval '20 minutes';
alter table public.cut_trees alter column regrow_at set not null;

create function public.tree_pay(p_wood text) returns integer language sql immutable set search_path = public as $$
  select case p_wood when 'oak' then 8 when 'birch' then 6 else 5 end $$;

-- 20 minutes for one player, shared by everyone here (a game that is open saves its place every 5 seconds), at least 2
create or replace function public.tree_regrow() returns interval language sql stable set search_path = public as $$
  select greatest(interval '2 minutes', interval '20 minutes' / greatest(1, count(*))) from players where updated_at > now() - interval '1 minute' $$;

-- which wood a tree of the published Studio island gives; its number is its place among the trees there. Same as KINDS in site/trees.js
create function public.tree_wood(p_tree integer) returns text language sql stable security definer set search_path = public as $$
  select case when kind ~ '^(oak_|beech_B)' then 'oak' when kind ~ '^beech_' then 'apple' when kind ~ '^birch_' then 'birch' else 'pine' end
  from (select o ->> 'type' as kind from island_edits, jsonb_array_elements(state -> 'objects') with ordinality e(o, i)
        where slot = 'live' and o ->> 'type' ~ '^(oak|beech|birch|pine)_[A-D](_young|_sapling)?$'
        order by i offset greatest(p_tree, 0) limit 1) t $$;

create or replace function public.chop_tree(p_id text, p_secret text, p_tree integer)
returns boolean language plpgsql security definer set search_path = public as $$
declare wood text;
begin
  if not _me(p_id, p_secret) then return false; end if;
  if (select carrying from players where id = p_id) is not null then return false; end if;
  wood := tree_wood(p_tree);
  if wood = 'oak' and not exists (select 1 from players where id = p_id and 'axe' = any(tools)) then return false; end if;
  insert into cut_trees (tree, cut_at, cut_by, regrow_at) values (p_tree, now(), p_id, now() + tree_regrow())
  on conflict (tree) do update set cut_at = excluded.cut_at, cut_by = excluded.cut_by, regrow_at = excluded.regrow_at
    where cut_trees.regrow_at <= now();
  if not found then return false; end if;
  update players set carrying = 'wood', log = wood, updated_at = now() where id = p_id;
  return true;
end $$;

create function public.my_log(p_id text, p_secret text) returns text
language sql stable security definer set search_path = public as $$ select log from players where id = p_id and secret = p_secret $$;

-- a delivery is two logs when Lug walks with you: twice the coins, twice the wood
create or replace function public.deliver(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare logs int; left_over int;
begin
  update players set carrying = null, log = null, coins = coins + tree_pay(log) * case when 'lug' = any(robots) then 2 else 1 end, updated_at = now()
    where id = p_id and secret = p_secret and carrying = 'wood'
    returning case when 'lug' = any(robots) then 2 else 1 end, coins into logs, left_over;
  if not found then return null; end if;
  update village set wood = wood + logs where village.id = 1;
  return left_over;
end $$;

-- ---------------------------------------------------------------- homes
-- paid: the coins that went into this home, so taking it down gives back half of what you really paid
alter table public.buildings add column paid integer not null default 30;
update public.buildings set paid = case level when 1 then 30 when 2 then 90 when 3 then 210 when 4 then 430 else 830 end;

create or replace function public.home_costs() returns table (level int, coins int, wood int)
language sql immutable set search_path = public as $$
  values (1, 30, 10), (2, 90, 20), (3, 250, 40), (4, 700, 80), (5, 1600, 140);
$$;

create or replace function public.upgrade_home(p_id text, p_secret text, p_building uuid)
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
  update buildings set level = level + 1, done_at = now() + interval '20 seconds',
    paid = paid + (select h.coins from home_costs() h where h.level = b.level + 1) where id = p_building returning * into b;
  return b;
end $$;

create or replace function public.remove_building(p_id text, p_secret text, p_building uuid)
returns integer
language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if not _me(p_id, p_secret) then return null; end if;
  delete from buildings where id = p_building and owner = p_id returning * into b;
  if not found then return null; end if;
  update players set updated_at = now(), coins = coins + b.paid / 2 where id = p_id;       -- half of what you put in
  return (select coins from players where id = p_id);
end $$;

create function public._need_home(p_id text, p_level int, p_name text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from buildings where owner = p_id and kind = 'home' and level >= p_level) then
    raise exception '% needs a home of level %', p_name, p_level;
  end if;
end $$;

-- ---------------------------------------------------------------- robots
create or replace function public.buy_robot(p_id text, p_secret text, p_robot text) returns integer
language plpgsql security definer set search_path = public as $$
declare price int := case p_robot when 'glim' then 60 when 'lug' then 300 end; left_over int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The robot store does not sell that'; end if;
  perform 1 from players where id = p_id and not (p_robot = any(robots)) for update;
  if not found then raise exception 'This robot already lives with you'; end if;
  if p_robot = 'lug' then perform _need_home(p_id, 3, 'Lug'); end if;
  perform _pay_coins(p_id, price);
  update players set robots = array_append(robots, p_robot), updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

-- ---------------------------------------------------------------- Pip
-- With a robot, your vegetable seeds are kept with the garden, so every screen can work out what the robot sows.
alter table public.gardens add column seeds jsonb not null default '{}';

create function public._take(p jsonb, p_crop text, p_n int) returns jsonb language sql immutable set search_path = public as $$
  select case when (p ->> p_crop)::int > p_n then _put(p, p_crop, -p_n) else p - p_crop end $$;

-- the robot picks whatever was ripe first. Its crate has room for 12 vegetables and 6 fruits.
-- It sows a vegetable again if there is a seed, else the bed stays empty; fruit grows again by itself. Same rules as tend() in site/net.js
create or replace function public._tend(g public.gardens, p_now bigint) returns public.gardens
language plpgsql stable set search_path = public as $$
declare veg int; fru int; b record; crop text;
begin
  if g.robot_at is null then return g; end if;
  select 12 - coalesce(sum(k.value::int) filter (where not c.fruit), 0), 6 - coalesce(sum(k.value::int) filter (where c.fruit), 0) into veg, fru
    from jsonb_each_text(g.crate) k join crops() c on c.crop = k.key;
  loop
    select (e.i - 1)::int as i, e.v, c.fruit, greatest((e.v ->> 'at')::bigint + c.minutes * 60000, g.robot_at) as ready into b
      from jsonb_array_elements(g.beds) with ordinality e(v, i) join crops() c on c.crop = e.v ->> 'crop'
      where case when c.fruit then fru > 0 else veg > 0 end
      order by ready, e.i limit 1;
    exit when not found or b.ready > p_now;
    crop := b.v ->> 'crop';
    g.crate := _put(g.crate, crop, 1);
    if b.fruit then fru := fru - 1; else veg := veg - 1; end if;
    if b.fruit or coalesce((g.seeds ->> crop)::int, 0) > 0 then
      if not b.fruit then g.seeds := _take(g.seeds, crop, 1); end if;
      g.beds := jsonb_set(g.beds, array[b.i::text], b.v || jsonb_build_object('at', b.ready, 'n', (b.v ->> 'n')::int + 1));
    else
      g.beds := jsonb_set(g.beds, array[b.i::text], 'null'::jsonb);
    end if;
  end loop;
  return g;
end $$;

create or replace function public._save_garden(g public.gardens) returns public.gardens
language sql security definer set search_path = public as $$
  update gardens set beds = g.beds, robot_at = g.robot_at, crate = g.crate, seeds = g.seeds, rev = rev + 1 where id = g.id returning *;
$$;

create or replace function public.buy_seeds(p_id text, p_secret text, p_item text, p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare s jsonb; price int; is_fruit boolean := true; g public.gardens;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if exists (select 1 from gardens where owner = p_id) then g := _my_garden(p_id, p_secret); end if;       -- the garden first, then the player: the same order everywhere
  select shed into s from players where id = p_id for update;
  if p_item = 'plot' then
    if p_n is distinct from 1 or s ? 'plot' or g.id is not null then raise exception 'One garden is enough for one gardener'; end if;
    price := 20;
  else
    select seed, fruit into price, is_fruit from crops() where crop = p_item;
    if not found or p_n is null or p_n not between 1 and 99 then raise exception 'The greenhouse does not sell that'; end if;
  end if;
  perform _pay_coins(p_id, price * p_n);
  if g.robot_at is not null and not is_fruit then
    g.seeds := _put(g.seeds, p_item, p_n);
    perform _save_garden(g);
  else
    update players set shed = _put(shed, p_item, p_n), updated_at = now() where id = p_id returning shed into s;
  end if;
  return s;
end $$;

create or replace function public.garden_plant(p_id text, p_secret text, p_beds int[], p_crop text) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret); c record; i int; n int := coalesce(cardinality(p_beds), 0);
begin
  select * into c from crops() where crop = p_crop;
  if not found or n = 0 then raise exception 'Pick a seed first'; end if;
  foreach i in array p_beds loop
    if i is null or i < 0 or i > 8 or (i > 5) <> c.fruit then raise exception 'That does not grow in this bed'; end if;
    if jsonb_typeof(g.beds -> i) <> 'null' then raise exception 'Something grows here already'; end if;
    g.beds := jsonb_set(g.beds, array[i::text], jsonb_build_object('crop', p_crop, 'at', _now_ms(), 'n', 0));
  end loop;
  if g.robot_at is not null and not c.fruit then
    if coalesce((g.seeds ->> p_crop)::int, 0) < n then raise exception 'You have no seeds left. The greenhouse sells them.'; end if;
    g.seeds := _take(g.seeds, p_crop, n);
  elsif not _use_shed(p_id, p_crop, n) then raise exception 'You have no seeds left. The greenhouse sells them.';
  end if;
  return _save_garden(g);
end $$;

create or replace function public.garden_robot(p_id text, p_secret text) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret);
begin
  if g.robot_at is not null then raise exception 'You already have a robot'; end if;
  perform _need_home(p_id, 2, 'Pip');
  perform _pay_coins(p_id, 150);
  select coalesce(jsonb_object_agg(e.key, e.value), '{}') into g.seeds from players p, jsonb_each(p.shed) e join crops() c on c.crop = e.key where p.id = p_id and not c.fruit;
  update players set shed = shed - array(select jsonb_object_keys(g.seeds)) where id = p_id;
  g.robot_at := _now_ms();
  return _save_garden(g);
end $$;

create or replace function public.garden_remove(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare g public.gardens; left_over int; c record;
begin
  g := garden_empty(p_id, p_secret);
  delete from gardens where id = g.id;
  for c in select key, value::int as n from jsonb_each_text(g.seeds) loop
    update players set shed = _put(shed, c.key, c.n) where id = p_id;                     -- the seeds go back into your shed
  end loop;
  update players set coins = coins + 10 + case when g.robot_at is null then 0 else 75 end, updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

-- robots that are already at work get the seeds their owners have
update public.gardens g set seeds = coalesce((select jsonb_object_agg(e.key, e.value) from players p, jsonb_each(p.shed) e join crops() c on c.crop = e.key where p.id = g.owner and not c.fruit), '{}')
  where robot_at is not null;
update public.players p set shed = p.shed - array(select jsonb_object_keys(g.seeds) from gardens g where g.owner = p.id)
  where exists (select 1 from gardens g where g.owner = p.id and g.robot_at is not null);

revoke execute on function public._need_home, public._take, public.tree_regrow, public.tree_wood from public, anon, authenticated;
grant execute on function public.my_log, public.tree_pay to anon, authenticated;
