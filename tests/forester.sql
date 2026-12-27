-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare me text := 'test-forester'; k text := 'test-forester-secret'; pal text := 'test-foresterpal'; k2 text := 'test-foresterpal-secret'; said text; s jsonb; was tid;
begin
  perform join_island(me, k, 'Rowan', 2::smallint, 8, 7); perform join_island(pal, k2, 'Pal', 2::smallint, 8, 7);
  delete from island_edits where slot = 'live'; delete from cut_trees; delete from buildings; delete from gardens; delete from forester_givers;
  update forester set jar = 0, tree = null, due = null, planted = 0;
  insert into island_edits (slot, state) select 'live', jsonb_build_object('objects', jsonb_agg(jsonb_build_object('type', case when n = 3 then 'birch_A' else 'pine_A' end, 'x', 100 + n * 10, 'y', 100) order by n))
    from generate_series(0, 19) n;
  update players set coins = 300, stamina = 100 where id in (me, pal);
  assert forester() = '{"jar": 0, "tree": null, "ms": null, "planted": 0, "givers": []}', forester()::text;
  assert chop_tree(me, k, 3); perform deliver(me, k); assert chop_tree(me, k, 9); perform deliver(me, k); assert chop_tree(me, k, 4); perform deliver(me, k);
  assert (forester() ->> 'tree') is null, 'it only works once it is paid';

  -- one jar for everyone
  update players set coins = 300 where id = me;
  begin perform forester_give(me, 'wrong-secret-wrong', 10); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  begin perform forester_give(me, k, -10); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The jar takes coins', said; end;
  begin perform forester_give(me, k, 350); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You need 350 coins', said; end;
  assert forester_give(me, k, 100) = 200 and forester_give(me, k, 80) = 120 and forester_give(pal, k2, 50) = 250;
  assert forester() -> 'givers' = '[{"name": "Rowan", "coins": 180}, {"name": "Pal", "coins": 50}]' and forester() ->> 'jar' = '230', forester()::text;
  assert forester_give(pal, k2, 250) = 80, 'only what still fits';
  begin perform forester_give(pal, k2, 1); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The jar is full already', said; end;

  -- one a minute, the nearest stump next
  s := forester(); assert s ->> 'tree' = '3' and s ->> 'ms' = '60000', s::text;
  assert (forest() ->> 'stumps')::int = 3, 'not planted yet';
  update forester set due = now() - interval '5 seconds';
  s := forester(); assert s ->> 'tree' = '4' and s ->> 'ms' = '55000' and s ->> 'planted' = '1', s::text;
  assert (select regrow_at = now() + interval '45 seconds' and planted_by = 'forester' from cut_trees where tree = 3);
  assert not chop_tree(pal, k2, 3), 'still growing';
  update cut_trees set regrow_at = now() where tree = 3;
  assert (forest() ->> 'free')::int = 18, 'free for everyone at once';
  assert chop_tree(pal, k2, 3); assert my_log(pal, k2) = 'birch', 'a birch again where a birch stood'; perform deliver(pal, k2);

  -- somebody plants the stump it is on its way to: it takes another one
  update players set shed = '{"tree_pine": 1}' where id = me;
  perform plant_tree(me, k, 4, 'pine');
  s := forester(); assert s ->> 'tree' = '3' and s ->> 'ms' = '60000' and s ->> 'planted' = '1', s::text;
  assert (select own from _forest() where tree = 4) is not null, 'and that tree is still its planter''s';

  -- nobody was here for a night: all done, in order, and it waits
  update forester set due = now() - interval '8 hours';
  s := forester(); assert s = jsonb_build_object('jar', 400, 'tree', null, 'ms', null, 'planted', 3, 'givers', s -> 'givers'), s::text;
  assert (select regrow_at from cut_trees where tree = 9) = now() - interval '8 hours' + interval '1 minute 50 seconds';
  assert forest() ->> 'left' = '19' and forest() ->> 'stumps' = '0', forest()::text;
  assert chop_tree(pal, k2, 9); assert forester() ->> 'tree' = '9' and forester() ->> 'ms' = '60000', 'a new stump, a new minute';
  -- a home on its stump: nothing to plant there
  insert into buildings (owner, kind, x, y, yaw) values (me, 'home', 190, 100, 0);
  update forester set due = now(); assert forester() ->> 'tree' is null and forester() ->> 'planted' = '3', forester()::text;

  -- the stump under the home can't be planted: asking again writes nothing, or all screens would ask each other for ever
  assert exists (select 1 from cut_trees where tree = 9 and regrow_at is null);
  update forester set jar = jar; select ctid into was from forester;
  perform forester(); perform forester();
  assert (select ctid from forester) = was, 'nothing new, nothing written';

  assert not has_table_privilege('anon', 'public.forester_givers', 'SELECT') and not has_table_privilege('anon', 'public.forester', 'UPDATE');
  assert not has_function_privilege('anon', 'public._forester_work()', 'EXECUTE') and has_function_privilege('anon', 'public.forester()', 'EXECUTE');
end $$;
rollback;
