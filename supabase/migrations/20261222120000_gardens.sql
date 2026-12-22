-- Gardens: one per player. Six vegetable beds (0 to 5) and three fruit beds (6 to 8), a harvest basket, and a robot that picks.
-- Times are milliseconds since 1970, the same as Date.now() in the game.
-- Nothing runs in the background: _tend works out what the robot has done since the last visit. Same rules as tend() in site/net.js.

create table public.gardens (
  id uuid primary key default gen_random_uuid(),
  owner text not null unique references public.players(id) on delete cascade,
  x real not null, y real not null, yaw real not null default 0,
  beds jsonb not null default '[null,null,null,null,null,null,null,null,null]',  -- {crop, at (sown or last picked), n (times picked)}
  robot_at bigint,                                  -- null: no robot. Else: the robot can work from this moment on
  crate jsonb not null default '{}',                -- what the robot picked, {crop: count}
  rev integer not null default 0,
  created_at timestamptz not null default now()
);
alter table public.gardens enable row level security;
create policy "everyone reads gardens" on public.gardens for select to anon, authenticated using (true);
revoke insert, update, delete, truncate on public.gardens from anon, authenticated;
alter publication supabase_realtime add table public.gardens;

alter table public.players add column basket jsonb not null default '{}';        -- what you carry to the tavern, {crop: count}

alter table public.players add column shed jsonb not null default '{}';          -- bought at the greenhouse and not used yet, {crop: seeds} and {plot: 1}

-- the same numbers as RULES.garden.crops in site/net.js
create function public.crops() returns table (crop text, seed int, pay int, minutes int, fruit boolean)
language sql immutable set search_path = public as $$
  values ('carrot', 1, 3, 3, false), ('beet', 2, 5, 6, false), ('cabbage', 2, 7, 10, false),
         ('tomato', 3, 10, 15, false), ('corn', 4, 14, 25, false), ('pumpkin', 6, 22, 45, false), ('burger', 8, 28, 60, false),
         ('strawberry', 10, 4, 10, true), ('apple', 20, 8, 20, true), ('grape', 30, 14, 40, true);
$$;

create function public._now_ms() returns bigint language sql stable set search_path = public as $$ select (extract(epoch from now()) * 1000)::bigint $$;
create function public._count(p jsonb) returns int language sql immutable set search_path = public as $$ select coalesce(sum(value::int), 0)::int from jsonb_each_text(p) $$;
create function public._put(p jsonb, p_crop text, p_n int) returns jsonb language sql immutable set search_path = public as $$
  select case when p_n = 0 then p else jsonb_set(p, array[p_crop], to_jsonb(coalesce((p ->> p_crop)::int, 0) + p_n)) end $$;

-- the robot picks whatever was ripe first, keeps a seed and sows it again, until the crate (18) is full
create function public._tend(g public.gardens, p_now bigint) returns public.gardens
language plpgsql stable set search_path = public as $$
declare room int; b record;
begin
  if g.robot_at is null then return g; end if;
  room := 18 - _count(g.crate);
  while room > 0 loop
    select (e.i - 1)::int as i, e.v, greatest((e.v ->> 'at')::bigint + c.minutes * 60000, g.robot_at) as ready into b
      from jsonb_array_elements(g.beds) with ordinality e(v, i) join crops() c on c.crop = e.v ->> 'crop'
      order by ready, e.i limit 1;
    exit when not found or b.ready > p_now;
    g.crate := _put(g.crate, b.v ->> 'crop', 1);
    g.beds := jsonb_set(g.beds, array[b.i::text], b.v || jsonb_build_object('at', b.ready, 'n', (b.v ->> 'n')::int + 1));
    room := room - 1;
  end loop;
  return g;
end $$;

-- your garden, locked and up to date
create function public._my_garden(p_id text, p_secret text) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into g from gardens where owner = p_id for update;
  if not found then raise exception 'You have no garden yet'; end if;
  return _tend(g, _now_ms());
end $$;
create function public._save_garden(g public.gardens) returns public.gardens
language sql security definer set search_path = public as $$
  update gardens set beds = g.beds, robot_at = g.robot_at, crate = g.crate, rev = rev + 1 where id = g.id returning *;
$$;
create function public._pay_coins(p_id text, p_coins int) returns void
language plpgsql security definer set search_path = public as $$
begin
  update players set coins = coins - p_coins, updated_at = now() where id = p_id and coins >= p_coins;
  if not found then raise exception 'You need % coins', p_coins; end if;
end $$;

