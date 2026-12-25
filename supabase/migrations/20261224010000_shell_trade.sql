-- Sea shells, part two: four collections of fifteen, pick the one you want to find, swap spares with friends, sell a full collection or your spares.
-- The same numbers as RULES.shells in site/net.js, the same kinds as site/shells.json.

-- who buys what for how much: a kind's collection (of), how rare it is and what the tailor pays for a spare one
drop function public._shell_at(text, bigint, int);
drop function public.shell_kinds();
create function public.shell_kinds() returns table (kind text, rare text, of text, pay int) language sql immutable as $$
  select k, r, o, case r when 'common' then 1 when 'special' then 2 else 8 end from (values
    ('fan_peach', 'common', 'storybook'), ('fan_rose', 'common', 'storybook'), ('fan_cream', 'common', 'storybook'), ('cockle_honey', 'common', 'storybook'), ('cockle_blush', 'common', 'storybook'), ('cockle_cocoa', 'common', 'storybook'),
    ('limpet_straw', 'common', 'storybook'), ('limpet_berry', 'common', 'storybook'), ('limpet_cream', 'common', 'storybook'),
    ('whelk', 'special', 'storybook'), ('auger', 'special', 'storybook'), ('snail', 'special', 'storybook'), ('cowrie', 'special', 'storybook'), ('clam', 'rare', 'storybook'), ('nautilus', 'rare', 'storybook'),
    ('fan_tide', 'common', 'deepblue'), ('fan_foam', 'common', 'deepblue'), ('cockle_lagoon', 'common', 'deepblue'), ('cockle_storm', 'common', 'deepblue'), ('urchin_teal', 'common', 'deepblue'),
    ('urchin_ink', 'common', 'deepblue'), ('urchin_coral', 'common', 'deepblue'), ('limpet_sailor', 'common', 'deepblue'), ('limpet_wave', 'common', 'deepblue'), ('star_coral', 'special', 'deepblue'),
    ('whelk_captain', 'special', 'deepblue'), ('auger_narwhal', 'special', 'deepblue'), ('cowrie_whale', 'special', 'deepblue'), ('clam_abyss', 'rare', 'deepblue'), ('nautilus_sub', 'rare', 'deepblue'),
    ('dollar_silver', 'common', 'moonlight'), ('dollar_lilac', 'common', 'moonlight'), ('dollar_night', 'common', 'moonlight'), ('fan_dusk', 'common', 'moonlight'), ('fan_frost', 'common', 'moonlight'),
    ('cockle_mist', 'common', 'moonlight'), ('cockle_dream', 'common', 'moonlight'), ('limpet_wizard', 'common', 'moonlight'), ('limpet_nightcap', 'common', 'moonlight'), ('snail_moon', 'special', 'moonlight'),
    ('auger_unicorn', 'special', 'moonlight'), ('cowrie_starry', 'special', 'moonlight'), ('star_fallen', 'special', 'moonlight'), ('clam_moon', 'rare', 'moonlight'), ('nautilus_moon', 'rare', 'moonlight'),
    ('cog_brass', 'common', 'clockwork'), ('cog_copper', 'common', 'clockwork'), ('cog_bronze', 'common', 'clockwork'), ('fan_gauge', 'common', 'clockwork'), ('fan_verdigris', 'common', 'clockwork'),
    ('cockle_boiler', 'common', 'clockwork'), ('cockle_stove', 'common', 'clockwork'), ('urchin_rivet', 'common', 'clockwork'), ('limpet_tin', 'common', 'clockwork'), ('spring', 'special', 'clockwork'),
    ('whelk_horn', 'special', 'clockwork'), ('windup', 'special', 'clockwork'), ('star_compass', 'special', 'clockwork'), ('ticker', 'rare', 'clockwork'), ('engine', 'rare', 'clockwork')) v (k, r, o) $$;

alter table public.players add column shell_pick text not null default 'storybook';          -- the collection you want to find
alter table public.players add column shell_pick_before text not null default 'storybook';   -- the one before, which still counts for the tide that is in
alter table public.players add column shell_pick_from bigint not null default 0;             -- the first tide that brings the new one, so nobody can swap what already lies there
alter table public.players add column shell_sold jsonb not null default '{}';                -- full collections sold: { collection: how often }

