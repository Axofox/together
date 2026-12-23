-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-orders-01'; k text := 'test-orders-secret'; d int := _order_day(); r jsonb; failed boolean; s record;
begin
  -- the lists: one order of each slot every day, never the same as yesterday, only things that exist
  assert (select array_agg(n order by slot) from (select slot, count(*) as n from order_pool() group by slot) t) = array[8, 7, 9]::bigint[];
  assert (select bool_and((select count(*) from _orders(g)) = 3) from generate_series(20000, 20503) g);
  assert (select count(distinct (select jsonb_agg(needs order by slot) from _orders(g))) from generate_series(20000, 20503) g) = 504, 'no day comes back for 504 days';
  assert not exists (select from order_pool() o, jsonb_array_elements(o.needs) l, lateral (values (l ->> 0), (l ->> 2)) i(item)
    where item is not null and item not in ('egg', 'fish') and item not in (select crop from crops()) and item not in (select 'fish_' || name from fish_kinds()) and item not in ('log_pine', 'log_apple', 'log_birch', 'log_oak'));

  -- a made-up day, so the test is the same every day
  create or replace function _orders(p_day integer) returns table (slot int, pay int, needs jsonb) language sql stable set search_path = public as
    $f$ values (0, 15, '[["log_apple",1],["fish",1]]'::jsonb), (1, 30, '[["carrot",5]]'), (2, 55, '[["egg",3,"tomato",1],["fish_trout",2]]') $f$;
  perform join_island(me, k, 'Olive', 1::smallint, 8, 7);
  assert my_orders(me, 'wrong-secret-wrong') is null and my_orders(me, k) -> 'done' = '[]';
  begin perform fill_order(me, k, d, 1); failed := false; exception when others then failed := sqlerrm like 'Something is still missing%'; end; assert failed;
  update players set coins = 0, basket = '{"carrot":6,"tomato":1,"beet":2}', eggs = 3, carrying = 'wood', log = 'pine',
    fish = '[{"name":"pike","size":60},{"name":"trout","size":30},{"name":"perch","size":20},{"name":"trout","size":31},{"name":"trout","size":32},{"name":"carp","size":40}]' where id = me;
  begin perform fill_order(me, k, d, 0); failed := false; exception when others then failed := sqlerrm like 'Something is still missing%'; end; assert failed, 'a pine is no apple tree';
  begin perform fill_order(me, k, d - 1, 1); failed := false; exception when others then failed := sqlerrm like 'There are new orders%'; end; assert failed, 'yesterday is over';
  begin perform fill_order(me, k, d, 9); failed := false; exception when others then failed := true; end; assert failed;
  begin perform fill_order(me, 'wrong-secret-wrong', d, 1); failed := false; exception when others then failed := true; end; assert failed;

  -- the tavern leaves what the orders need: 5 carrots, a tomato, 3 eggs, 2 trout and the cheapest other fish
  assert sell_harvest(me, 'wrong-secret-wrong') is null and sell_harvest(me, k) = 3 + 10;
  assert (select basket from players where id = me) = '{"carrot":5,"tomato":1}';
  assert sell_harvest(me, k) is null and sell_eggs(me, k) is null;
  assert sell_fish(me, k) = 13 + 4 + 2 + 2;
  assert (select jsonb_path_query_array(fish, '$[*].size') from players where id = me) = '[30, 20, 31]';
  assert sell_fish(me, k) is null;

  -- hand them in: once each, eggs before the tomato, the log leaves your hands
  r := fill_order(me, k, d, 1); assert (r ->> 'coins')::int = 21 + 30 and r -> 'basket' = '{"tomato":1}' and r -> 'done' = '[1]' and r ->> 'carrying' = 'wood', r::text;
  begin perform fill_order(me, k, d, 1); failed := false; exception when others then failed := sqlerrm = 'You did this order already'; end; assert failed;
  r := fill_order(me, k, d, 2); assert (r ->> 'eggs')::int = 0 and r -> 'basket' = '{"tomato":1}' and jsonb_array_length(r -> 'fish') = 1 and (r ->> 'coins')::int = 106, r::text;
  update players set log = 'apple' where id = me;
  r := fill_order(me, k, d, 0); assert r ->> 'carrying' is null and r ->> 'log' is null and r -> 'fish' = '[]' and (r ->> 'coins')::int = 121 and r -> 'done' = '[1, 2, 0]', r::text;
  assert deliver(me, k) is null, 'the log is gone';
  assert sell_harvest(me, k) = 131, 'nothing is kept for an order that is done';

  -- the next day everything is open again; and you can sell what the orders need if you want
  update players set orders_day = d - 1, basket = '{"carrot":2}', eggs = 1, fish = '[{"name":"trout","size":30}]' where id = me;
  assert sell_harvest(me, k) is null and sell_harvest(me, k, true) = 137 and sell_fish(me, k, true) = 139 and sell_eggs(me, k, true) = 142;
  update players set basket = '{"carrot":5}' where id = me;
  assert fill_order(me, k, d, 1) -> 'done' = '[1]';

  -- nobody calls the inner functions
  assert not has_function_privilege('anon', '_orders_want(players)', 'execute') and not has_function_privilege('anon', '_order_day()', 'execute') and has_function_privilege('anon', 'fill_order(text,text,integer,integer)', 'execute');
  raise notice 'orders: all good';
end $$;
rollback;
