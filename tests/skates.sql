-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-skater'; k text := 'test-skater-secret';
begin
  perform join_island(me, k, 'Skater', 2::smallint, 8, 7);
  update players set coins = 9 where id = me;
  assert buy_tool(me, k, 'spoons') is null, '10 coins';
  update players set coins = 1300 where id = me;
  assert buy_tool(me, 'wrong-secret-wrong', 'spoons') is null;
  assert buy_tool(me, k, 'spoons') = 1290 and my_tools(me, k) = array['spoons'];
  assert buy_tool(me, k, 'spoons') is null, 'one pair of a kind is enough';
  assert buy_tool(me, k, 'royals') = 390 and buy_tool(me, k, 'swans') = 140 and buy_tool(me, k, 'runners') = 80 and buy_tool(me, k, 'trout') = 55, 'any order, as many pairs as you like';
  assert buy_tool(me, k, 'axe') = 47 and buy_tool(me, k, 'hammer') = 35, 'the tool shop as before';
  assert buy_tool(me, k, 'sledge') is null;
end $$;
rollback;
