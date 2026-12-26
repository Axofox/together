-- Run in an isolated database after migrations. Test data rolls back.
begin;
create function pg_temp.fails(q text, want text) returns void language plpgsql as $$
declare said text;
begin
  begin execute q; exception when raise_exception then get stacked diagnostics said = message_text; end;
  assert said is not distinct from want, format('%s: %s instead of %s', q, said, want);
end $$;
do $$
declare me text := 'test-cobbler'; k text := 'test-cobbler-secret'; a text := format('%L, %L', me, k);
begin
  perform join_island(me, k, 'Cobbler', 2::smallint, 8, 7);
  update players set coins = 400 where id = me;
  assert my_shoes(me, k) = '{"shoes": [], "shoe": null}' and my_shoes(me, 'wrong-secret-wrong') is null;
  perform pg_temp.fails(format('select buy_shoes(%L, %L, %L)', me, 'wrong-secret-wrong', 'clogs'), 'unknown player');
  perform pg_temp.fails(format('select buy_shoes(%s, %L)', a, 'slippers'), 'The tailor does not sell that');
  perform pg_temp.fails(format('select buy_shoes(%s, null)', a), 'The tailor does not sell that');
  perform pg_temp.fails(format('select buy_shoes(%s, %L)', a, 'steamers'), 'You need 850 coins');
  assert buy_shoes(me, k, 'wings') = 80 and buy_shoes(me, k, 'bunnies') = 35 and buy_shoes(me, k, 'clogs') = 10;
  perform pg_temp.fails(format('select buy_shoes(%s, %L)', a, 'wings'), 'These shoes are yours already');
  assert my_shoes(me, k) = '{"shoes": ["wings", "bunnies", "clogs"], "shoe": "clogs"}', 'bought is worn';
  perform wear_shoes(me, k, 'wings'); assert my_shoes(me, k) ->> 'shoe' = 'wings';
  perform pg_temp.fails(format('select wear_shoes(%s, %L)', a, 'frogs'), 'These shoes are not yours');
  perform wear_shoes(me, k, null); assert my_shoes(me, k) ->> 'shoe' is null and jsonb_array_length(my_shoes(me, k) -> 'shoes') = 3;
  update players set coins = 1075 where id = me;
  assert buy_shoes(me, k, 'ducks') = 995 and buy_shoes(me, k, 'frogs') = 855 and buy_shoes(me, k, 'steamers') = 5, 'the other prices';
  assert not has_column_privilege('anon', 'public.players', 'shoes', 'SELECT');
end $$;
rollback;
