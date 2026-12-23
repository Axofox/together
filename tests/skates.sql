-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-skater'; k text := 'test-skater-secret';
begin
  perform join_island(me, k, 'Skater', 2::smallint, 8, 7);
  update players set coins = 39 where id = me;
  assert buy_tool(me, k, 'skates') is null, '40 coins';
  update players set coins = 60 where id = me;
  assert buy_tool(me, 'wrong-secret-wrong', 'skates') is null;
  assert buy_tool(me, k, 'skates') = 20 and my_tools(me, k) = array['skates'];
  assert buy_tool(me, k, 'skates') is null, 'one pair is enough';
  assert buy_tool(me, k, 'axe') = 12 and buy_tool(me, k, 'hammer') = 0, 'the tool shop as before';
  assert buy_tool(me, k, 'sledge') is null;
end $$;
rollback;
