-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-netter'; k text := 'test-netter-secret'; rod jsonb; two jsonb; bag jsonb;
begin
  perform join_island(me, k, 'Nettie', 2::smallint, 8, 7);
  update players set coins = 39 where id = me;
  assert buy_tool(me, k, 'net') is null, '40 coins';
  assert buy_tool(me, k, 'trawler') is null;
  update players set coins = 45 where id = me;
  rod := cast_line(me, k);
  assert jsonb_typeof(rod) = 'object', 'the rod: one fish, as before';
  assert buy_tool(me, 'wrong-secret-wrong', 'net') is null;
  assert buy_tool(me, k, 'net') = 5 and my_tools(me, k) = array['net'];
  assert buy_tool(me, k, 'net') is null, 'one is enough';

  -- the fish from the rod stays, a second one joins it
  two := cast_line(me, k);
  assert jsonb_array_length(two) = 2 and two->0 = rod;
  assert (select bool_and(exists (select from fish_kinds() where name = f->>'name' and (f->>'size')::int between smallest and biggest)) from jsonb_array_elements(two) f);
  assert cast_line(me, k) = two, 'walking off changes nothing';
  assert land_fish(me, k) is null, 'still ten seconds';
  update players set line_at = now() - interval '10 seconds' where id = me;
  assert land_fish(me, k) = two and land_fish(me, k) is null;

  -- one place left in the bag: one fish; none left: no cast
  update players set fish = (select jsonb_agg(rod) from generate_series(1, 11)) where id = me;
  assert jsonb_array_length(cast_line(me, k)) = 1;
  update players set line_at = now() - interval '10 seconds' where id = me;
  assert jsonb_array_length(land_fish(me, k)) = 12 and cast_line(me, k) is null;

  -- the other tools cost what they did
  update players set coins = 20 where id = me;
  assert buy_tool(me, k, 'axe') = 12 and buy_tool(me, k, 'hammer') = 0;
end $$;
set local role anon;
do $$ begin assert my_tools('test-netter', 'test-netter-secret') = array['net', 'axe', 'hammer']; end $$;
rollback;
