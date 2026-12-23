-- The castle, first part: the gate, Cog & Crown. Everyone builds it together in five stages, and nobody knows for whom before the last one is finished:
-- no message that players read gives it away.
-- When a stage begins, the database draws 10 to 35 tasks for it (Tina, 2026-12-23) and splits what the stage needs among them. Three are open
-- at a time, for 8 hours each. One that isn't done by then goes to the back of the queue and keeps what was brought, so nothing is ever lost.
-- Nothing runs in the background: whoever asks first after the time is up moves the island on (_castle_work).
-- The same numbers as RULES.castle in site/net.js. Whoever locks more than one thing takes them in this order: castle, village, player.

create table public.castle (
  id smallint primary key default 1 check (id = 1),
  stage smallint not null default 1 check (stage between 1 and 6),        -- the one being built; 4: the dragon has come, 6: he has found his home
  rev integer not null default 0                                          -- goes up with every change, friends hear about it
);
insert into public.castle (id) values (1);
create table public.castle_tasks (
  nr integer generated always as identity primary key,
  stage smallint not null,
  item text not null,
  need integer not null check (need > 0),
  got integer not null default 0 check (got between 0 and need),
  place integer not null,                                                 -- in the queue, the lowest is next
  ends_at timestamptz                                                     -- open until then; null: waits in the queue
);
create table public.castle_helpers (player text primary key references public.players(id) on delete cascade, points integer not null default 0);
alter table public.castle enable row level security;
alter table public.castle_tasks enable row level security;                -- no policy: only through castle()
alter table public.castle_helpers enable row level security;
create policy "everyone reads the castle" on public.castle for select to anon, authenticated using (true);
revoke insert, update, delete, truncate on public.castle from anon, authenticated;
grant select on public.castle to anon, authenticated;
revoke all on public.castle_tasks, public.castle_helpers from anon, authenticated;
alter publication supabase_realtime add table public.castle;

alter table public.players add column stones integer not null default 0;          -- for the castle, in your bag
alter table public.players add column built_at timestamptz;                       -- your last round of building
alter table public.players add column shells integer not null default 0;
alter table public.players add column tide bigint not null default 0;             -- the tide you last picked shells in, and which ones
alter table public.players add column tide_got integer[] not null default '{}';

-- what each stage needs. w: how many of the tasks are about it, compared with the others
create function public.castle_needs() returns table (stage int, item text, need int, w int) language sql immutable set search_path = public as $$
  values (1, 'stone', 130, 10), (1, 'egg', 40, 6), (1, 'omelette', 10, 3),
         (2, 'stone', 170, 10), (2, 'fish', 60, 6), (2, 'coins', 2000, 4),
         (3, 'stone', 100, 6), (3, 'wood', 100, 6), (3, 'veg', 80, 5), (3, 'soup', 20, 3),
         (4, 'stone', 50, 3), (4, 'wood', 100, 7), (4, 'wool', 25, 4),
         (5, 'oil', 100, 6), (5, 'shell', 40, 5), (5, 'coins', 3000, 4), (5, 'milk', 20, 3), (5, 'truffle', 12, 2) $$;
-- each player buys the tool of a stage once, then they can build there
create function public.castle_tools() returns table (stage int, tool text, price int) language sql immutable set search_path = public as $$
  values (1, 'shovel', 15), (2, 'trowel', 25), (3, 'pulley', 45), (4, 'ladder', 60), (5, 'oilcan', 80) $$;
-- coins instead of one of these: twice what the tavern pays, the dishes at their price. Not for stone, wood, oil and shells.
create function public.castle_prices() returns table (item text, coins int) language sql immutable set search_path = public as $$
  values ('egg', 6), ('fish', 4), ('veg', 8), ('wool', 12), ('milk', 18), ('truffle', 32), ('omelette', 6), ('soup', 4), ('coins', 1) $$;

-- the tasks of a stage: every item gets one, then each further task goes to the item that has the fewest for its weight
create function public._castle_draw(p_stage int, p_count int) returns void language plpgsql security definer set search_path = public as $$
begin
  insert into castle_tasks (stage, item, need, place)
    with share as (                                             -- the d'Hondt way: a seat for the highest w / (seats so far)
      select n.item, n.need, n.w, s.k, row_number() over (order by s.k = 1 desc, n.w::numeric / s.k desc, n.item) as seat
        from castle_needs() n cross join lateral generate_series(1, least(n.need, p_count)) s(k) where n.stage = p_stage
    ), mine as (select item, need, k, count(*) over (partition by item) as parts from share where seat <= p_count)
    select p_stage, item, need * k / parts - need * (k - 1) / parts, row_number() over (order by random()) from mine;
