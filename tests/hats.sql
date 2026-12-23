-- Run in an isolated database after migrations. Test data rolls back.
begin;
create function pg_temp.fails(q text, want text) returns void language plpgsql as $$
declare said text;
begin
  begin execute q; exception when raise_exception then get stacked diagnostics said = message_text; end;
  assert said is not distinct from want, format('%s: %s instead of %s', q, said, want);
end $$;
do $$
declare me text := 'test-hatter'; k text := 'test-hatter-secret'; a text := format('%L, %L', me, k); b public.buildings;
begin
  perform join_island(me, k, 'Hatter', 2::smallint, 8, 7);
  update players set coins = 500 where id = me;
  assert my_hats(me, k) = '{"hats": [], "hat": null}' and my_hats(me, 'wrong-secret-wrong') is null;
  -- hats
  perform pg_temp.fails(format('select buy_hat(%L, %L, %L)', me, 'wrong-secret-wrong', 'straw'), 'unknown player');
  perform pg_temp.fails(format('select buy_hat(%s, %L)', a, 'crown'), 'The tool shop does not sell that');
  perform pg_temp.fails(format('select buy_hat(%s, null)', a), 'The tool shop does not sell that');
  perform pg_temp.fails(format('select buy_hat(%s, %L)', a, 'inventor'), 'You need 900 coins');
  assert buy_hat(me, k, 'teapot') = 150 and buy_hat(me, k, 'beanie') = 120;
  perform pg_temp.fails(format('select buy_hat(%s, %L)', a, 'teapot'), 'This hat is yours already');
  assert my_hats(me, k) = '{"hats": ["teapot", "beanie"], "hat": "beanie"}', 'bought is worn';
  perform wear_hat(me, k, 'teapot'); assert my_hats(me, k) ->> 'hat' = 'teapot';
  perform pg_temp.fails(format('select wear_hat(%s, %L)', a, 'straw'), 'This hat is not yours');
  perform wear_hat(me, k, null); assert my_hats(me, k) ->> 'hat' is null and jsonb_array_length(my_hats(me, k) -> 'hats') = 2;
  -- paint
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'door', 'berry'), 'You have no home yet');
  insert into buildings (owner, kind, level, x, y, done_at) values (me, 'home', 1, 400, 400, now() + interval '9 seconds');
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'door', 'berry'), 'The builders are still busy');
  update buildings set done_at = now() where owner = me;
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'wall', 'berry'), 'There is no such paint');
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'door', 'pink'), 'There is no such paint');
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'roof', 'sky'), 'The roof needs a home of level 2');
  b := paint_home(me, k, 'door', 'berry');
  assert b.door = 'berry' and b.roof is null and (select coins from players where id = me) = 95;
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'door', 'berry'), 'It has this colour already');
  update buildings set level = 2 where owner = me;
  b := paint_home(me, k, 'roof', 'sky');
  assert b.door = 'berry' and b.roof = 'sky' and (select coins from players where id = me) = 20;
  perform pg_temp.fails(format('select paint_home(%s, %L, %L)', a, 'door', 'moss'), 'You need 25 coins');
  b := paint_home(me, k, 'door', null);
  assert b.door is null and b.roof = 'sky' and (select coins from players where id = me) = 20, 'the first colour is free';
  assert not has_column_privilege('anon', 'public.players', 'hats', 'SELECT');
  assert has_column_privilege('anon', 'public.buildings', 'roof', 'SELECT'), 'friends see the colours';
end $$;
rollback;
