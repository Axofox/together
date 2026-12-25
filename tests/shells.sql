-- Run in an isolated database after migrations. Test data rolls back.
begin;
create function pg_temp.fails(q text, want text) returns void language plpgsql as $$
declare said text;
begin
  begin execute q; exception when raise_exception then get stacked diagnostics said = message_text; end;
  assert said is not distinct from want, format('%s: %s instead of %s', q, said, want);
end $$;
do $$
declare me text := 'test-shells'; k text := 'test-shells-secret'; pal text := 'test-shells-2'; l jsonb; o jsonb; r jsonb; a text := format('%L, %L', me, k); t bigint; n numeric;
begin
  perform join_island(me, k, 'Sheller', 2::smallint, 8, 7); perform join_island(pal, k, 'Sheller Two', 3::smallint, 8, 7);
  assert (select array_agg(c order by c) from (select count(*) c from shell_kinds() group by rare, of) q) = '{2,2,2,2,4,4,4,4,9,9,9,9}';
  -- the tide: ten shells, the same when you ask again, others for a friend
  l := my_shells(me, k); o := my_shells(pal, k); t := (l ->> 'tide')::bigint;
  assert my_shells(me, 'wrong-secret-wrong') is null;
  assert jsonb_array_length(l -> 'kinds') = 10 and not l -> 'kinds' @> 'null' and (l ->> 'ms')::int between 0 and 720000 and l -> 'bag' = '{}' and (l ->> 'taken')::int = 0, l::text;
  assert my_shells(me, k) = l and o -> 'kinds' <> l -> 'kinds', 'your own shells';
  -- pick up: each once, only from this tide
  perform pg_temp.fails(format('select pick_shell(%L, %L, %s, 0)', me, 'wrong-secret-wrong', t), 'unknown player');
  perform pg_temp.fails(format('select pick_shell(%s, %s, 0)', a, t - 1), 'The sea has taken it back.');
  perform pg_temp.fails(format('select pick_shell(%s, null, 0)', a), 'The sea has taken it back.');
  perform pg_temp.fails(format('select pick_shell(%s, %s, 10)', a, t), 'There is no shell');
  perform pg_temp.fails(format('select pick_shell(%s, %s, null)', a, t), 'There is no shell');
  r := pick_shell(me, k, t, 3); assert r = jsonb_build_object('taken', 8, 'bag', jsonb_build_object(l -> 'kinds' ->> 3, 1)), r::text;
  perform pg_temp.fails(format('select pick_shell(%s, %s, 3)', a, t), 'You have this one already');
  for i in 0..9 loop if i <> 3 then r := pick_shell(me, k, t, i); end if; end loop;
  assert (r ->> 'taken')::int = 1023 and (select sum(value::int) from jsonb_each_text(r -> 'bag')) = 10, r::text;
  assert (my_shells(pal, k) ->> 'taken')::int = 0, 'a friend still has all ten';
  -- a new tide: ten again, the bag stays
  update players set shell_tide = t - 1 where id = me;
  assert (my_shells(me, k) ->> 'taken')::int = 0; r := pick_shell(me, k, t, 0); assert (r ->> 'taken')::int = 1 and (select sum(value::int) from jsonb_each_text(r -> 'bag')) = 11, r::text;
  -- how rare: 75, 20 and 5 of 100, and every kind turns up
  select count(*) filter (where q.rare = 'rare') * 100.0 / count(*) into n from (select s.rare from generate_series(1, 6000) i join shell_kinds() s on s.kind = _shell_at(me, i, i % 10, 'moonlight')) q;
  assert n between 3.5 and 6.5, n::text;
  assert (select count(distinct _shell_at(me, i, 1, 'moonlight')) from generate_series(1, 6000) i) = 60;
  -- half of them from the picked collection, the others in equal parts
  assert (select bool_and(q.c between case when q.o = 'moonlight' then 47 else 14 end and case when q.o = 'moonlight' then 53 else 20 end) from (select s.of as o, count(*) * 100.0 / 6000 c from generate_series(1, 6000) i join shell_kinds() s on s.kind = _shell_at(me, i, i % 10, 'moonlight') group by s.of) q);
  -- picking a collection counts from the next tide on: what lies there stays
  l := my_shells(me, k); assert l ->> 'pick' = 'storybook';
  assert choose_shells(me, k, 'clockwork') = 'clockwork'; assert my_shells(me, k) -> 'kinds' = l -> 'kinds' and my_shells(me, k) ->> 'pick' = 'clockwork';
  perform choose_shells(me, k, 'deepblue'); assert my_shells(me, k) -> 'kinds' = l -> 'kinds', 'changing your mind changes nothing either';
  update players set shell_pick_from = t where id = me; assert my_shells(me, k) -> 'kinds' = (select jsonb_agg(_shell_at(me, t, i, 'deepblue') order by i) from generate_series(0, 9) i);
  perform pg_temp.fails(format('select choose_shells(%s, %L)', a, 'socks'), 'There is no such collection');
  -- the tailor: spares, then a full collection
  update players set shells = '{"fan_peach": 3, "whelk": 2, "clam": 2, "nautilus": 1}', coins = 10 where id = me;
  r := sell_shells(me, k); assert r = '{"coins": 22, "bag": {"fan_peach": 1, "whelk": 1, "clam": 1, "nautilus": 1}, "sold": {}}', r::text;
  perform pg_temp.fails(format('select sell_shells(%s)', a), 'You have no spare shells');
  perform pg_temp.fails(format('select sell_shells(%s, %L)', a, 'storybook'), 'This collection is not complete yet');
  perform pg_temp.fails(format('select sell_shells(%s, %L)', a, 'socks'), 'There is no such collection');
  update players set shells = (select jsonb_object_agg(kind, case kind when 'whelk' then 2 else 1 end) from shell_kinds() where of = 'storybook') || '{"cog_brass": 1}' where id = me;
  r := sell_shells(me, k, 'storybook'); assert r = '{"coins": 322, "bag": {"whelk": 1, "cog_brass": 1}, "sold": {"storybook": 1}}', r::text;
  -- swaps
  update players set shells = '{"fan_peach": 2, "whelk": 6}' where id = me; update players set shells = '{"clam": 2, "auger": 1}' where id = pal;
  perform pg_temp.fails(format('select offer_swap(%s, %L, %L)', a, 'fan_peach', 'fan_peach'), 'There is no such swap');
  perform pg_temp.fails(format('select offer_swap(%s, %L, %L)', a, 'fan_peach', 'sock'), 'There is no such swap');
  r := offer_swap(me, k, 'fan_peach', 'clam'); n := (r -> 'open' -> 0 ->> 'id')::bigint;
  assert r -> 'bag' = '{"fan_peach": 1, "whelk": 6}' and jsonb_array_length(r -> 'open') = 1 and r -> 'open' -> 0 ->> 'name' = 'Sheller', r::text;
  perform pg_temp.fails(format('select offer_swap(%s, %L, %L)', a, 'fan_peach', 'clam'), 'You have no spare one of these');
  perform offer_swap(me, k, 'whelk', 'auger'); r := offer_swap(me, k, 'whelk', 'snail');
  perform pg_temp.fails(format('select offer_swap(%s, %L, %L)', a, 'whelk', 'cowrie'), 'You have three swaps open already');
  perform pg_temp.fails(format('select take_swap(%s, %s)', a, n), 'This is your own swap');
  perform pg_temp.fails(format('select cancel_swap(%L, %L, %s)', pal, k, n), 'This swap is gone');
  perform pg_temp.fails(format('select take_swap(%L, %L, %s)', pal, k, r -> 'open' -> 1 ->> 'id'), 'You have no spare one of these');
  o := take_swap(pal, k, n::bigint); assert o -> 'bag' = '{"clam": 1, "auger": 1, "fan_peach": 1}' and jsonb_array_length(o -> 'open') = 2, o::text;
  perform pg_temp.fails(format('select take_swap(%L, %L, %s)', pal, k, n), 'Somebody was faster. This swap is gone.');
  r := my_swaps(me, k); assert r -> 'bag' = '{"clam": 1, "whelk": 4, "fan_peach": 1}' and r -> 'done' = jsonb_build_array(jsonb_build_object('id', n, 'name', 'Sheller Two', 'give', 'fan_peach', 'want', 'clam')), r::text;
  assert my_swaps(me, k, array[n::bigint]) -> 'done' = '[]';
  r := cancel_swap(me, k, (r -> 'open' -> 0 ->> 'id')::bigint); assert (r -> 'bag' ->> 'whelk')::int = 5 and jsonb_array_length(r -> 'open') = 1, r::text;
  perform pg_temp.fails(format('select my_swaps(%L, %L)', me, 'wrong-secret-wrong'), 'unknown player');
  assert not has_column_privilege('anon', 'public.players', 'shells', 'SELECT') and not has_function_privilege('anon', 'public._shell_at(text, bigint, int, text)', 'EXECUTE');
end $$;
rollback;
