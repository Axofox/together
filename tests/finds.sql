-- Run in an isolated database after migrations. Test data rolls back.
begin;
create function pg_temp.fails(q text, want text) returns void language plpgsql as $$
declare said text;
begin
  begin execute q; exception when raise_exception then get stacked diagnostics said = message_text; end;
  assert said is not distinct from want, format('%s: %s instead of %s', q, said, want);
end $$;
do $$
declare me text := 'test-finder'; k text := 'test-finder-secret'; a text := format('%L, %L', me, k); pal text := 'test-finder-2'; l jsonb; r jsonb; s bigint; what text; n int;
begin
  perform join_island(me, k, 'Finder', 2::smallint, 8, 7); perform join_island(pal, k, 'Finder Two', 3::smallint, 8, 7);
  update players set coins = 0 where id in (me, pal);
  assert (select sum(w) from find_kinds()) = 100;
  assert my_finds(me, k) = '{}' and my_finds(me, 'wrong-secret-wrong') is null;
  -- what lies there: one or two, asking again changes nothing
  delete from finds; insert into finds values (1, 'star');
  l := island_finds(); n := jsonb_array_length(l -> 'list');
  assert n between 1 and 2 and island_finds() -> 'list' = l -> 'list', l::text;
  assert (l ->> 'next')::int between 0 and 360000 and (l -> 'list' -> 0 ->> 'ms')::int between 240000 and 600000, l::text;
  assert not exists (select from finds where slot = 1), 'old ones are tidied away';
  -- first come, first served
  s := (l -> 'list' -> 0 ->> 'slot')::bigint; what := l -> 'list' -> 0 ->> 'kind';
  perform pg_temp.fails(format('select pick_find(%L, %L, %s)', me, 'wrong-secret-wrong', s), 'unknown player');
  r := pick_find(me, k, s); assert r -> 'finds' = jsonb_build_object(what, 1), r::text;
  perform pg_temp.fails(format('select pick_find(%L, %L, %s)', pal, k, s), 'It is gone. Somebody was faster.');
  assert jsonb_array_length(island_finds() -> 'list') = n - 1, 'gone for everyone';
  insert into finds values (2, 'star'); perform pg_temp.fails(format('select pick_find(%s, 2)', a), 'It is gone. Somebody was faster.');
  -- sell
  update players set finds = '{"cog": 3, "star": 1, "beetle": 1}' where id = me;
  perform pg_temp.fails(format('select sell_find(%s, %L, 4)', a, 'cog'), 'You don''t have that many');
  perform pg_temp.fails(format('select sell_find(%s, %L, 0)', a, 'cog'), 'You don''t have that many');
  perform pg_temp.fails(format('select sell_find(%s, %L, -2)', a, 'cog'), 'You don''t have that many');
  perform pg_temp.fails(format('select sell_find(%s, %L, null)', a, 'cog'), 'You don''t have that many');
  perform pg_temp.fails(format('select sell_find(%s, %L, 1)', a, 'crown'), 'You don''t have that many');
  r := sell_find(me, k, 'cog', 2); assert r = '{"coins": 6, "finds": {"cog": 1, "star": 1, "beetle": 1}}', r::text;
  r := sell_find(me, k, 'beetle', 1); assert r = '{"coins": 56, "finds": {"cog": 1, "star": 1}}', r::text;
  -- show at home
  perform pg_temp.fails(format('select show_find(%s, %L)', a, 'star'), 'You have no home yet');
  insert into buildings (owner, kind, level, x, y, done_at) values (me, 'home', 1, 400, 400, now());
  r := show_find(me, k, 'star'); assert r -> 'shown' = '["star"]' and r -> 'finds' = '{"cog": 1}', r::text;
  perform pg_temp.fails(format('select show_find(%s, %L)', a, 'key'), 'You don''t have that many');
  update players set finds = '{"cog": 1, "star": 1}' where id = me;
  perform pg_temp.fails(format('select show_find(%s, %L)', a, 'star'), 'One of these stands there already');
  perform pg_temp.fails(format('select unshow_find(%s, %L)', a, 'cog'), 'It does not stand there');
  perform show_find(me, k, 'cog'); r := unshow_find(me, k, 'star'); assert r -> 'shown' = '["cog"]' and r -> 'finds' = '{"star": 2}', r::text;
  -- taking the home down puts it back into the bag
  assert remove_building(me, k, (select id from buildings where owner = me)) is not null;
  assert my_finds(me, k) = '{"cog": 1, "star": 2}', my_finds(me, k)::text;
  assert has_column_privilege('anon', 'public.buildings', 'shown', 'SELECT'), 'friends see the stand';
  assert not has_column_privilege('anon', 'public.players', 'finds', 'SELECT') and not has_table_privilege('anon', 'public.finds', 'UPDATE');
end $$;
rollback;
