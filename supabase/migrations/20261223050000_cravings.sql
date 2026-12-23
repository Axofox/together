-- Cravings: now and then a villager fancies a dish from the tavern, or company. Whoever gets it glows for five minutes, and chopping costs 1 stamina less.
-- And free rest takes twice as long. The same numbers as RULES.craving, RULES.stamina and RULES.drinks in site/net.js.
-- Nothing runs in the background: the game asks crave() when something is due.
alter table public.players add column craving text check (craving in ('cider', 'kettle', 'soup', 'omelette', 'company'));
alter table public.players add column crave_until timestamptz;                                     -- then the bubble fades
alter table public.players add column crave_next timestamptz not null default now() + interval '4 minutes';
alter table public.players add column happy_until timestamptz;

-- ---------------------------------------------------------------- slower free rest: 2 minutes in a hut to 40 seconds in a manor, sitting and being away 6 minutes
create or replace function public._sleep_seconds(p_id text) returns integer language sql stable security definer set search_path = public as $$
  select (array[120, 100, 80, 60, 40])[level - (done_at > now())::int] from buildings where owner = p_id and kind = 'home' $$;
create or replace function public._stamina_now(p public.players) returns real language sql stable security definer set search_path = public as $$
  select least(100, p.stamina + 100 * greatest(0,
    case p.rest when 'sit' then extract(epoch from now() - p.stamina_at) / 360
                when 'sleep' then extract(epoch from now() - p.stamina_at) / _sleep_seconds(p.id) end,
    case when p.updated_at < now() - interval '1 minute' then extract(epoch from now() - greatest(p.updated_at, p.stamina_at)) / 360 end))::real $$;

-- ---------------------------------------------------------------- happy villagers tire more slowly
create function public._chop_cost(p public.players, p_wood text) returns integer language sql stable security definer set search_path = public as $$
  select chop_cost(p_wood) - (coalesce(p.happy_until, '-infinity') > now())::int $$;
create or replace function public._can_chop(p_id text, p_wood text) returns boolean language sql stable security definer set search_path = public as $$
  select _stamina_now(p) >= _chop_cost(p, p_wood) from players p where id = p_id $$;
create or replace function public._tire(p_id text, p_wood text) returns void language sql security definer set search_path = public as $$
  update players p set stamina = greatest(0, _stamina_now(p) - _chop_cost(p, p_wood)), stamina_at = now(), rest = null where id = p_id $$;

-- ---------------------------------------------------------------- the craving itself
-- everyone else who is here now (an open game saves its place every 5 seconds), at most p_near metres away
create function public._company(p_id text, p_near real default null) returns setof text language sql stable security definer set search_path = public as $$
  select o.id from players o, players p where p.id = p_id and o.id <> p_id and o.updated_at > now() - interval '20 seconds'
    and (p_near is null or (o.x - p.x) ^ 2 + (o.y - p.y) ^ 2 <= p_near ^ 2) $$;
-- only what the tavern can serve right now, and company only when somebody is here
create function public._pick_craving(p_id text) returns text language sql volatile security definer set search_path = public as $$
  select w from unnest(array['cider', 'kettle', 'soup']
    || case when exists (select from farm where kitchen > 0) then array['omelette', 'omelette'] else '{}' end
    || case when exists (select from _company(p_id)) then array['company', 'company'] else '{}' end) w order by random() limit 1 $$;
-- glow for five minutes; p_met: your own craving is over, the next one comes in 20 minutes
create function public._glow(p_id text, p_met boolean) returns void language sql security definer set search_path = public as $$
  update players set happy_until = now() + interval '5 minutes', craving = case when not p_met then craving end,
    crave_next = case when p_met then now() + interval '20 minutes' else crave_next end where id = p_id $$;