end $$;

-- closes what is over, opens what comes next, and goes on to the next stage
create function public._castle_work() returns void language plpgsql security definer set search_path = public as $$
declare c public.castle; changed boolean := false; n int; t int;
begin
  select * into c from castle where id = 1;
  if c.stage > 5 or (select count(*) = least(3, (select count(*) from castle_tasks o where o.stage = c.stage and o.got < o.need)) and count(*) > 0
    from castle_tasks o where o.stage = c.stage and o.got < o.need and o.ends_at > now()) then return; end if;       -- most calls end here, without waiting for anybody
  select * into c from castle where id = 1 for update;
  loop
    exit when c.stage > 5;
    if not exists (select 1 from castle_tasks where stage = c.stage) then perform _castle_draw(c.stage, 10 + floor(random() * 26)::int); changed := true; end if;
    if exists (select 1 from castle_tasks where stage = c.stage and got < need) then exit; end if;
    c.stage := c.stage + 1; changed := true;
  end loop;
  update castle_tasks o set ends_at = null, place = o.place + (select max(place) from castle_tasks m where m.stage = c.stage) where o.stage = c.stage and o.got < o.need and o.ends_at <= now();
  if found then changed := true; end if;
  loop
    select count(*) into n from castle_tasks where stage = c.stage and got < need and ends_at is not null;
    exit when n >= 3;
    select nr into t from castle_tasks w where w.stage = c.stage and w.got < w.need and w.ends_at is null                -- different things side by side, if there are any
      order by exists (select 1 from castle_tasks o where o.stage = c.stage and o.got < o.need and o.ends_at is not null and o.item = w.item), w.place limit 1;
    exit when t is null;
    update castle_tasks set ends_at = now() + interval '8 hours' where nr = t; changed := true;
  end loop;
  if changed then update castle set stage = c.stage, rev = rev + 1 where id = 1; end if;
end $$;

-- what everyone sees: the stage, how many of its tasks are done, the open ones, what the whole stage needs, and who helped
create function public.castle() returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform _castle_work();
  return (select jsonb_build_object('stage', c.stage, 'rev', c.rev,
    'count', (select count(*) from castle_tasks t where t.stage = c.stage), 'done', (select count(*) from castle_tasks t where t.stage = c.stage and t.got = t.need),
    'tasks', coalesce((select jsonb_agg(jsonb_build_object('nr', t.nr, 'item', t.item, 'need', t.need, 'got', t.got, 'ms', (extract(epoch from t.ends_at - now()) * 1000)::int) order by t.ends_at, t.place)
      from castle_tasks t where t.stage = c.stage and t.got < t.need and t.ends_at is not null), '[]'),
    'items', coalesce((select jsonb_object_agg(i.item, jsonb_build_array(i.got, i.need)) from (select item, sum(got) as got, sum(need) as need from castle_tasks t where t.stage = c.stage group by item) i), '{}'),
    'helpers', coalesce((select jsonb_agg(jsonb_build_object('name', h.name, 'points', h.points)) from (select p.name, g.points from castle_helpers g join players p on p.id = g.player order by g.points desc, p.name limit 12) h), '[]'))
    from castle c where c.id = 1);
end $$;

-- what is yours: stones and shells in your bag, and which shells of this tide you have already
create function public._tide() returns bigint language sql stable set search_path = public as $$ select floor(extract(epoch from now()) / 600)::bigint $$;
create function public._castle_mine(p public.players) returns jsonb language sql stable set search_path = public as $$
  select jsonb_build_object('coins', p.coins, 'stones', p.stones, 'shells', p.shells, 'tide', _tide(), 'got', case when p.tide = _tide() then to_jsonb(p.tide_got) else '[]' end,
    'tools', to_jsonb(p.tools), 'eggs', p.eggs, 'fish', p.fish, 'basket', p.basket, 'goods', p.goods, 'finds', p.finds, 'carrying', p.carrying, 'log', p.log) $$;
