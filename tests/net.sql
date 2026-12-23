-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-netter'; k text := 'test-netter-secret'; rod jsonb; two jsonb; n int; seen int[] := '{}';
begin
  perform join_island(me, k, 'Nettie', 2::smallint, 8, 7);
  update players set coins = 39 where id = me;
  assert buy_tool(me, k, 'net') is null, '40 coins';
  assert buy_tool(me, k, 'trawler') is null;
  update players set coins = 45 where id = me;
  assert buy_tool(me, k, 'shoalnet') is null;
  rod := cast_line(me, k);
  assert jsonb_typeof(rod) = 'object', 'the rod: one fish, as before';
  assert cast_line(me, k, 'goldnet') = rod, 'a net you do not own is no net';
  assert buy_tool(me, 'wrong-secret-wrong', 'net') is null;
  assert buy_tool(me, k, 'net') = 5 and my_tools(me, k) = array['net'];
  update players set coins = 1000 where id = me;
  assert buy_tool(me, k, 'net') is null, 'one is enough';
  assert buy_tool(me, k, 'goldnet') is null, 'one level after the other';

  -- level 1: two fish, and they stay when you walk off
  two := cast_line(me, k);
  assert jsonb_array_length(two) = 2;
  assert cast_line(me, k) = two and land_fish(me, k) is null, 'still ten seconds';
  update players set line_at = now() - interval '10 seconds' where id = me;
  assert land_fish(me, k) = two and land_fish(me, k) is null;
  -- one place left in the bag: one fish; none left: no cast
  update players set fish = (select jsonb_agg(rod) from generate_series(1, 11)) where id = me;
  assert jsonb_array_length(cast_line(me, k)) = 1;
  update players set line_at = now() - interval '10 seconds' where id = me;
  assert jsonb_array_length(land_fish(me, k)) = 12 and cast_line(me, k) is null;

  -- level 2: 5 to 15 small fish, a bag for 24
  assert buy_tool(me, k, 'shoalnet') = 880;
  create temp table hauls (net text, n int, name text);
  for i in 1..400 loop
    update players set line = null, fish = '[]' where id = me;
    two := cast_line(me, k); n := jsonb_array_length(two); seen := seen || n;
    insert into hauls select 'shoalnet', i, f->>'name' from jsonb_array_elements(two) f;
  end loop;
  assert (select min(x) = 5 and max(x) = 15 from unnest(seen) x);
  assert (select count(distinct name) = 2 and avg((name = 'perch')::int) between .8 and .9 from hauls);
  update players set line = null, fish = (select jsonb_agg(rod) from generate_series(1, 21)) where id = me;
  assert jsonb_array_length(cast_line(me, k)) = 3, 'only what fits';
  update players set line_at = now() - interval '10 seconds' where id = me;
  assert jsonb_array_length(land_fish(me, k)) = 24 and cast_line(me, k) is null;

  -- level 3: two fish, the golden one three times as often; you can still throw the others
  assert buy_tool(me, k, 'goldnet') = 530;
  for i in 1..1500 loop
    update players set line = null, fish = '[]' where id = me;
    insert into hauls select 'goldnet', i, f->>'name' from jsonb_array_elements(cast_line(me, k)) f;
  end loop;
  assert (select count(*) = 3000 and count(distinct name) = 5 and avg((name = 'golden fish')::int) between .08 and .12 and avg((name = 'pike')::int) between .26 and .34 from hauls where net = 'goldnet');
  update players set line = null where id = me;
  assert jsonb_array_length(cast_line(me, k, 'shoalnet')) >= 5;

  -- the other tools cost what they did
  update players set coins = 20 where id = me;
  assert buy_tool(me, k, 'axe') = 12 and buy_tool(me, k, 'hammer') = 0;
end $$;
set local role anon;
do $$ begin
  assert my_tools('test-netter', 'test-netter-secret') = array['net', 'shoalnet', 'goldnet', 'axe', 'hammer'];
  assert cast_line(p_id => 'test-netter', p_secret => 'test-netter-secret') is not null, 'games without the choice of nets still fish';
end $$;
rollback;