-- the shell at place p_i (0 to 9) of a tide, for one player: half of them from the picked collection, the others from the other three;
-- then how rare (75, 20, 5 of 100), then which one
create function public._shell_at(p_id text, p_tide bigint, p_i int, p_pick text) returns text language sql stable set search_path = public as $$
  with d as (select md5(p_id || ':' || p_tide || ':' || p_i) as h),
    r as (select ('x' || substr(h, 1, 7))::bit(28)::int % 100 as a, ('x' || substr(h, 9, 7))::bit(28)::int as b, ('x' || substr(h, 17, 7))::bit(28)::int % 6 as c from d),
    o as (select of, row_number() over (order by of) - 1 as n from (select distinct of from shell_kinds()) q where of <> p_pick),
    k as (select kind, row_number() over (order by kind) - 1 as n, count(*) over () as many
      from shell_kinds(), r where of = (case when r.c >= 3 then p_pick else (select o.of from o where o.n = r.c) end)
        and rare = case when r.a < 75 then 'common' when r.a < 95 then 'special' else 'rare' end)
  select k.kind from k, r where k.n = r.b % k.many $$;

create function public._pick_now(p public.players) returns text language sql stable set search_path = public as $$
  select case when _tide() >= p.shell_pick_from then p.shell_pick else p.shell_pick_before end $$;

create or replace function public.my_shells(p_id text, p_secret text) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('tide', _tide(), 'ms', ceil(extract(epoch from to_timestamp((_tide() + 1) * 720) - now()) * 1000)::int,
      'kinds', (select jsonb_agg(_shell_at(p.id, _tide(), i, _pick_now(p)) order by i) from generate_series(0, 9) i),
      'taken', case when p.shell_tide = _tide() then p.shell_taken else 0 end, 'bag', p.shells, 'pick', p.shell_pick, 'sold', p.shell_sold)
    from players p where p.id = p_id and p.secret = p_secret $$;

create or replace function public.pick_shell(p_id text, p_secret text, p_tide bigint, p_i int) returns jsonb language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_tide is distinct from _tide() then raise exception 'The sea has taken it back.'; end if;
  if p_i is null or p_i not between 0 and 9 then raise exception 'There is no shell'; end if;
  update players o set shells = _put(shells, _shell_at(id, p_tide, p_i, _pick_now(o)), 1), shell_taken = (case when shell_tide = p_tide then shell_taken else 0 end) | (1 << p_i), shell_tide = p_tide, updated_at = now()
    where id = p_id and not (shell_tide = p_tide and shell_taken & (1 << p_i) <> 0) returning * into p;
  if not found then raise exception 'You have this one already'; end if;
  return jsonb_build_object('taken', p.shell_taken, 'bag', p.shells);
end $$;

-- which collection the next tides bring more of
create function public.choose_shells(p_id text, p_secret text, p_of text) returns text language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if not exists (select from shell_kinds() k where k.of = p_of) then raise exception 'There is no such collection'; end if;
  update players p set shell_pick_before = _pick_now(p), shell_pick = p_of, shell_pick_from = _tide() + 1, updated_at = now() where id = p_id;
  return p_of;
end $$;

-- a bag without the kinds you have none of
create function public._bag(p jsonb) returns jsonb language sql immutable set search_path = public as $$
  select coalesce(jsonb_object_agg(key, value), '{}') from jsonb_each(p) where value::int > 0 $$;

