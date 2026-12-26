-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-thirsty'; k text := 'test-thirsty-secret'; pal text := 'test-barmate'; pk text := 'test-barmate-secret'; d record; seen text[];
begin
  delete from players; delete from cut_trees; delete from island_edits where slot = 'live';
  update farm set owner = null, kitchen = 0, jar = 0;
  perform join_island(me, k, 'Thirsty', 2::smallint, 8, 7);
  assert (crave(me, k) ->> 'menu')::int = 2, 'the game learns what is on the menu';

  -- every drink: price and stamina
  for d in select * from (values ('beer', 3, 32), ('vodka', 6, 68), ('tequila', 7, 78), ('palinca', 8, 88)) v(what, price, gives) loop
    update players set coins = d.price - 1, stamina = 0, stamina_at = now(), rest = null where id = me;
    assert buy_drink(me, k, d.what) is null; assert (select stamina from players where id = me) = 0, d.what || ': one coin short';
    update players set coins = d.price where id = me;
    assert buy_drink(me, 'wrong-secret-wrong', d.what) is null;
    assert buy_drink(me, k, d.what) = 0; assert (select stamina from players where id = me) = d.gives, d.what;
  end loop;

  -- a tab from before the update never fancies them, a new one does
  for i in 1..150 loop
    update players set craving = null, crave_next = now(), happy_until = null where id = me;
    seen := seen || (crave(me, k) ->> 'what');
  end loop;
  assert (select array_agg(distinct s order by s) from unnest(seen) s) = '{cider,kettle,soup}', seen::text;
  seen := null;
  for i in 1..200 loop
    update players set craving = null, crave_next = now() where id = me;
    seen := seen || (crave(me, k, 2) ->> 'what');
  end loop;
  assert (select array_agg(distinct s order by s) from unnest(seen) s) = '{beer,cider,kettle,palinca,soup,tequila,vodka}', seen::text;

  -- the right one makes you happy, and a friend can treat you
  update players set coins = 20, craving = 'palinca', crave_until = now() + interval '8 minutes' where id = me;
  perform buy_drink(me, k, 'beer'); assert crave(me, k, 2) ->> 'what' = 'palinca';
  perform buy_drink(me, k, 'palinca'); assert (crave(me, k, 2) ->> 'happy')::real = 300;
  perform join_island(pal, pk, 'Barmate', 1::smallint, 200, 200);
  update players set happy_until = null, craving = 'tequila', crave_until = now() + interval '8 minutes' where id = me;
  assert treat_friend(pal, pk, me, 'tequila') = 13;
end $$;
rollback;