-- How your villager feels. Times are seconds from now, so the player's own clock doesn't matter. null: new here
create function public.crave(p_id text, p_secret text) returns jsonb language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then return null; end if;
  if p.updated_at < now() - interval '1 minute' then p.crave_next := greatest(p.crave_next, now() + interval '4 minutes'); end if;    -- just back: first settle in
  if p.craving is not null and p.crave_until <= now() then p.craving := null; p.crave_next := now() + interval '20 minutes'; end if;
  if p.craving = 'omelette' and not exists (select from farm where kitchen > 0) then p.craving := _pick_craving(p_id); end if;          -- sold out: something else then
  if p.craving is null and p.crave_next <= now() and coalesce(p.happy_until, '-infinity') <= now() then
    p.craving := _pick_craving(p_id); p.crave_until := now() + interval '8 minutes';
  end if;
  update players set craving = p.craving, crave_until = p.crave_until, crave_next = p.crave_next where id = p_id;
  return jsonb_build_object('what', p.craving, 'left', extract(epoch from p.crave_until - now()),
    'next', extract(epoch from p.crave_next - now()), 'happy', greatest(0, coalesce(extract(epoch from p.happy_until - now()), 0)));
end $$;

-- p_payer buys p_what for p_eater. Returns the coins left, null: not on the menu, sold out or too expensive.
create function public._serve(p_payer text, p_secret text, p_eater text, p_what text) returns integer language plpgsql security definer set search_path = public as $$
declare f public.farm; c int;
  price int := case p_what when 'cider' then 2 when 'kettle' then 5 when 'soup' then 4 when 'omelette' then 6 end;
  gives int := case p_what when 'cider' then 20 when 'kettle' then 60 when 'soup' then 45 when 'omelette' then 100 end;
begin
  if p_what = 'omelette' then
    perform 1 from farm order by id for update;
    select * into f from farm where kitchen > 0 order by kitchen desc, id limit 1;
    if not found then return null; end if;
  end if;
  update players set coins = coins - price where id = p_payer and secret = p_secret and coins >= price returning coins into c;
  if c is null then return null; end if;
  update players p set stamina = least(100, _stamina_now(p) + gives), stamina_at = now() where id = p_eater;
  update players set updated_at = now() where id = p_payer;
  if p_what = 'omelette' then
    update farm set kitchen = kitchen - 1, jar = jar + case when owner <> p_payer then 2 else 0 end, rev = rev + 1 where id = f.id;
  end if;
  return c;
end $$;

-- You eat or drink at the tavern. Was it what you craved? Company: everyone within 20 metres glows with you. Has everybody left, the innkeeper keeps you company.
create function public._buy(p_id text, p_secret text, p_what text) returns integer language plpgsql security definer set search_path = public as $$
declare c int; w text; mate text;
begin
  perform pg_advisory_xact_lock(20261223);                                   -- one order at a time: two friends at one table change each other's row
  c := _serve(p_id, p_secret, p_id, p_what);
  if c is null then return null; end if;
  select craving into w from players where id = p_id and crave_until > now();
  if w = p_what then perform _glow(p_id, true);
  elsif w = 'company' and exists (select from _company(p_id, 20)) then
    for mate in select * from _company(p_id, 20) loop perform _glow(mate, (select craving = 'company' from players where id = mate) is true); end loop;
    perform _glow(p_id, true);
  elsif w = 'company' and not exists (select from _company(p_id)) then perform _glow(p_id, true);
  end if;
  return c;
end $$;
create or replace function public.buy_drink(p_id text, p_secret text, p_drink text default 'cider') returns integer
language sql security definer set search_path = public as $$ select _buy(p_id, p_secret, p_drink) where p_drink in ('cider', 'kettle', 'soup') $$;
create or replace function public.buy_omelette(p_id text, p_secret text) returns integer
language sql security definer set search_path = public as $$ select _buy(p_id, p_secret, 'omelette') $$;

-- Buy a friend the dish they crave: both of you glow. null: they no longer want it, or see _serve
create function public.treat_friend(p_id text, p_secret text, p_friend text, p_what text) returns integer language plpgsql security definer set search_path = public as $$
declare c int;
begin
  perform pg_advisory_xact_lock(20261223);
  if p_what = 'company' or not exists (select from _company(p_id) f join players on id = f where f = p_friend and craving = p_what and crave_until > now()) then return null; end if;
  c := _serve(p_id, p_secret, p_friend, p_what);
  if c is null then return null; end if;
  perform _glow(p_friend, true); perform _glow(p_id, false);
  return c;
end $$;

revoke execute on function public._chop_cost, public._company, public._pick_craving, public._glow, public._serve, public._buy from public, anon, authenticated;
revoke execute on function public.crave, public.treat_friend from public;
grant execute on function public.crave, public.treat_friend to anon, authenticated;