-- the greenhouse: p_n seeds of a crop, or one garden plot ('plot', 20 coins). Returns what you have now
create function public.buy_seeds(p_id text, p_secret text, p_item text, p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare s jsonb; price int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select shed into s from players where id = p_id for update;
  if p_item = 'plot' then
    if p_n is distinct from 1 or s ? 'plot' or exists (select 1 from gardens where owner = p_id) then raise exception 'One garden is enough for one gardener'; end if;
    price := 20;
  else
    select seed into price from crops() where crop = p_item;
    if not found or p_n is null or p_n not between 1 and 99 then raise exception 'The greenhouse does not sell that'; end if;
  end if;
  perform _pay_coins(p_id, price * p_n);
  update players set shed = _put(shed, p_item, p_n), updated_at = now() where id = p_id returning shed into s;
  return s;
end $$;
create function public._use_shed(p_id text, p_item text, p_n int) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  update players set shed = case when (shed ->> p_item)::int = p_n then shed - p_item else _put(shed, p_item, -p_n) end, updated_at = now()
    where id = p_id and (shed ->> p_item)::int >= p_n;
  return found;
end $$;

-- place the plot you bought; the fence takes 5 village wood
create function public.garden_make(p_id text, p_secret text, p_x real, p_y real, p_yaw real) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform 1 from village where village.id = 1 for update;                        -- one build at a time
  if exists (select 1 from gardens where owner = p_id) then raise exception 'You already have a garden'; end if;
  if exists (select 1 from buildings where kind = 'home' and (x - p_x) ^ 2 + (y - p_y) ^ 2 < 81) then raise exception 'Too close to a home'; end if;
  if exists (select 1 from gardens where (x - p_x) ^ 2 + (y - p_y) ^ 2 < 81) then raise exception 'Too close to another garden'; end if;
  if not _use_shed(p_id, 'plot', 1) then raise exception 'Buy a garden plot at the greenhouse first'; end if;
  update village set wood = wood - 5 where village.id = 1 and wood >= 5;
  if not found then raise exception 'The wood workshop needs 5 wood'; end if;
  insert into gardens (owner, x, y, yaw) values (p_id, p_x, p_y, p_yaw) returning * into g;
  return g;
end $$;

-- sow one crop in one or more empty beds, one seed from your shed for each
create function public.garden_plant(p_id text, p_secret text, p_beds int[], p_crop text) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret); c record; i int;
begin
  select * into c from crops() where crop = p_crop;
  if not found or coalesce(cardinality(p_beds), 0) = 0 then raise exception 'Pick a seed first'; end if;
  foreach i in array p_beds loop
    if i is null or i < 0 or i > 8 or (i > 5) <> c.fruit then raise exception 'That does not grow in this bed'; end if;
    if jsonb_typeof(g.beds -> i) <> 'null' then raise exception 'Something grows here already'; end if;
    g.beds := jsonb_set(g.beds, array[i::text], jsonb_build_object('crop', p_crop, 'at', _now_ms(), 'n', 0));
  end loop;
  if not _use_shed(p_id, p_crop, cardinality(p_beds)) then raise exception 'You have no seeds left. The greenhouse sells them.'; end if;
  return _save_garden(g);
end $$;

-- pick a ripe bed by hand (5 seconds of grace: clocks differ a little). Vegetables are gone then, fruit grows again
create function public.garden_pick(p_id text, p_secret text, p_bed int) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret); b jsonb := case when p_bed between 0 and 8 then g.beds -> p_bed end; c record;
begin
  select * into c from crops() where crop = b ->> 'crop';
  if not found then raise exception 'Nothing grows here'; end if;
  if (b ->> 'at')::bigint + c.minutes * 60000 > _now_ms() + 5000 then raise exception 'Not ripe yet'; end if;
  g.beds := jsonb_set(g.beds, array[p_bed::text], case when c.fruit
    then b || jsonb_build_object('at', _now_ms(), 'n', (b ->> 'n')::int + 1) else 'null'::jsonb end);
  update players set basket = _put(basket, c.crop, 1), updated_at = now() where id = p_id;
  return _save_garden(g);
end $$;

-- clear a bed for something else: nothing back
create function public.garden_clear(p_id text, p_secret text, p_bed int) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret);
begin
  if p_bed is null or p_bed not between 0 and 8 then raise exception 'Nothing grows here'; end if;
  g.beds := jsonb_set(g.beds, array[p_bed::text], 'null'::jsonb);
  return _save_garden(g);
end $$;

-- take what the robot picked; it goes on working from now
create function public.garden_empty(p_id text, p_secret text) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret); c record;
begin
  for c in select key, value::int as n from jsonb_each_text(g.crate) loop
    update players set basket = _put(basket, c.key, c.n), updated_at = now() where id = p_id;
  end loop;
  g.crate := '{}';
  if g.robot_at is not null then g.robot_at := _now_ms(); end if;
  return _save_garden(g);
end $$;

create function public.garden_robot(p_id text, p_secret text) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens := _my_garden(p_id, p_secret);
begin
  if g.robot_at is not null then raise exception 'You already have a robot'; end if;
  perform _pay_coins(p_id, 150);
  g.robot_at := _now_ms();
  return _save_garden(g);
end $$;

-- the tavern kitchen buys everything in your basket; returns your coins
create function public.sell_harvest(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare total int; left_over int; b jsonb;
begin
  if not _me(p_id, p_secret) then return null; end if;
  select basket into b from players where id = p_id for update;
  select coalesce(sum(e.value::int * c.pay), 0) into total from jsonb_each_text(b) e join crops() c on c.crop = e.key;
  if total = 0 then return null; end if;
  update players set coins = coins + total, basket = '{}', updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

-- half the price of the garden and of the robot back; the crate goes into your basket
create function public.garden_remove(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare g public.gardens; left_over int;
begin
  g := garden_empty(p_id, p_secret);
  delete from gardens where id = g.id;
  update players set coins = coins + 10 + case when g.robot_at is null then 0 else 75 end, updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

create function public.my_shed(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select shed from players where id = p_id and secret = p_secret $$;
create function public.my_basket(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select basket from players where id = p_id and secret = p_secret $$;

revoke execute on function public._now_ms, public._count, public._put, public._tend, public._my_garden, public._save_garden, public._pay_coins, public._use_shed from public, anon, authenticated;
grant execute on function public.crops, public.buy_seeds, public.my_shed, public.garden_make, public.garden_plant, public.garden_pick, public.garden_clear, public.garden_empty, public.garden_robot, public.garden_remove, public.sell_harvest, public.my_basket to anon, authenticated;

-- homes keep off gardens too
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
  if exists (select 1 from gardens where (x - p_x) ^ 2 + (y - p_y) ^ 2 < 81) then raise exception 'Too close to a garden'; end if;
  perform _pay_home(p_id, 1);
  insert into buildings (owner, kind, x, y, yaw) values (p_id, p_kind, p_x, p_y, p_yaw) returning * into b;
  return b;
end $$;
