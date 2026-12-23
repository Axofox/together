-- Daily orders: the board at the square asks for three things a day, the same for everyone, and pays about twice what the tavern does.
-- The same numbers as RULES.orders in site/net.js. The day changes at midnight UTC; nothing runs in the background.
alter table public.players add column orders_day integer not null default 0;          -- the day (since 1970) you last handed something in
alter table public.players add column orders_done integer[] not null default '{}';    -- the slots you did that day: 0 small, 1 garden, 2 big

-- one order of each slot a day, the list goes round. needs: [item, how many] or [item, how many, other item, how many] when either will do.
-- Items: a crop, egg, fish (any kind), fish_<kind>, log_<tree>.
create function public.order_pool() returns table (slot int, nr int, pay int, needs jsonb) language sql immutable set search_path = public as $$
  values
    (0, 0, 15, '[["fish",4]]'::jsonb), (0, 1, 15, '[["log_pine",1],["fish_trout",1]]'), (0, 2, 15, '[["fish_perch",2]]'), (0, 3, 15, '[["log_birch",1],["fish",2]]'),
    (0, 4, 15, '[["fish_carp",2]]'), (0, 5, 15, '[["log_apple",1],["fish",1]]'), (0, 6, 15, '[["fish_trout",2]]'), (0, 7, 15, '[["fish_pike",1]]'),
    (1, 0, 30, '[["carrot",5]]'), (1, 1, 30, '[["beet",3]]'), (1, 2, 30, '[["cabbage",2],["carrot",1]]'), (1, 3, 30, '[["tomato",2]]'),
    (1, 4, 30, '[["carrot",3],["beet",2]]'), (1, 5, 30, '[["corn",1],["carrot",2]]'), (1, 6, 30, '[["cabbage",3]]'),
    (2, 0, 55, '[["tomato",2],["fish_trout",2]]'), (2, 1, 55, '[["corn",1],["fish_perch",3],["log_oak",1]]'), (2, 2, 55, '[["pumpkin",1],["fish_carp",1]]'),
    (2, 3, 55, '[["egg",3,"tomato",1],["beet",3]]'), (2, 4, 55, '[["burger",1],["carrot",2]]'), (2, 5, 55, '[["egg",4,"corn",1],["fish",4]]'),
    (2, 6, 55, '[["cabbage",2],["log_oak",1],["fish",2]]'), (2, 7, 55, '[["strawberry",3,"tomato",1],["egg",2,"carrot",2],["log_apple",1]]'), (2, 8, 55, '[["pumpkin",1],["corn",1]]') $$;

create function public._order_day() returns integer language sql stable set search_path = public as $$ select (_now_ms() / 86400000)::int $$;
create function public._orders(p_day integer) returns table (slot int, pay int, needs jsonb) language sql stable set search_path = public as $$
  select o.slot, o.pay, o.needs from order_pool() o where o.nr = p_day % (select count(*) from order_pool() n where n.slot = o.slot) order by o.slot $$;

-- your goods in two parts: what p_want ({item: how many}) asks for, and the rest. Any fish will do: then the cheapest ones go first.
create function public._set_aside(p public.players, p_want jsonb, out kept_basket jsonb, out kept_fish jsonb, out kept_eggs int, out basket jsonb, out fish jsonb, out eggs int)
language plpgsql stable set search_path = public as $$
begin
  kept_eggs := least(p.eggs, coalesce((p_want ->> 'egg')::int, 0)); eggs := p.eggs - kept_eggs;
  select coalesce(jsonb_object_agg(b.crop, b.k) filter (where b.k > 0), '{}'), coalesce(jsonb_object_agg(b.crop, b.n - b.k) filter (where b.n > b.k), '{}') into kept_basket, basket
    from (select e.key as crop, e.value::int as n, least(e.value::int, coalesce((p_want ->> e.key)::int, 0)) as k from jsonb_each_text(p.basket) e) b;
  with mine as (
    select e.v, e.i, k.pay, row_number() over (partition by e.v ->> 'name' order by e.i) <= coalesce((p_want ->> ('fish_' || (e.v ->> 'name')))::int, 0) as named
      from jsonb_array_elements(p.fish) with ordinality e(v, i) left join fish_kinds() k on k.name = e.v ->> 'name'
  ), split as (
    select v, i, named or row_number() over (partition by named order by coalesce(pay, 0), i) <= coalesce((p_want ->> 'fish')::int, 0) as keep from mine
  )
  select coalesce(jsonb_agg(v order by i) filter (where keep), '[]'), coalesce(jsonb_agg(v order by i) filter (where not keep), '[]') into kept_fish, fish from split;
end $$;

-- everything your open orders of today still ask for
create function public._orders_want(p public.players) returns jsonb language sql stable set search_path = public as $$
  select coalesce(jsonb_object_agg(w.item, w.n), '{}') from (
    select i.item, sum(i.n) as n
      from _orders(_order_day()) o cross join jsonb_array_elements(o.needs) l
        cross join lateral (values (l ->> 0, (l ->> 1)::int), (l ->> 2, (l ->> 3)::int)) i(item, n)
      where i.item is not null and not (p.orders_day = _order_day() and o.slot = any(p.orders_done)) group by i.item) w $$;

