-- Friends, part one: letters in the mailbox of every home, watering a friend's garden, and hearts that fill when two friends do things together.
-- The same numbers as RULES.hearts, RULES.letters and RULES.garden.water in site/net.js. New tables, one column on players and new functions; take_swap gets one more line.
-- What people write to each other and who helped whom is private: the game reaches it only through functions that check the player's secret.

-- ---- hearts: one row for two friends, a is the smaller id
create table island_private.friendships (
  a text not null references public.players(id) on delete cascade,
  b text not null references public.players(id) on delete cascade,
  points int not null default 0,
  day date not null default current_date,         -- the last day they did something together, and how much of it counted that day
  today int not null default 0,
  primary key (a, b),
  check (a < b)
);
create index friendships_b on island_private.friendships (b);
alter table island_private.friendships enable row level security;
revoke all on island_private.friendships from public, anon, authenticated;

alter table public.players add column scarf text references public.players(id) on delete set null;       -- the friend whose scarf you wear

-- something done together: at most 12 points a day for each pair of friends. Days are UTC, like the daily orders
create function public._befriend(p_me text, p_friend text, p_points int) returns void language plpgsql security definer set search_path = public as $$
begin
  if p_me = p_friend then return; end if;
  insert into island_private.friendships as f (a, b, points, day, today)
    values (least(p_me, p_friend), greatest(p_me, p_friend), least(p_points, 12), (now() at time zone 'utc')::date, least(p_points, 12))
  on conflict (a, b) do update set
    points = f.points + least(p_points, 12 - case when f.day = excluded.day then f.today else 0 end),
    today = least(12, p_points + case when f.day = excluded.day then f.today else 0 end), day = excluded.day;
end $$;

create function public._heart_points(p_a text, p_b text) returns int language sql stable security definer set search_path = public as $$
  select coalesce((select points from island_private.friendships where a = least(p_a, p_b) and b = greatest(p_a, p_b)), 0) $$;

-- your friends, the closest first, and whose scarf you wear
create function public.my_friends(p_id text, p_secret text) returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  return jsonb_build_object('scarf', (select scarf from players where id = p_id),
    'friends', coalesce((select jsonb_agg(jsonb_build_object('id', o.id, 'name', o.name, 'points', f.points, 'today', case when f.day = (now() at time zone 'utc')::date then f.today else 0 end) order by f.points desc, o.name)
      from island_private.friendships f join players o on o.id = case when f.a = p_id then f.b else f.a end where p_id in (f.a, f.b)), '[]'));
end $$;

-- what only the game sees: flowers handed over, a drink you treated a friend to, a game played together. Both have to be on the island
create function public.friend_deed(p_id text, p_secret text, p_friend text, p_what text) returns jsonb language plpgsql security definer set search_path = public as $$
declare n int := case p_what when 'flowers' then 1 when 'treat' then 3 when 'game' then 3 end;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if n is null then raise exception 'There is no such thing to do together'; end if;
  if exists (select from _company(p_id) f where f = p_friend) then perform _befriend(p_id, p_friend, n); end if;
  return my_friends(p_id, p_secret);
end $$;

-- the scarf you share with a friend, from three hearts on. Without a friend: take it off
create function public.wear_scarf(p_id text, p_secret text, p_friend text default null) returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_friend is not null and _heart_points(p_id, p_friend) < 35 then raise exception 'You need three hearts together first'; end if;
  update players set scarf = p_friend, updated_at = now() where id = p_id;
  return my_friends(p_id, p_secret);
end $$;

-- ---- watering a friend's garden: every growing bed once for each harvest, it is ripe a quarter of its time sooner
create table island_private.garden_help (
  id bigint generated always as identity primary key,
  owner text not null references public.players(id) on delete cascade,
  helper text not null references public.players(id) on delete cascade,
  crop text not null,
  at timestamptz not null default now()
);
create index garden_help_owner on island_private.garden_help (owner, id);
create index garden_help_helper on island_private.garden_help (helper);
alter table island_private.garden_help enable row level security;
revoke all on island_private.garden_help from public, anon, authenticated;

-- `wet` on a bed is the harvest it was watered for (its n), so the next one can be watered again
create function public.garden_water(p_id text, p_secret text, p_garden uuid, p_bed int) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens; b jsonb; c record;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into g from gardens where id = p_garden for update;
  if not found then raise exception 'This garden is gone'; end if;
  if g.owner = p_id then raise exception 'Only a friend can water your garden'; end if;
  g := _tend(g, _now_ms());
  b := case when p_bed between 0 and 8 then g.beds -> p_bed end;
  select * into c from crops() where crop = b ->> 'crop';
  if not found then raise exception 'Nothing grows here'; end if;
  if (b ->> 'at')::bigint + c.minutes * 60000 <= _now_ms() then raise exception 'This is ripe already'; end if;
  if b ->> 'wet' = b ->> 'n' then raise exception 'This bed has had its water'; end if;
  g.beds := jsonb_set(g.beds, array[p_bed::text], b || jsonb_build_object('at', (b ->> 'at')::bigint - c.minutes * 15000, 'wet', (b ->> 'n')::int));
  insert into island_private.garden_help (owner, helper, crop) values (g.owner, p_id, c.crop);
  perform _befriend(p_id, g.owner, 1);
  return _save_garden(g);
end $$;

-- who watered your garden, oldest first. Pass the last id you have shown to forget everything up to it
create function public.garden_helpers(p_id text, p_secret text, p_seen bigint default 0) returns table (id bigint, name text, crop text, at timestamptz)
language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select from public.players p where p.id = p_id and p.secret = p_secret) then return; end if;
  delete from island_private.garden_help t where t.owner = p_id and t.id <= p_seen;
  return query select t.id, p.name, t.crop, t.at from island_private.garden_help t join public.players p on p.id = t.helper where t.owner = p_id order by t.id limit 300;
