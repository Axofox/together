-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-farmer-1'; k text := 'test-farmer-secret'; you text := 'test-guest-01'; y text := 'test-guest-secret'; third text := 'test-third-01'; z text := 'test-third-secret';
  r jsonb; f public.farm; g public.gardens; failed boolean; minute bigint := 60000;
begin
  perform join_island(me, k, 'Fern', 2::smallint, 8, 7); perform join_island(you, y, 'Gus', 1::smallint, 8, 7); perform join_island(third, z, 'Ivy', 1::smallint, 8, 7);
  delete from gardens; delete from buildings;
  update farm set owner = null, laid_at = 0, taken = 0, kitchen = 0, jar = 0;
  update village set wood = 60; update players set coins = 120 where id in (me, you, third);
  assert not exists (select 1 from farmers()) and my_eggs(me, k) = 0 and my_eggs(me, 'wrong-secret-wrong') is null and (select count(*) from farm) = 2;

  -- a home of level 2, wood and coins; whoever is refused pays nothing
  insert into buildings (owner, kind, level, x, y, yaw) values (me, 'home', 1, 300, 300, 0), (you, 'home', 2, 330, 300, 0), (third, 'home', 3, 360, 300, 0);
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm = 'The farm needs a home of level 2'; end; assert failed;
  assert (select coins from players where id = me) = 120 and (select wood from village) = 60;
  update buildings set level = 2 where owner = me; update village set wood = 24;
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm like '%needs 25 wood'; end; assert failed;
  update village set wood = 60; update players set coins = 119 where id = me;
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm = 'You need 120 coins'; end; assert failed;
  assert (select wood from village) = 60, 'no coins, no wood taken';
  begin perform farm_claim(me, 'wrong-secret-wrong'); failed := false; exception when others then failed := true; end; assert failed;

  -- two farmers and no third one
  update players set coins = 130 where id = me;
  f := farm_claim(me, k); assert f.id = 1 and f.owner = me and (select coins from players where id = me) = 10 and (select wood from village) = 35;
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm = 'You are a farmer already'; end; assert failed;
  f := farm_claim(you, y); assert f.id = 2 and f.owner = you and (select wood from village) = 10;
  assert (select string_agg(name || gone, ',') from farmers()) = 'Fernfalse,Gusfalse';
  update village set wood = 60;
  begin perform farm_claim(third, z); failed := false; exception when others then failed := sqlerrm = 'The island has two farmers already'; end; assert failed;
  assert (select coins from players where id = third) = 120;

  -- an egg a minute, six at most, and each farmer has their own nests
  update farm set laid_at = _now_ms() - 2 * minute - 1000;
  assert (farm_collect(me, k, 1)->>'got')::int = 1;
  r := farm_collect(me, k, 99); assert (r->>'got')::int = 1 and (r->>'eggs')::int = 2;
  update farm set laid_at = _now_ms() - 500 * minute where id = 1;
  assert (farm_collect(me, k, 1)->>'got')::int = 1;
  r := farm_collect(me, k, 99); assert (r->>'got')::int = 5 and (r->>'eggs')::int = 8 and (r->'farm'->>'taken')::int = 8;
  assert (farm_collect(me, k, -5)->>'got')::int = 0;
  assert (farm_collect(you, y, 99)->>'eggs')::int = 2, 'the nests of the other farmer were not touched';
  begin perform farm_collect(third, z, 1); failed := false; exception when others then failed := true; end; assert failed, 'no egg thieves';

  -- the tavern: no eggs, no omelette; 3 coins an egg; two coins for the farmer whose egg it was
  assert buy_omelette(third, z) is null and sell_eggs(third, z) is null and sell_eggs(me, 'wrong-secret-wrong') is null;
  assert sell_eggs(me, k) = 10 + 24; assert sell_eggs(me, k) is null; assert sell_eggs(you, y) = 6;
  assert (select array_agg(kitchen order by id) from farm) = array[8, 2];
  update players set stamina = 5, stamina_at = now() where id = third;
  assert buy_omelette(third, 'wrong-secret-wrong') is null and buy_omelette(third, z) = 114; assert (select stamina from players where id = third) = 100;
  assert buy_omelette(you, y) = 0; assert (select array_agg(jar order by id) from farm) = array[4, 0];
  assert buy_omelette(me, k) = 28; assert (select jar from farm where id = 1) = 4, 'no share of your own breakfast';
  update farm set kitchen = 0 where id = 1; update players set coins = 12 where id = third;
  assert buy_omelette(third, z) = 6; assert (select array_agg(jar order by id) from farm) = array[4, 2];
  assert (farm_collect(me, k, 0)->>'coins')::int = 32; assert (select jar from farm where id = 1) = 0;
  assert buy_omelette(third, z) = 0 and buy_omelette(third, z) is null;

  -- the field: six vegetable beds, three for fruit, seeds from your shed
  update players set shed = '{"carrot": 3, "apple": 1}', basket = '{}' where id in (me, third);
  begin perform field_plant(third, z, array[0], 'carrot'); failed := false; exception when others then failed := sqlerrm = 'Only a farmer can do that'; end; assert failed;
  begin perform field_plant(me, k, array[6], 'carrot'); failed := false; exception when others then failed := sqlerrm = 'That does not grow in this bed'; end; assert failed;
  begin perform field_plant(me, k, array[0,1,2,3], 'carrot'); failed := false; exception when others then failed := sqlerrm like 'You have no seeds left%'; end; assert failed;
  begin perform field_plant(me, k, array[0,0], 'carrot'); failed := false; exception when others then failed := sqlerrm = 'Something grows here already'; end; assert failed;
  f := field_plant(me, k, array[0,1], 'carrot'); assert f.beds->1->>'crop' = 'carrot' and jsonb_typeof(f.beds->2) = 'null';
  f := field_plant(me, k, array[7], 'apple'); assert my_shed(me, k) = '{"carrot": 1}';
  begin perform field_pick(me, k, 0); failed := false; exception when others then failed := sqlerrm = 'Not ripe yet'; end; assert failed;
  begin perform field_pick(me, k, 99); failed := false; exception when others then failed := sqlerrm = 'Nothing grows here'; end; assert failed;
  update farm set beds = jsonb_set(jsonb_set(beds, '{0,at}', '0'), '{7,at}', '0') where id = 1;
  f := field_pick(me, k, 0); assert jsonb_typeof(f.beds->0) = 'null';
  f := field_pick(me, k, 7); assert f.beds->7->>'n' = '1' and my_basket(me, k) = '{"carrot": 1, "apple": 1}';
  f := field_clear(me, k, 1); assert jsonb_typeof(f.beds->1) = 'null';
  -- with a robot the vegetable seeds are kept in the garden
  insert into gardens (owner, x, y, robot_at, seeds) values (me, 300, 330, _now_ms(), '{"beet": 2}');
  f := field_plant(me, k, array[0], 'beet'); select * into g from gardens where owner = me; assert g.seeds = '{"beet": 1}' and my_shed(me, k) = '{"carrot": 1}';
  begin perform field_plant(me, k, array[1,2], 'beet'); failed := false; exception when others then failed := sqlerrm like 'You have no seeds left%'; end; assert failed;

  -- away for a week: somebody else takes over an empty field, half the coins and the jar go back
  update players set coins = 120 where id = third; update farm set jar = 4 where id = 1; update players set coins = 45 where id = me;
  update players set updated_at = now() - interval '8 days' where id = me;
  assert (select gone from farmers() where id = 1) and not (select gone from farmers() where id = 2);
  f := farm_claim(third, z); assert f.id = 1 and f.jar = 0 and f.beds = '[null,null,null,null,null,null,null,null,null]' and (select coins from players where id = me) = 45 + 64;
  begin perform farm_leave(me, k); failed := false; exception when others then failed := true; end; assert failed;
  -- eggs of someone who left go to a free place: no share for the wrong farmer
  assert farm_leave(third, z) = 60; assert (select owner from farm where id = 1) is null;
  update players set eggs = 2 where id = third; assert sell_eggs(third, z) = 66; assert (select kitchen from farm where id = 1) = 2;
  update players set coins = 6 where id = you; assert buy_omelette(you, y) = 0; assert (select jar from farm where id = 1) = 0, 'no farmer, no jar';
end $$;
set local role anon;
do $$ begin
  begin perform eggs from players; assert false, 'anon reads eggs'; exception when insufficient_privilege then null; end;
  begin update farm set owner = 'x'; assert false, 'anon writes the farm'; exception when insufficient_privilege then null; end;
  assert (select sum(kitchen) from farm) >= 0;
  begin perform _save_field(f) from farm f; assert false, 'anon changes a field'; exception when insufficient_privilege then null; end;
end $$;
rollback;