-- the tailor buys: a full collection (one of each kind, 300 coins), or without p_of every shell you have more than once
create function public.sell_shells(p_id text, p_secret text, p_of text default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare p public.players; bag jsonb; worth int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into p from players where id = p_id for update;
  if p_of is null then
    select coalesce(sum(k.pay * ((p.shells ->> k.kind)::int - 1)), 0) into worth from shell_kinds() k where (p.shells ->> k.kind)::int > 1;
    if worth = 0 then raise exception 'You have no spare shells'; end if;
    select jsonb_object_agg(key, least(value::int, 1)) into bag from jsonb_each(p.shells);
  else
    if not exists (select from shell_kinds() k where k.of = p_of) then raise exception 'There is no such collection'; end if;
    if exists (select from shell_kinds() k where k.of = p_of and coalesce((p.shells ->> k.kind)::int, 0) < 1) then raise exception 'This collection is not complete yet'; end if;
    worth := 300;
    select jsonb_object_agg(s.key, s.value::int - (exists (select from shell_kinds() k where k.of = p_of and k.kind = s.key))::int) into bag from jsonb_each(p.shells) s;
    p.shell_sold := _put(p.shell_sold, p_of, 1);
  end if;
  update players set shells = _bag(bag), coins = coins + worth, shell_sold = p.shell_sold, updated_at = now() where id = p_id returning * into p;
  return jsonb_build_object('coins', p.coins, 'bag', p.shells, 'sold', p.shell_sold);
end $$;

-- Swaps: you offer a spare shell and say which one you want for it. The offered shell waits here, out of your bag. A friend with a spare one of what you want takes it,
-- also while you are away. A swap that is done stays until its owner has seen it.
create table island_private.shell_swaps (
  id bigint generated always as identity primary key,
  owner text not null references public.players(id) on delete cascade,
  give text not null,
  want text not null,
  at timestamptz not null default now(),
  taker text                                                         -- the friend's name, once it is done
);
create index shell_swaps_owner on island_private.shell_swaps (owner);
alter table island_private.shell_swaps enable row level security;
revoke all on island_private.shell_swaps from public, anon, authenticated;

-- what is on offer now (open), and your own swaps that somebody took since you last looked (done). p_seen: the last one of those you have shown, it is forgotten
create function public.my_swaps(p_id text, p_secret text, p_seen bigint[] default '{}') returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  delete from island_private.shell_swaps s where s.owner = p_id and s.taker is not null and s.id = any(p_seen);
  return jsonb_build_object('bag', (select shells from players where id = p_id),
    'open', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'owner', s.owner, 'name', p.name, 'give', s.give, 'want', s.want) order by s.id) from island_private.shell_swaps s join players p on p.id = s.owner where s.taker is null), '[]'),
    'done', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'name', s.taker, 'give', s.give, 'want', s.want) order by s.id) from island_private.shell_swaps s where s.owner = p_id and s.taker is not null), '[]'));
end $$;

create function public.offer_swap(p_id text, p_secret text, p_give text, p_want text) returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_give = p_want or (select count(*) from shell_kinds() k where k.kind in (p_give, p_want)) <> 2 then raise exception 'There is no such swap'; end if;
  perform 1 from players where id = p_id for update;                 -- two taps at once: one after the other
  if (select count(*) from island_private.shell_swaps s where s.owner = p_id and s.taker is null) >= 3 then raise exception 'You have three swaps open already'; end if;
  update players set shells = _put(shells, p_give, -1), updated_at = now() where id = p_id and (shells ->> p_give)::int > 1;
  if not found then raise exception 'You have no spare one of these'; end if;
  insert into island_private.shell_swaps (owner, give, want) values (p_id, p_give, p_want);
  return my_swaps(p_id, p_secret);
end $$;

create function public.cancel_swap(p_id text, p_secret text, p_swap bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare s island_private.shell_swaps;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  delete from island_private.shell_swaps where id = p_swap and owner = p_id and taker is null returning * into s;
  if not found then raise exception 'This swap is gone'; end if;
  update players set shells = _put(shells, s.give, 1), updated_at = now() where id = p_id;
  return my_swaps(p_id, p_secret);
end $$;

create function public.take_swap(p_id text, p_secret text, p_swap bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare s island_private.shell_swaps;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into s from island_private.shell_swaps where id = p_swap and taker is null for update;
  if not found then raise exception 'Somebody was faster. This swap is gone.'; end if;
  if s.owner = p_id then raise exception 'This is your own swap'; end if;
  perform 1 from players where id in (p_id, s.owner) order by id for update;                    -- both players in the same order everywhere
  update players set shells = _put(_put(shells, s.want, -1), s.give, 1), updated_at = now() where id = p_id and (shells ->> s.want)::int > 1;
  if not found then raise exception 'You have no spare one of these'; end if;
  update players set shells = _put(shells, s.want, 1), updated_at = now() where id = s.owner;
  update island_private.shell_swaps set taker = (select name from players where id = p_id) where id = s.id;
  return my_swaps(p_id, p_secret);
end $$;

revoke execute on function public._shell_at, public._pick_now, public._bag from public, anon, authenticated;
revoke execute on function public.choose_shells, public.sell_shells, public.my_swaps, public.offer_swap, public.cancel_swap, public.take_swap from public;
grant execute on function public.shell_kinds, public.choose_shells, public.sell_shells, public.my_swaps, public.offer_swap, public.cancel_swap, public.take_swap to anon, authenticated;