-- what day it is, what you have done, and the database's clock
create function public.my_orders(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('day', orders_day, 'done', to_jsonb(orders_done), 'now', _now_ms()) from players where id = p_id and secret = p_secret $$;

-- hand in everything one order asks for. Returns your coins, what is left of your goods, and what you have done today.
create function public.fill_order(p_id text, p_secret text, p_day integer, p_slot integer) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players; o record; l jsonb; give jsonb := '{}'; item text; n int; have int; fits boolean; hands boolean := false; left_over record;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then raise exception 'unknown player'; end if;
  if p_day is distinct from _order_day() then raise exception 'There are new orders on the board'; end if;
  select * into o from _orders(p_day) q where q.slot = p_slot;
  if not found then raise exception 'There is no such order'; end if;
  if p.orders_day <> p_day then p.orders_done := '{}'; end if;
  if p_slot = any(p.orders_done) then raise exception 'You did this order already'; end if;
  for l in select * from jsonb_array_elements(o.needs) loop
    fits := false;
    for item, n in select v.item, v.n from (values (1, l ->> 0, (l ->> 1)::int), (2, l ->> 2, (l ->> 3)::int)) v(i, item, n) where v.item is not null order by v.i loop
      have := case
        when item = 'egg' then p.eggs
        when item = 'fish' then jsonb_array_length(p.fish)
        when item like 'fish\_%' then (select count(*) from jsonb_array_elements(p.fish) f where f ->> 'name' = substr(item, 6))
        when item like 'log\_%' then case when p.carrying = 'wood' and p.log = substr(item, 5) then 1 else 0 end
        else coalesce((p.basket ->> item)::int, 0) end;
      if have >= n then fits := true; give := _put(give, item, n); hands := hands or item like 'log\_%'; exit; end if;
    end loop;
    if not fits then raise exception 'Something is still missing for this order'; end if;
  end loop;
  select * into left_over from _set_aside(p, give);
  update players set coins = coins + o.pay, basket = left_over.basket, fish = left_over.fish, eggs = left_over.eggs, orders_day = p_day, orders_done = p.orders_done || p_slot,
      carrying = case when hands then null else p.carrying end, log = case when hands then null else p.log end, updated_at = now()
    where id = p_id returning * into p;
  return jsonb_build_object('coins', p.coins, 'basket', p.basket, 'fish', p.fish, 'eggs', p.eggs, 'carrying', p.carrying, 'log', p.log, 'day', p.orders_day, 'done', to_jsonb(p.orders_done));
end $$;

-- The tavern leaves what your open orders need in your bag, unless you sell everything on purpose (p_all). The rest is as before.
drop function public.sell_harvest(text, text);
create function public.sell_harvest(p_id text, p_secret text, p_all boolean default false) returns integer
language plpgsql security definer set search_path = public as $$
declare total int; left_over int; p public.players; s record;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then return null; end if;
  select * into s from _set_aside(p, case when p_all then '{}' else _orders_want(p) end);
  select coalesce(sum(e.value::int * c.pay), 0) into total from jsonb_each_text(s.basket) e join crops() c on c.crop = e.key;
  if total = 0 then return null; end if;
  update players set coins = coins + total, basket = s.kept_basket, updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

drop function public.sell_fish(text, text);
create function public.sell_fish(p_id text, p_secret text, p_all boolean default false) returns integer
language plpgsql security definer set search_path = public as $$
declare total int; left_over int; p public.players; s record;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then return null; end if;
  select * into s from _set_aside(p, case when p_all then '{}' else _orders_want(p) end);
  select sum(k.pay) into total from jsonb_array_elements(s.fish) f join fish_kinds() k on k.name = f ->> 'name';
  if total is null then return null; end if;
  update players set coins = coins + total, fish = s.kept_fish, updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

drop function public.sell_eggs(text, text);
create function public.sell_eggs(p_id text, p_secret text, p_all boolean default false) returns integer
language plpgsql security definer set search_path = public as $$
declare c int; p public.players; s record;
begin
  perform 1 from farm order by id for update;                                -- always the farm first, then the player
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then return null; end if;
  select * into s from _set_aside(p, case when p_all then '{}' else _orders_want(p) end);
  if s.eggs = 0 then return null; end if;
  update players set coins = coins + s.eggs * 3, eggs = s.kept_eggs, updated_at = now() where id = p_id returning coins into c;
  update farm set kitchen = kitchen + s.eggs, rev = rev + 1
    where id = (select id from farm order by owner is not distinct from p_id desc, owner is null desc, id limit 1);
  return c;
end $$;

revoke execute on function public._order_day, public._orders, public._set_aside, public._orders_want from public, anon, authenticated;
revoke execute on function public.my_orders, public.fill_order, public.sell_harvest, public.sell_fish, public.sell_eggs from public;
grant execute on function public.order_pool, public.my_orders, public.fill_order, public.sell_harvest, public.sell_fish, public.sell_eggs to anon, authenticated;
