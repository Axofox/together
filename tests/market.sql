-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-buyer-1'; k text := 'test-buyer-secret'; you text := 'test-owner-1'; y text := 'test-owner-secret'; r jsonb; failed boolean;
begin
  perform join_island(me, k, 'Pim', 2::smallint, 8, 7); perform join_island(you, y, 'Ola', 1::smallint, 8, 7);
  update farm set owner = null; update pasture set owner = null;
  update players set coins = 100, eggs = 0, goods = '{}' where id in (me, you);

  -- one thing each time, nobody runs the farm: the whole price is gone
  r := buy_goods(me, k, 'milk'); assert (r->>'coins')::int = 82 and r->'goods' = '{"milk": 1}' and (r->>'share')::int = 0;
  r := buy_goods(me, k, 'egg'); assert (r->>'coins')::int = 76 and (r->>'eggs')::int = 1;
  -- the owner of the farm gets half, never from their own farm
  update pasture set owner = you where id = 'cow'; update farm set owner = you where id = 1;
  r := buy_goods(me, k, 'milk'); assert (r->>'share')::int = 9 and r->>'owner' = you and (select coins from players where id = you) = 109;
  r := buy_goods(me, k, 'egg'); assert (r->>'share')::int = 3 and (select coins from players where id = you) = 112;
  r := buy_goods(you, y, 'milk'); assert (r->>'share')::int = 0 and (r->>'coins')::int = 94;
  -- too poor, unknown goods, wrong secret: nothing changes
  update players set coins = 11 where id = me;
  begin perform buy_goods(me, k, 'wool'); failed := false; exception when others then failed := sqlerrm = 'You need 12 coins'; end; assert failed;
  begin perform buy_goods(me, k, 'gold'); failed := false; exception when others then failed := sqlerrm = 'The market does not sell that'; end; assert failed;
  begin perform buy_goods(me, 'wrong-secret-wrong', 'egg'); failed := false; exception when others then failed := true; end; assert failed;
  assert (select coins from players where id = me) = 11;
  raise notice 'market ok';
end $$;
rollback;
