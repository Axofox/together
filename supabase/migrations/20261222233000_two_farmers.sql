-- Two farmers share the farm (Cluck & Cog). Each one has six nests and a field with nine beds beside the house, and needs a home of level 2 first.
-- Comes after 20261222230000_farm.sql. The same numbers as RULES.farm in site/net.js. Whoever locks more than one thing takes them in this order: farm, garden, player.
alter table public.farm drop constraint farm_id_check;
alter table public.farm add constraint farm_id_check check (id in (1, 2));
alter table public.farm add column beds jsonb not null default '[null,null,null,null,null,null,null,null,null]';     -- the field, like beds in gardens: six for vegetables, three for fruit
insert into public.farm (id) values (2);
create unique index one_farm_per_player on public.farm (owner);                    -- one row for each farmer; kitchen: the eggs of this farmer at the tavern

-- six nests for each farmer
create or replace function public._eggs(p_laid_at bigint) returns integer language sql stable set search_path = public as $$
  select least(6, greatest(0, (_now_ms() - p_laid_at) / 60000))::int $$;

-- become a farmer: a level 2 home, 120 coins, 25 village wood. A free place first, else the place of someone who was away for a week.
create or replace function public.farm_claim(p_id text, p_secret text) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform 1 from farm order by id for update;
  if exists (select 1 from farm where owner = p_id) then raise exception 'You are a farmer already'; end if;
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

-- your place at the farm, locked
create function public._my_farm(p_id text, p_secret text) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into f from farm where owner = p_id for update;
  if not found then raise exception 'Only a farmer can do that'; end if;
  return f;
end $$;

create or replace function public.farm_collect(p_id text, p_secret text, p_n integer) returns jsonb
language plpgsql security definer set search_path = public as $$
declare f public.farm := _my_farm(p_id, p_secret); n int; p public.players;
begin
  n := least(greatest(p_n, 0), _eggs(f.laid_at));
  update players set eggs = eggs + n, coins = coins + f.jar, updated_at = now() where id = p_id returning * into p;
  -- full nests stop the clock: it goes on from the moment one is free
  update farm set laid_at = greatest(laid_at, _now_ms() - 6 * 60000) + n * 60000, taken = taken + n, jar = 0, rev = rev + 1 where id = f.id returning * into f;
  return jsonb_build_object('farm', to_jsonb(f), 'eggs', p.eggs, 'coins', p.coins, 'got', n);
end $$;

-- give your place up: half the coins back, and the jar. What grows in the field is gone.
create or replace function public.farm_leave(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare f public.farm := _my_farm(p_id, p_secret); c int;
begin
  update players set coins = coins + 60 + f.jar, updated_at = now() where id = p_id returning coins into c;
  update farm set owner = null, jar = 0, beds = default, rev = rev + 1 where id = f.id;
  return c;
end $$;

-- the tavern keeps each farmer's eggs apart, so the share goes to the right jar. Eggs of someone who is no farmer any more go to a free place.
create or replace function public.sell_eggs(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare n int; c int;
begin
  perform 1 from farm order by id for update;
  select eggs into n from players where id = p_id and secret = p_secret for update;
  if coalesce(n, 0) = 0 then return null; end if;
  update players set coins = coins + n * 3, eggs = 0, updated_at = now() where id = p_id returning coins into c;
  update farm set kitchen = kitchen + n, rev = rev + 1
    where id = (select id from farm order by owner is not distinct from p_id desc, owner is null desc, id limit 1);
  return c;
end $$;

-- an omelette is cooked from the eggs of whoever has the most in the kitchen
create or replace function public.buy_omelette(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare f public.farm; c int;
begin
  perform 1 from farm order by id for update;
  select * into f from farm where kitchen > 0 order by kitchen desc, id limit 1;
  if not found then return null; end if;
  update players set coins = coins - 6, stamina = 100, stamina_at = now(), updated_at = now()
    where id = p_id and secret = p_secret and coins >= 6 returning coins into c;
  if c is null then return null; end if;
  update farm set kitchen = kitchen - 1, jar = jar + case when owner <> p_id then 2 else 0 end, rev = rev + 1 where id = f.id;
  return c;
end $$;

-- ---------------------------------------------------------------- the field: the same rules as a garden, without a robot
create function public._save_field(f public.farm) returns public.farm
language sql security definer set search_path = public as $$
  update farm set beds = f.beds, rev = rev + 1 where id = f.id returning *;
$$;
create function public.field_plant(p_id text, p_secret text, p_beds int[], p_crop text) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm := _my_farm(p_id, p_secret); g public.gardens; c record; i int; n int := coalesce(cardinality(p_beds), 0);
begin
  select * into c from crops() where crop = p_crop;
  if not found or n = 0 then raise exception 'Pick a seed first'; end if;
  foreach i in array p_beds loop
    if i is null or i < 0 or i > 8 or (i > 5) <> c.fruit then raise exception 'That does not grow in this bed'; end if;
    if jsonb_typeof(f.beds -> i) <> 'null' then raise exception 'Something grows here already'; end if;
    f.beds := jsonb_set(f.beds, array[i::text], jsonb_build_object('crop', p_crop, 'at', _now_ms(), 'n', 0));
  end loop;
  if not c.fruit and exists (select 1 from gardens where owner = p_id and robot_at is not null) then     -- the robot keeps your vegetable seeds in the garden
    g := _my_garden(p_id, p_secret);
    if coalesce((g.seeds ->> p_crop)::int, 0) < n then raise exception 'You have no seeds left. The greenhouse sells them.'; end if;
    g.seeds := _take(g.seeds, p_crop, n);
    perform _save_garden(g);
  elsif not _use_shed(p_id, p_crop, n) then raise exception 'You have no seeds left. The greenhouse sells them.';
  end if;
  return _save_field(f);
end $$;

create function public.field_pick(p_id text, p_secret text, p_bed int) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm := _my_farm(p_id, p_secret); b jsonb := case when p_bed between 0 and 8 then f.beds -> p_bed end; c record;
begin
  select * into c from crops() where crop = b ->> 'crop';
  if not found then raise exception 'Nothing grows here'; end if;
  if (b ->> 'at')::bigint + c.minutes * 60000 > _now_ms() + 5000 then raise exception 'Not ripe yet'; end if;
  f.beds := jsonb_set(f.beds, array[p_bed::text], case when c.fruit
    then b || jsonb_build_object('at', _now_ms(), 'n', (b ->> 'n')::int + 1) else 'null'::jsonb end);
  update players set basket = _put(basket, c.crop, 1), updated_at = now() where id = p_id;
  return _save_field(f);
end $$;

create function public.field_clear(p_id text, p_secret text, p_bed int) returns public.farm
language plpgsql security definer set search_path = public as $$
declare f public.farm := _my_farm(p_id, p_secret);
begin
  if p_bed is null or p_bed not between 0 and 8 then raise exception 'Nothing grows here'; end if;
  f.beds := jsonb_set(f.beds, array[p_bed::text], 'null'::jsonb);
  return _save_field(f);
end $$;

-- the farmers' names, and whether a place is free again because its farmer was away too long
drop function public.farmer();
create function public.farmers() returns table (id smallint, name text, gone boolean)
language sql stable security definer set search_path = public as $$
  select f.id, p.name, _farmer_gone(p.id) from farm f join players p on p.id = f.owner order by f.id $$;

revoke execute on function public._my_farm, public._save_field from public, anon, authenticated;
revoke execute on function public.field_plant, public.field_pick, public.field_clear, public.farmers from public;
grant execute on function public.field_plant, public.field_pick, public.field_clear, public.farmers to anon, authenticated;