create function public.my_castle(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select _castle_mine(p) from players p where p.id = p_id and p.secret = p_secret $$;

create function public.buy_castle_tool(p_id text, p_secret text, p_tool text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare t record; p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into t from castle_tools() c where c.tool = p_tool and c.stage <= (select stage from castle where id = 1);
  if not found then raise exception 'This tool comes with a later stage'; end if;
  select * into p from players where id = p_id for update;
  if p_tool = any(p.tools) then raise exception 'You have this tool already'; end if;
  if p.coins < t.price then raise exception 'You need % coins', t.price; end if;
  update players set coins = coins - t.price, tools = array_append(tools, p_tool), updated_at = now() where id = p_id returning * into p;
  return _castle_mine(p);
end $$;

-- a stone for the castle goes into your bag, ten at most, and earns no coins. Null: too tired. Otherwise as break_stone.
create function public.break_castle_stone(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into p from players where id = p_id for update;
  if p.carrying is not null then raise exception 'Put the log away first'; end if;
  if p.stones >= 10 then raise exception 'Ten stones are all you can carry. Bring them to the building site.'; end if;
  if p.stone_at > now() - interval '6 seconds' then raise exception 'The stone is still whole'; end if;
  if not _can_chop(p_id, 'stone') then return null; end if;
  perform _tire(p_id, 'stone');
  update players set stones = stones + 1, stone_at = now(), updated_at = now() where id = p_id returning * into p;
  return _castle_mine(p);
end $$;

-- stones the castle doesn't need go to the village: 2 coins each, as at the quarry
create function public.castle_stones_back(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players; n int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform 1 from village where id = 1 for update;
  select stones into n from players where id = p_id for update;
  update village set stone = stone + n where id = 1 and n > 0;
  update players set stones = 0, coins = coins + 2 * n, updated_at = now() where id = p_id returning * into p;
  return _castle_mine(p);
end $$;

-- p_n of something arrive for a task. Everyone gets a point for each, and one for every 20 coins.
create function public._castle_add(p_id text, p_nr int, p_n int, p_points int) returns void language plpgsql security definer set search_path = public as $$
begin
  update castle_tasks set got = got + p_n where nr = p_nr;
  insert into castle_helpers values (p_id, p_points) on conflict (player) do update set points = castle_helpers.points + excluded.points;
  update castle set rev = rev + 1 where id = 1;
  perform _castle_work();
end $$;
-- the open task, locked together with the castle
create function public._castle_task(p_nr int) returns public.castle_tasks language plpgsql security definer set search_path = public as $$
declare t public.castle_tasks;
begin
  perform _castle_work();
  perform 1 from castle where id = 1 for update;
  select * into t from castle_tasks where nr = p_nr and got < need and ends_at is not null and stage = (select stage from castle where id = 1);
  if not found then raise exception 'This task is over. Have a look at what comes next.'; end if;
  return t;
end $$;

-- one round of building with the tool of the stage: up to 5 stones from your bag, the log in your hands, or a round with the oil can. Null: too tired.
create function public.castle_build(p_id text, p_secret text, p_task int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare t public.castle_tasks; p public.players; n int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  t := _castle_task(p_task);
  select * into p from players where id = p_id for update;
  if not exists (select 1 from castle_tools() c where c.stage = t.stage and c.tool = any(p.tools)) then raise exception 'You need the tool of this stage. The tool shop sells it.'; end if;
  if p.built_at > now() - interval '6 seconds' then raise exception 'One thing after the other'; end if;
  n := case t.item when 'stone' then least(5, p.stones) when 'wood' then case when p.carrying = 'wood' then case when 'lug' = any(p.robots) then 2 else 1 end else 0 end when 'oil' then 1 end;
  if n is null then raise exception 'This is something to bring, not to build'; end if;
  if n = 0 then raise exception '%', case t.item when 'stone' then 'You have no stones with you. Break some at the quarry.' else 'You have no log with you. Chop a tree first.' end; end if;
  n := least(n, t.need - t.got);
  if not _can_chop(p_id, 'stone') then return null; end if;
  perform _tire(p_id, 'stone');
  update players set built_at = now(), updated_at = now(), stones = stones - case when t.item = 'stone' then n else 0 end,
    carrying = case when t.item = 'wood' then null else carrying end, log = case when t.item = 'wood' then null else log end where id = p_id returning * into p;
  perform _castle_add(p_id, t.nr, n, n);
  return _castle_mine(p) || jsonb_build_object('n', n);
end $$;

-- bring up to p_n of what a task asks for. p_coins: pay for them instead. p_find: a special find, it counts as 5 shells.
create function public.castle_give(p_id text, p_secret text, p_task int, p_n int, p_coins boolean default false, p_find text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare t public.castle_tasks; p public.players; n int; price int; left_over int; b jsonb; e record; k int; spent int := 0; points int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_n is null or p_n < 1 then raise exception 'Nothing to give'; end if;
  t := _castle_task(p_task);
  if t.item in ('stone', 'wood', 'oil') then raise exception 'This is built, not brought'; end if;
  select * into p from players where id = p_id for update;
  n := least(p_n, t.need - t.got); points := n;
  if p_find is not null then
    if t.item <> 'shell' then raise exception 'Nobody asked for this'; end if;
    perform _use_find(p_id, p_find, 1);
    n := least(5, t.need - t.got); points := n;
  elsif t.item in ('coins', 'omelette', 'soup') or p_coins then
    select c.coins into price from castle_prices() c where c.item = t.item;
    if price is null then raise exception 'Coins can''t replace these'; end if;
    spent := n * price;
    if t.item = 'coins' then points := n / 20; end if;
    perform _pay_coins(p_id, spent);
  elsif t.item = 'shell' then
    n := least(n, p.shells); points := n; update players set shells = shells - n where id = p_id;
  elsif t.item = 'egg' then
    n := least(n, p.eggs); points := n; update players set eggs = eggs - n where id = p_id;
  elsif t.item in ('wool', 'milk', 'truffle') then
    n := least(n, coalesce((p.goods ->> t.item)::int, 0)); points := n;
    if n > 0 then update players set goods = case when (goods ->> t.item)::int = n then goods - t.item else _put(goods, t.item, -n) end where id = p_id; end if;
  elsif t.item = 'fish' then                                              -- the cheapest ones first
    n := least(n, jsonb_array_length(p.fish)); points := n;
    update players set fish = (select coalesce(jsonb_agg(v order by i), '[]') from (
      select f.v, f.i, row_number() over (order by coalesce(q.pay, 0), f.i) as r from jsonb_array_elements(p.fish) with ordinality f(v, i) left join fish_kinds() q on q.name = f.v ->> 'name') a where a.r > n) where id = p_id;
  else                                                                    -- vegetables and fruits, the cheapest ones first
    b := p.basket; left_over := n;
    for e in select a.key as crop, a.value::int as have from jsonb_each_text(p.basket) a join crops() c on c.crop = a.key order by c.pay, c.crop loop
      k := least(left_over, e.have); left_over := left_over - k;
      if k > 0 then b := case when k = e.have then b - e.crop else _put(b, e.crop, -k) end; end if;
    end loop;
    n := n - left_over; points := n; update players set basket = b where id = p_id;
  end if;
  if n = 0 then raise exception 'You have none of these with you'; end if;
  update players set updated_at = now() where id = p_id returning * into p;
  perform _castle_add(p_id, t.nr, n, points);
  return _castle_mine(p) || jsonb_build_object('n', n);
end $$;

-- shells: every tide (10 minutes) brings 8 to the beaches, and everyone has their own. Where they lie is worked out on the screen.
create function public.pick_shell(p_id text, p_secret text, p_tide bigint, p_i int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_tide is distinct from _tide() or p_i is null or p_i not between 0 and 7 then raise exception 'The sea took it back'; end if;
  select * into p from players where id = p_id for update;
  if p.tide = p_tide and p_i = any(p.tide_got) then raise exception 'You have this one already'; end if;
  update players set shells = shells + 1, tide = p_tide, tide_got = case when tide = p_tide then tide_got || p_i else array[p_i] end, updated_at = now() where id = p_id returning * into p;
  return _castle_mine(p);
end $$;
-- the tool shop pays 1 coin each
create function public.sell_shells(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  update players set coins = coins + shells, shells = 0, updated_at = now() where id = p_id returning * into p;
  return _castle_mine(p);
end $$;

revoke execute on function public._castle_draw, public._castle_work, public._castle_mine, public._castle_add, public._castle_task, public._tide from public, anon, authenticated;
revoke execute on function public.castle, public.my_castle, public.buy_castle_tool, public.break_castle_stone, public.castle_stones_back, public.castle_build, public.castle_give, public.pick_shell, public.sell_shells from public;
grant execute on function public.castle_needs, public.castle_tools, public.castle_prices, public.castle, public.my_castle, public.buy_castle_tool, public.break_castle_stone, public.castle_stones_back, public.castle_build, public.castle_give, public.pick_shell, public.sell_shells to anon, authenticated;
