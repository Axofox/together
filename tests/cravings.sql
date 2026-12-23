-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-hungry'; k text := 'test-hungry-secret'; pal text := 'test-friend'; pk text := 'test-friend-secret'; r jsonb; seen text[];
begin
  assert crave(me, k) is null, 'new here';
  delete from players; delete from cut_trees; delete from island_edits where slot = 'live';
  update farm set owner = null, kitchen = 0, jar = 0;
  perform join_island(me, k, 'Hungry', 2::smallint, 8, 7);
  r := crave(me, k);
  assert r ->> 'what' is null and (r ->> 'next')::real between 230 and 240 and (r ->> 'happy')::real = 0, 'the first craving takes 4 minutes';
  assert crave(me, 'wrong-secret-wrong') is null;

  -- alone and without eggs: only what the tavern has
  for i in 1..60 loop
    update players set craving = null, crave_next = now() where id = me;
    seen := seen || (crave(me, k) ->> 'what');
  end loop;
  assert (select array_agg(distinct s order by s) from unnest(seen) s) = '{cider,kettle,soup}', seen::text;
  r := crave(me, k);
  assert (r ->> 'left')::real between 470 and 480;

  -- the wrong dish doesn't help, the right one does
  update players set coins = 100, stamina = 0, craving = 'soup' where id = me;
  assert buy_drink(me, k, 'kettle') = 95 and buy_drink(me, k, 'poison') is null and buy_drink(me, k, 'omelette') is null;
  assert crave(me, k) ->> 'what' = 'soup' and (crave(me, k) ->> 'happy')::real = 0;
  assert buy_drink(me, k, 'soup') = 91;
  assert (select stamina from players where id = me) = 100;
  r := crave(me, k);
  assert r ->> 'what' is null and (r ->> 'happy')::real = 300 and (r ->> 'next')::real = 1200, r::text;

  -- happy: a pine costs 2 instead of 3
  perform _tire(me, 'pine'); assert (select stamina from players where id = me) = 98;
  update players set happy_until = now() - interval '1 second' where id = me;
  perform _tire(me, 'pine'); assert (select stamina from players where id = me) = 95;

  -- ignored: it fades, nothing else happens
  update players set craving = 'cider', crave_until = now() - interval '1 second' where id = me;
  r := crave(me, k); assert r ->> 'what' is null and (r ->> 'next')::real = 1200 and (r ->> 'happy')::real = 0;
  perform buy_drink(me, k); assert (crave(me, k) ->> 'happy')::real = 0;

  -- the omelettes run out: another wish
  update players set craving = 'omelette', crave_until = now() + interval '8 minutes' where id = me;
  assert crave(me, k) ->> 'what' in ('cider', 'kettle', 'soup');
  update players set craving = 'omelette' where id = me; update farm set kitchen = 1 where id = 1;
  assert crave(me, k) ->> 'what' = 'omelette';

  -- a friend buys it: both glow, the friend pays, the farm sells an egg
  perform join_island(pal, pk, 'Pal', 1::smallint, 200, 200);
  assert treat_friend(pal, pk, me, 'cider') is null and treat_friend(pal, pk, pal, 'omelette') is null and treat_friend(pal, 'wrong-secret-wrong', me, 'omelette') is null;
  assert treat_friend(pal, pk, me, 'omelette') = 14;
  assert (crave(me, k) ->> 'happy')::real = 300 and (crave(pal, pk) ->> 'happy')::real = 300;
  assert (select stamina from players where id = me) = 100 and (select kitchen from farm where id = 1) = 0;
  assert treat_friend(pal, pk, me, 'omelette') is null, 'only once';

  -- company: a friend far away doesn't count, one at the table does, and both glow
  update players set happy_until = null, craving = 'company', crave_until = now() + interval '8 minutes' where id = me;
  update players set happy_until = null, craving = 'soup', crave_until = now() + interval '8 minutes' where id = pal;
  perform buy_drink(me, k); assert crave(me, k) ->> 'what' = 'company';
  update players set x = 10, y = 9 where id = pal;
  perform buy_drink(me, k);
  assert crave(me, k) ->> 'what' is null and (crave(me, k) ->> 'happy')::real = 300 and (crave(pal, pk) ->> 'happy')::real = 300;
  assert crave(pal, pk) ->> 'what' = 'soup', 'the friend keeps the own wish';
  -- everyone left: the innkeeper
  update players set happy_until = null, craving = 'company', crave_until = now() + interval '8 minutes' where id = me;
  update players set updated_at = now() - interval '5 minutes' where id = pal;
  perform buy_drink(me, k); assert (crave(me, k) ->> 'happy')::real = 300;
  -- back after a while: no craving in the first 4 minutes
  update players set craving = null, crave_next = now() - interval '1 hour' where id = pal;
  r := crave(pal, pk); assert r ->> 'what' is null and (r ->> 'next')::real = 240;
end $$;
-- the helpers stay private
set local role anon;
do $$ begin
  begin perform _glow('test-hungry', true); assert false, 'anon can call a helper'; exception when insufficient_privilege then null; end;
  assert crave('test-hungry', 'test-hungry-secret') is not null;
end $$;
rollback;
