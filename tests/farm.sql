-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-farmer-1'; k text := 'test-farmer-secret'; you text := 'test-guest-01'; y text := 'test-guest-secret'; r jsonb; f public.farm; failed boolean; minute bigint := 60000;
begin
  perform join_island(me, k, 'Fern', 2::smallint, 8, 7); perform join_island(you, y, 'Gus', 1::smallint, 8, 7);
  update farm set owner = null, laid_at = 0, taken = 0, kitchen = 0, jar = 0;
  update village set wood = 24; update players set coins = 120 where id in (me, you);
  assert farmer() is null and my_eggs(me, k) = 0 and my_eggs(me, 'wrong-secret-wrong') is null;

  -- wood, coins, and only one farmer
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm like '%needs 25 wood'; end; assert failed;
  update village set wood = 60; update players set coins = 119 where id = me;
  begin perform farm_claim(me, k); failed := false; exception when others then failed := sqlerrm = 'You need 120 coins'; end; assert failed;
  assert (select wood from village) = 60, 'no coins, no wood taken';
  begin perform farm_claim(me, 'wrong-secret-wrong'); failed := false; exception when others then failed := true; end; assert failed;
  update players set coins = 130 where id = me;
  f := farm_claim(me, k);
  assert f.owner = me and (select coins from players where id = me) = 10 and (select wood from village) = 35 and farmer()->>'name' = 'Fern' and not (farmer()->>'gone')::boolean;
  begin perform farm_claim(you, y); failed := false; exception when others then failed := sqlerrm = 'Somebody else is the farmer'; end; assert failed;
  begin perform farm_claim(me, k); failed := false; exception when others then failed := true; end; assert failed;

  -- an egg a minute, twelve at most, taking one lets the hens go on
  assert (farm_collect(me, k, 12)->>'got')::int = 0;
  update farm set laid_at = _now_ms() - 3.5 * minute;
  r := farm_collect(me, k, 1); assert (r->>'got')::int = 1 and (r->>'eggs')::int = 1 and _eggs((r->'farm'->>'laid_at')::bigint) = 2;
  update farm set laid_at = _now_ms() - 500 * minute;
  r := farm_collect(me, k, 1); assert _eggs((r->'farm'->>'laid_at')::bigint) = 11, 'full nests stopped the clock';
  r := farm_collect(me, k, 99); assert (r->>'got')::int = 11 and (r->>'eggs')::int = 13 and (r->'farm'->>'taken')::int = 13;
  assert (farm_collect(me, k, -5)->>'got')::int = 0;
  begin perform farm_collect(you, y, 1); failed := false; exception when others then failed := true; end; assert failed, 'no egg thieves';

  -- the tavern: no eggs, no omelette; then 3 coins an egg, and two coins for the farmer
  assert buy_omelette(you, y) is null and sell_eggs(you, y) is null and sell_eggs(me, 'wrong-secret-wrong') is null;
  assert sell_eggs(me, k) = 10 + 39; assert sell_eggs(me, k) is null and (select kitchen from farm) = 13;
  update players set stamina = 5, stamina_at = now() where id = you;
  assert buy_omelette(you, 'wrong-secret-wrong') is null; assert (select kitchen from farm) = 13;
  assert buy_omelette(you, y) = 114; assert (select stamina from players where id = you) = 100;
  assert buy_omelette(me, k) = 43; assert (select kitchen = 11 and jar = 2 from farm), 'no share of your own breakfast';
  assert (farm_collect(me, k, 0)->>'coins')::int = 45; assert (select jar from farm) = 0;
  update players set coins = 5 where id = you; assert buy_omelette(you, y) is null; assert (select kitchen from farm) = 11;

  -- away for a week: somebody else takes over, half the coins and the jar go back
  update players set coins = 120 where id = you; update farm set jar = 4;
  update players set updated_at = now() - interval '8 days' where id = me;
  assert (farmer()->>'gone')::boolean;
  f := farm_claim(you, y); assert f.owner = you and f.jar = 0 and (select coins from players where id = me) = 45 + 64;
  begin perform farm_leave(me, k); failed := false; exception when others then failed := true; end; assert failed;
  assert farm_leave(you, y) = 60; assert (select owner from farm) is null;
  update players set coins = 6 where id = you; assert buy_omelette(you, y) = 0; assert (select jar from farm) = 0, 'no farmer, no jar';
end $$;
set local role anon;
do $$ begin
  begin perform eggs from players; assert false, 'anon reads eggs'; exception when insufficient_privilege then null; end;
  begin update farm set owner = 'x'; assert false, 'anon writes the farm'; exception when insufficient_privilege then null; end;
  assert (select kitchen from farm) >= 0;
end $$;
rollback;