end $$;

-- ---- letters: to a friend who has a home, with a small present if you like. It leaves your bag when you post it and waits in the letter
create table island_private.letters (
  id bigint generated always as identity primary key,
  owner text not null references public.players(id) on delete cascade,          -- whose mailbox
  sender text not null references public.players(id) on delete cascade,
  body text not null,
  gift jsonb,                                                                    -- {kind: coins, crop or shell, item, n}
  at timestamptz not null default now(),
  opened timestamptz
);
create index letters_owner on island_private.letters (owner, id);
create index letters_sender on island_private.letters (sender);
alter table island_private.letters enable row level security;
revoke all on island_private.letters from public, anon, authenticated;

create function public.my_letters(p_id text, p_secret text) returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  return coalesce((select jsonb_agg(case when l.opened is null then jsonb_build_object('id', l.id, 'from', l.sender, 'name', p.name, 'at', l.at)       -- closed: only who it is from
      else jsonb_build_object('id', l.id, 'from', l.sender, 'name', p.name, 'at', l.at, 'opened', true, 'body', l.body, 'gift', l.gift) end order by l.opened is not null, l.id desc)
    from island_private.letters l join players p on p.id = l.sender where l.owner = p_id), '[]');
end $$;

-- returns what is left in your bag
create function public.send_letter(p_id text, p_secret text, p_to text, p_body text, p_gift jsonb default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare said text := btrim(coalesce(p_body, '')); kind text := p_gift ->> 'kind'; item text := p_gift ->> 'item'; n int; gift jsonb;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_to = p_id then raise exception 'This is your own mailbox'; end if;
  if char_length(said) not between 1 and 240 then raise exception 'A letter has 1 to 240 letters'; end if;
  if not exists (select from buildings where owner = p_to and buildings.kind = 'home') then raise exception 'There is no mailbox any more'; end if;
  perform 1 from players where id = p_id for update;                             -- two taps at once: one after the other
  if (select count(*) from island_private.letters l where l.owner = p_to and l.sender = p_id and l.opened is null) >= 3 then raise exception 'Three of your letters still wait there. Let your friend read them first.'; end if;
  if kind is not null then
    if p_gift ->> 'n' !~ '^[0-9]{1,2}$' then raise exception 'That does not fit into a letter'; end if;
    n := (p_gift ->> 'n')::int;
    if kind = 'coins' and n between 1 and 20 then
      perform _pay_coins(p_id, n); item := null;
    elsif kind = 'crop' and n between 1 and 5 and exists (select from crops() where crop = item) then
      update players set basket = _take(basket, item, n), updated_at = now() where id = p_id and (basket ->> item)::int >= n;
      if not found then raise exception 'You don''t have that many'; end if;
    elsif kind = 'shell' and n = 1 and exists (select from shell_kinds() s where s.kind = item) then
      update players set shells = _put(shells, item, -1), updated_at = now() where id = p_id and (shells ->> item)::int > 1;
      if not found then raise exception 'You have no spare one of these'; end if;
    else raise exception 'That does not fit into a letter';
    end if;
    gift := jsonb_build_object('kind', kind, 'item', item, 'n', n);
  end if;
  insert into island_private.letters (owner, sender, body, gift) values (p_to, p_id, said, gift);
  perform _befriend(p_id, p_to, 2);
  return (select jsonb_build_object('coins', coins, 'basket', basket, 'shells', shells) from players where id = p_id);
end $$;

-- open it: the present is yours. The mailbox keeps your last 20 opened letters
create function public.open_letter(p_id text, p_secret text, p_letter bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare l island_private.letters; n int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  update island_private.letters t set opened = now() where t.id = p_letter and t.owner = p_id and t.opened is null returning * into l;
  if not found then raise exception 'This letter is open already'; end if;
  n := (l.gift ->> 'n')::int;
  update players set coins = coins + case when l.gift ->> 'kind' = 'coins' then n else 0 end,
    basket = case when l.gift ->> 'kind' = 'crop' then _put(basket, l.gift ->> 'item', n) else basket end,
    shells = case when l.gift ->> 'kind' = 'shell' then _put(shells, l.gift ->> 'item', n) else shells end, updated_at = now() where id = p_id and l.gift is not null;
  delete from island_private.letters t where t.owner = p_id and t.opened is not null and t.id not in (select o.id from island_private.letters o where o.owner = p_id and o.opened is not null order by o.opened desc, o.id desc limit 20);
  return (select jsonb_build_object('coins', coins, 'basket', basket, 'shells', shells) from players where id = p_id) || jsonb_build_object('body', l.body, 'gift', l.gift);
end $$;

create function public.burn_letter(p_id text, p_secret text, p_letter bigint) returns void language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  delete from island_private.letters l where l.id = p_letter and l.owner = p_id and l.opened is not null;       -- a closed one may hold a present
end $$;

-- as before, and a swap brings the two closer
create or replace function public.take_swap(p_id text, p_secret text, p_swap bigint) returns jsonb language plpgsql security definer set search_path = public as $$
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
  perform _befriend(p_id, s.owner, 3);
  return my_swaps(p_id, p_secret);
end $$;

revoke execute on function public._befriend, public._heart_points from public, anon, authenticated;
revoke execute on function public.my_friends, public.friend_deed, public.wear_scarf, public.garden_water, public.garden_helpers, public.my_letters, public.send_letter, public.open_letter, public.burn_letter from public;
grant execute on function public.my_friends, public.friend_deed, public.wear_scarf, public.garden_water, public.garden_helpers, public.my_letters, public.send_letter, public.open_letter, public.burn_letter to anon, authenticated;
