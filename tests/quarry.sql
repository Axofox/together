-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-digger'; k text := 'test-digger-secret'; r jsonb; b public.buildings;
  later constant text := 'update players set stone_at = now() - interval ''7 seconds'' where id = ''test-digger''';
begin
  perform join_island(me, k, 'Dig', 2::smallint, 8, 7);
  delete from buildings; update village set wood = 1000, stone = 0 where id = 1; update players set coins = 0 where id = me;

  -- a stone: one for the village, 2 coins, 4 stamina, and not faster than one in 6 seconds
  r := break_stone(me, k);
  assert r = '{"coins": 2, "stone": 1}', r::text;
  assert (select stamina from players where id = me) = 96;
  begin perform break_stone(me, k); assert false, 'too fast'; exception when raise_exception then assert sqlerrm like '%still whole%', sqlerrm; end;
  execute later;
  begin perform break_stone(me, 'wrong-secret-wrong'); assert false, 'wrong secret'; exception when raise_exception then assert sqlerrm like '%unknown%', sqlerrm; end;
  update players set stamina = 3.9 where id = me;
  assert break_stone(me, k) is null, 'too tired';
  assert (select stone from village where id = 1) = 1;
  -- a happy villager pays one less
  update players set happy_until = now() + interval '1 minute' where id = me;
  assert (break_stone(me, k) ->> 'stone')::int = 2;
  update players set carrying = 'wood', stamina = 100 where id = me; execute later;
  begin perform break_stone(me, k); assert false, 'log in hand'; exception when raise_exception then assert sqlerrm like '%log%', sqlerrm; end;

  -- homes: levels 1 to 3 need no stone, level 4 takes 40 and level 5 takes 80
  update players set carrying = null, coins = 5000 where id = me;
  b := build(me, k, 'home', 40, 40, 0);
  for i in 2..3 loop update buildings set done_at = now() where id = b.id; perform upgrade_home(me, k, b.id); end loop;
  assert (select stone from village where id = 1) = 2;
  update buildings set done_at = now() where id = b.id; update village set stone = 39 where id = 1;
  begin perform upgrade_home(me, k, b.id); assert false, 'not enough stone'; exception when raise_exception then assert sqlerrm = 'The quarry needs 40 stone', sqlerrm; end;
  assert (select coins from players where id = me) = 5000 - 30 - 90 - 250 and (select wood from village where id = 1) = 930, 'nothing is taken when something is missing';
  update village set stone = 125 where id = 1;
  perform upgrade_home(me, k, b.id); update buildings set done_at = now() where id = b.id; perform upgrade_home(me, k, b.id);
  assert (select (wood, stone) = (710, 5) from village where id = 1);
  assert (select paid from buildings where id = b.id) = 2670;
  assert chop_cost('oak') = 4 and chop_cost('pine') = 3 and chop_cost(null) = 3;
end $$;
set local role anon;
do $$ begin
  assert (select sum(stone) from home_costs()) = 120;
  begin perform stone_at from players; assert false, 'anon reads stone_at'; exception when insufficient_privilege then null; end;
  begin update village set stone = 999; assert not found, 'anon writes the village'; exception when insufficient_privilege then null; end;
  begin perform _pay_home('x', 4); assert false, 'anon pays'; exception when insufficient_privilege then null; end;
end $$;
rollback;
