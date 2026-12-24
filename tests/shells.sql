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
  assert (select array_agg(c order by c) from (select count(*) c from shell_kinds() group by rare) q) = '{2,4,9}';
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
  select count(*) filter (where q.rare = 'rare') * 100.0 / count(*) into n from (select s.rare from generate_series(1, 6000) i join shell_kinds() s on s.kind = _shell_at(me, i, i % 10)) q;
  assert n between 3.5 and 6.5, n::text;
  assert (select count(distinct _shell_at(me, i, 1)) from generate_series(1, 2000) i) = 15;
  assert not has_column_privilege('anon', 'public.players', 'shells', 'SELECT') and not has_function_privilege('anon', 'public._shell_at(text, bigint, int)', 'EXECUTE');
end $$;
rollback;
