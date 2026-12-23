-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-sleeper'; k text := 'test-sleeper-secret'; b public.buildings;
begin
  assert rest(me, k, null) is null, 'new here';
  perform join_island(me, k, 'Sol', 2::smallint, 8, 7);
  delete from island_edits where slot = 'live'; delete from cut_trees; delete from buildings; delete from gardens;
  -- a pine, an oak, a birch and enough other trees that these three are not protected
  insert into island_edits (slot, state) select 'live', jsonb_build_object('objects', jsonb_agg(jsonb_build_object('type', case n when 1 then 'oak_C' when 2 then 'birch_B' else 'pine_A' end, 'x', 100 + n * 10, 'y', 100) order by n)) from generate_series(0, 19) n;
  assert rest(me, k, null) = 100 and rest(me, 'wrong-secret-wrong', null) is null;

  -- a pine costs 3, an oak 4; without enough left the tree stays
  assert chop_tree(me, k, 0);
  assert (select stamina from players where id = me) = 97;
  perform deliver(me, k); perform buy_tool(me, k, 'axe');
  assert chop_tree(me, k, 1);
  assert (select stamina from players where id = me) = 93;
  perform deliver(me, k);
  update players set stamina = 2.9 where id = me;
  assert not chop_tree(me, k, 2), 'too tired';
  assert not exists (select from cut_trees where tree = 2) and (select carrying from players where id = me) is null;

  -- drinks: cider 2 coins for 20, kettle brew 5 for 60, never above 100
  update players set coins = 10, stamina = 0 where id = me;
  assert buy_drink(me, k) = 8, 'an old game buys cider';
  assert buy_drink(me, k, 'kettle') = 3;
  assert (select stamina from players where id = me) = 80;
  assert buy_drink(me, k, 'kettle') is null and buy_drink(me, k, 'poison') is null and buy_drink(me, 'wrong-secret-wrong', 'cider') is null;
  assert (select stamina from players where id = me) = 80 and (select coins from players where id = me) = 3;
  update players set stamina = 95 where id = me;
  perform buy_drink(me, k, 'cider');
  assert (select stamina from players where id = me) = 100;

  -- standing around gives nothing, sitting fills up in 360 seconds
  update players set stamina = 10, stamina_at = now() - interval '90 seconds' where id = me;
  assert rest(me, k, 'sit') = 10;
  update players set stamina_at = now() - interval '90 seconds' where id = me;
  assert rest(me, k, null) = 35;

  -- no home, no bed; a hut takes 120 seconds, a manor 40
  perform rest(me, k, 'sleep');
  assert (select rest from players where id = me) is null;
  update players set coins = 100, tools = '{hammer}' where id = me; update village set wood = 100 where id = 1;
  b := build(me, k, 'home', 300, 300, 0);
  perform rest(me, k, 'sleep');
  assert (select rest from players where id = me) is null, 'still a building site';
  update buildings set done_at = now() where id = b.id;
  update players set stamina = 0 where id = me; perform rest(me, k, 'sleep');
  update players set stamina_at = now() - interval '60 seconds' where id = me;
  assert rest(me, k, 'sleep') = 50;
  update buildings set level = 5 where id = b.id;
  update players set stamina = 0, stamina_at = now() - interval '20 seconds' where id = me;
  assert rest(me, k, 'sleep') = 50;
  update players set stamina_at = now() - interval '1 hour' where id = me;
  assert rest(me, k, null) = 100;

  -- being away counts as rest, once
  update players set stamina = 0, stamina_at = now() - interval '1 hour', updated_at = now() - interval '180 seconds' where id = me;
  assert rest(me, k, null) = 50;
  assert rest(me, k, null) = 50;
end $$;
-- the helpers stay private
set local role anon;
do $$ begin
  begin perform _sleep_seconds('test-sleeper'); assert false, 'anon can call a helper'; exception when insufficient_privilege then null; end;
  assert rest('test-sleeper', 'test-sleeper-secret', 'sit') = 50;
end $$;
rollback;
