-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-cowboy-1'; k text := 'test-cowboy-secret'; you text := 'test-goatee-1'; y text := 'test-goatee-secret'; hen text := 'test-henner-1'; h text := 'test-henner-secret';
  r jsonb; f public.pasture; failed boolean; minute bigint := 60000; had int;
begin
  perform join_island(me, k, 'Fern', 2::smallint, 8, 7); perform join_island(you, y, 'Gus', 1::smallint, 8, 7); perform join_island(hen, h, 'Ivy', 1::smallint, 8, 7);
  delete from gardens; delete from buildings; update farm set owner = null; update pasture set owner = null;
  update village set wood = 100; update players set coins = 150, goods = '{}' where id in (me, you, hen);
  insert into buildings (owner, kind, level, x, y, yaw) values (me, 'home', 1, 300, 300, 0), (you, 'home', 2, 330, 300, 0), (hen, 'home', 3, 360, 300, 0);

  -- a home of level 2, coins and wood; whoever is refused pays nothing
  begin perform pasture_buy(me, k, 'cow'); failed := false; exception when others then failed := sqlerrm = 'The cow farm needs a home of level 2'; end; assert failed;
  update buildings set level = 2 where owner = me;
  begin perform pasture_buy(me, k, 'pig'); failed := false; exception when others then failed := sqlerrm = 'You need 180 coins'; end; assert failed;
  begin perform pasture_buy(me, k, 'fox'); failed := false; exception when others then failed := sqlerrm = 'There is no such farm'; end; assert failed;
  begin perform pasture_buy(me, 'wrong-secret-wrong', 'cow'); failed := false; exception when others then failed := true; end; assert failed;
  assert (select coins from players where id = me) = 150 and (select wood from village) = 100;
  f := pasture_buy(me, k, 'cow'); assert f.owner = me and (select coins from players where id = me) = 0 and (select wood from village) = 75;

  -- one farm for each player, in both directions, and one owner for each farm
  update players set coins = 1000 where id in (me, you, hen);
  begin perform pasture_buy(me, k, 'goat'); failed := false; exception when others then failed := sqlerrm like 'You have a farm already%'; end; assert failed;
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm like 'You have a farm already%'; end; assert failed, 'no hens beside the cows';
  perform farm_claim(hen, h);
  begin perform pasture_buy(hen, h, 'goat'); failed := false; exception when others then failed := sqlerrm like 'You have a farm already%'; end; assert failed, 'no goats beside the hens';
  begin perform pasture_buy(you, y, 'cow'); failed := false; exception when others then failed := sqlerrm = 'This farm belongs to somebody already'; end; assert failed;
  assert (select array_agg(coins order by id) from players where id in (me, you, hen)) = array[1000, 1000, 880];
  update village set wood = 24;
  begin perform pasture_buy(you, y, 'goat'); failed := false; exception when others then failed := sqlerrm like '%needs 25 wood'; end; assert failed;
  update village set wood = 100; perform pasture_buy(you, y, 'goat');
  assert (select string_agg(id || name || gone, ',') from pasture_owners()) = 'cowFernfalse,goatGusfalse';

  -- milk every three minutes, four cans at most; the rest of a minute is not lost
  assert (pasture_collect(me, k)->>'got')::int = 0;
  update pasture set made_at = _now_ms() - 7 * minute where id = 'cow';
  r := pasture_collect(me, k); assert (r->>'got')::int = 2 and r->'goods' = '{"milk": 2}';
  assert (select _now_ms() - made_at from pasture where id = 'cow') between minute - 1000 and minute + 1000;
  update pasture set made_at = _now_ms() - 500 * minute where id = 'cow';
  r := pasture_collect(me, k); assert (r->>'got')::int = 4 and r->'goods' = '{"milk": 6}'; assert (pasture_collect(me, k)->>'got')::int = 0;
  begin perform pasture_collect(hen, h); failed := false; exception when others then failed := sqlerrm = 'This is not your farm'; end; assert failed;

  -- the tavern
  assert my_goods(me, k) = '{"milk": 6}' and my_goods(me, 'wrong-secret-wrong') is null and sell_goods(me, 'wrong-secret-wrong') is null and sell_goods(you, y) is null;
  assert sell_goods(me, k) = 1054; assert sell_goods(me, k) is null and my_goods(me, k) = '{}';

  -- sold back: half the coins, then another farm is possible, also the hens
  begin perform pasture_leave(hen, h); failed := false; exception when others then failed := true; end; assert failed;
  assert pasture_leave(me, k) = 1054 + 75; perform farm_claim(me, k); perform farm_leave(me, k); perform pasture_buy(me, k, 'pig');

  -- somebody who was away for a week makes room, and gets half the coins back
  perform farm_leave(hen, h); select coins into had from players where id = me;
  update players set updated_at = now() - interval '8 days' where id = me;
  assert (select gone from pasture_owners() where id = 'pig');
  f := pasture_buy(hen, h, 'pig'); assert f.owner = hen and (select coins from players where id = me) = had + 90;
  assert not has_function_privilege('anon', 'public._farmer_gone(text)', 'execute') and has_function_privilege('anon', 'public.pasture_buy(text, text, text)', 'execute');
  assert not has_table_privilege('anon', 'public.pasture', 'update') and has_table_privilege('anon', 'public.pasture', 'select');
end $$;
rollback;
