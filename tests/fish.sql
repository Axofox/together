-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-fisher'; k text := 'test-fisher-secret'; f jsonb; bag jsonb; seen int;
begin
  perform join_island(me, k, 'Finn', 2::smallint, 8, 7);
  update players set orders_day = _order_day(), orders_done = '{0,1,2}' where id = me;      -- today's orders are done: the tavern buys everything
  assert my_fish(me, k) = '[]' and my_fish(me, 'wrong-secret-wrong') is null;
  assert land_fish(me, k) is null and sell_fish(me, k) is null, 'no line, no fish, no coins';
  assert cast_line(me, 'wrong-secret-wrong') is null;

  -- ten seconds, and walking off does not change the fish
  f := cast_line(me, k);
  assert exists (select from fish_kinds() where name = f->>'name' and (f->>'size')::int between smallest and biggest);
  assert land_fish(me, k) is null, 'too early';
  assert cast_line(me, k) = f, 'the same fish is still on the hook';
  update players set line_at = now() - interval '10 seconds' where id = me;
  assert land_fish(me, 'wrong-secret-wrong') is null;
  assert land_fish(me, k) = jsonb_build_array(f);
  assert land_fish(me, k) is null, 'one cast, one fish';

  -- no fishing with a log, or with a full bag
  update players set carrying = 'wood' where id = me;
  assert cast_line(me, k) is null;
  update players set carrying = null, fish = (select jsonb_agg(f) from generate_series(1, 12)) where id = me;
  assert cast_line(me, k) is null, 'the bag is full';

  -- let the pike go, sell the rest: 1 + 2 + 2 + 12
  update players set coins = 20, fish = '[{"name":"perch","size":20},{"name":"pike","size":60},{"name":"trout","size":30},{"name":"carp","size":40},{"name":"golden fish","size":12}]' where id = me;
  assert release_fish(me, 'wrong-secret-wrong', 1) is null and release_fish(me, k, -1) is null;
  assert jsonb_array_length(release_fish(me, k, 1)) = 4;
  assert jsonb_array_length(release_fish(me, k, 9)) = 4;
  assert sell_fish(me, 'wrong-secret-wrong') is null;
  assert sell_fish(me, k) = 37;
  assert sell_fish(me, k) is null and (select coins from players where id = me) = 37 and my_fish(me, k) = '[]';

  -- all kinds bite, the perch far more often than the golden fish
  create temp table bites (name text);
  for i in 1..3000 loop
    update players set line = null where id = me;
    insert into bites select cast_line(me, k)->>'name';
  end loop;
  select count(distinct name) into seen from bites; assert seen = 5;
  assert (select count(*) from bites where name = 'golden fish') between 45 and 150;
  assert (select count(*) from bites where name = 'perch') between 800 and 1120;
end $$;
-- the bag is private: only its owner can ask for it
set local role anon;
do $$ begin
  begin perform fish from players; assert false, 'anon reads bags'; exception when insufficient_privilege then null; end;
  begin update players set fish = '[]'; assert false, 'anon writes bags'; exception when insufficient_privilege then null; end;
  assert my_fish('test-fisher', 'test-fisher-secret') = '[]';
end $$;
rollback;
