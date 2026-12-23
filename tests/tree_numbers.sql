-- Run in an isolated database after migrations. Test data rolls back.
begin;
create function pg_temp.draft(ids text[]) returns void language sql as $$
  insert into island_edits (slot, state) select 'draft', jsonb_build_object('version', 1, 'objects', jsonb_agg(
      jsonb_build_object('id', id, 'type', case when id like 'fence%' then 'Fence' else 'pine_A' end, 'x', 100 + n * 10, 'y', 100) order by n)) from unnest(ids) with ordinality u(id, n)
  on conflict (slot) do update set state = excluded.state $$;
create function pg_temp.numbers() returns jsonb language sql as $$
  select jsonb_object_agg(o ->> 'id', o -> 'tree') from island_edits, jsonb_array_elements(state -> 'objects') o where slot = 'live' and o ? 'tree' $$;
do $$
declare me text := 'test-planter'; k text := 'test-planter-secret'; dev uuid := gen_random_uuid(); said text;
begin
  perform join_island(me, k, 'Rowan', 2::smallint, 8, 7);
  delete from island_edits; delete from cut_trees; delete from buildings; delete from gardens;
  perform pg_temp.draft(array['a', 'fence1', 'b', 'c', 'd']);
  begin perform publish_island(); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'not a studio developer', said; end;
  insert into auth.users (id) values (dev); insert into studio_developers (user_id) values (dev);
  perform set_config('request.jwt.claim.sub', dev::text, true); perform set_config('request.jwt.claims', jsonb_build_object('sub', dev)::text, true);

  -- the island of today: published without numbers, c (place 2) is a stump, an old row from an earlier island is left over
  insert into island_edits (slot, state) select 'live', state from island_edits where slot = 'draft';
  assert (select array_agg(tree order by tree) from _island_trees()) = array[0, 1, 2, 3], 'the place counts';
  insert into cut_trees (tree, cut_at, cut_by) values (2, now(), me), (50, now(), me);
  assert (select tree from _forest() where stump) = 2;

  -- a tree in front of the stump is deleted, one is new: every tree keeps its number
  perform pg_temp.draft(array['new', 'b', 'c', 'fence1', 'd']); perform publish_island();
  assert pg_temp.numbers() = '{"b": 1, "c": 2, "d": 3, "new": 51}', pg_temp.numbers()::text;
  assert (select x from _island_trees() where tree = 2) = 130, 'the stump is still c';
  assert (select array_agg(tree) from _forest() where stump) = array[2];
  assert not (select state -> 'objects' from island_edits where slot = 'draft') @> '[{"tree": 2}]', 'the draft stays as it is';
  assert (select state ->> 'version' from island_edits where slot = 'live') = '1' and (select jsonb_array_length(state -> 'objects') from island_edits where slot = 'live') = 5;

  -- moved to another place in the list, published twice, a doubled id, and back after it was deleted
  perform pg_temp.draft(array['d', 'c', 'new', 'c']); perform publish_island(); perform publish_island();
  assert (select array_agg((o ->> 'tree')::int order by i) from island_edits, jsonb_array_elements(state -> 'objects') with ordinality e(o, i) where slot = 'live') = array[3, 2, 51, 53], 'a number is never used twice';
  perform pg_temp.draft(array['b', 'c', 'd']); perform publish_island();
  assert (pg_temp.numbers() ->> 'c')::int = 2 and (pg_temp.numbers() ->> 'b')::int > 51, pg_temp.numbers()::text;

  -- an island without trees, and the first one ever
  perform pg_temp.draft(array['fence1']); perform publish_island();
  assert (select count(*) from _island_trees()) = 0;
  delete from island_edits where slot = 'live'; delete from cut_trees; perform pg_temp.draft(array['a', 'b']); perform publish_island();
  assert pg_temp.numbers() = '{"a": 0, "b": 1}';
  assert not has_function_privilege('anon', 'public.publish_island()', 'EXECUTE') and has_function_privilege('authenticated', 'public.publish_island()', 'EXECUTE');
end $$;
rollback;
