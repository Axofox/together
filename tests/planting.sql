-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-planter'; k text := 'test-planter-secret'; pal text := 'test-planterpal'; k2 text := 'test-planterpal-secret'; said text;
begin
  perform join_island(me, k, 'Rowan', 2::smallint, 8, 7); perform join_island(pal, k2, 'Pal', 2::smallint, 8, 7);
  delete from island_edits where slot = 'live'; delete from cut_trees; delete from buildings; delete from gardens;
  update village set seeds_open = false where id = 1;
  -- tree 0 to 11 stand free, 12 at the lantern tree, 13 to 17 on the plots of the shops and the paths
  insert into island_edits (slot, state) select 'live', jsonb_build_object('objects', jsonb_agg(jsonb_build_object('type', 'pine_A', 'x', x, 'y', y) order by n))
    from (select n, 100 + n * 10 as x, 100 as y from generate_series(0, 11) n union all values (12, -94, -40), (13, -150, 0), (14, -160, -20), (15, -126, -18), (16, -144, -28), (17, -126, -5)) t;
  assert forest() = '{"left": 12, "free": 12, "growing": 0, "stumps": 0, "open": false}', forest()::text;
  begin perform buy_tree_seeds(me, k, 'pine', 1); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Tree seeds come when only 10 trees are left', said; end;
  assert not chop_tree(me, k, 12) and not chop_tree(me, k, 99), 'only trees that stand there';

  -- a stump stays, and the last 10 are protected
  assert chop_tree(me, k, 0); perform deliver(me, k);
  assert not (forest() ->> 'open')::boolean;
  assert chop_tree(me, k, 1); perform deliver(me, k);
  assert forest() = '{"left": 10, "free": 10, "growing": 0, "stumps": 2, "open": true}', forest()::text;
  update cut_trees set cut_at = now() - interval '9 days';
  assert not chop_tree(me, k, 0) and not chop_tree(me, k, 2) and not chop_tree(pal, k2, 2);

  -- seeds
  update players set coins = 10 where id = me;
  assert buy_tree_seeds(me, k, 'oak', 2) = '{"tree_oak": 2}';
  assert (select coins from players where id = me) = 4;
  begin perform buy_tree_seeds(me, k, 'oak', 2); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You need 6 coins', said; end;
  update players set coins = 0 where id = pal;
  assert buy_tree_seeds(pal, k2, 'pine', 1) = '{"tree_pine": 1}', 'a gift for empty pockets';
  begin perform buy_tree_seeds(pal, k2, 'pine', 1); assert false; exception when raise_exception then null; end;

  -- planting: 50 seconds, then the planter goes first
  begin perform plant_tree(me, k, 5, 'oak'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Something grows here already', said; end;
  begin perform plant_tree(me, k, 0, 'birch'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said like 'You have no seeds left%', said; end;
  assert plant_tree(me, k, 0, 'oak');
  assert my_shed(me, k) = '{"tree_oak": 1}';
  assert (select regrow_at - now() from cut_trees where tree = 0) = interval '50 seconds';
  assert forest() = '{"left": 10, "free": 10, "growing": 1, "stumps": 1, "open": true}', forest()::text;
  begin perform plant_tree(pal, k2, 0, 'pine'); assert false; exception when raise_exception then null; end;
  update players set tools = '{axe}';
  assert not chop_tree(me, k, 0), 'still growing';
  update cut_trees set regrow_at = now() where tree = 0;
  assert forest() = '{"left": 11, "free": 10, "growing": 0, "stumps": 1, "open": true}', forest()::text;
  assert not chop_tree(pal, k2, 0), 'not yet for others';
  assert not chop_tree(me, k, 3), 'and it does not free an old tree';
  assert chop_tree(me, k, 0);
  assert my_log(me, k) = 'oak', 'an oak grew where a pine stood';
  assert deliver(me, k) = 12;

  -- after 5 minutes it belongs to everyone
  perform plant_tree(me, k, 0, 'oak');
  update cut_trees set regrow_at = now() - interval '5 minutes' where tree = 0;
  assert (forest() ->> 'free')::int = 11;
  assert chop_tree(pal, k2, 7); perform deliver(pal, k2);
  assert (forest() ->> 'free')::int = 10;

  -- a home makes room
  insert into buildings (owner, kind, x, y, yaw) values (me, 'home', 130, 100, 0);
  assert (forest() ->> 'left')::int = 9, forest()::text;
  assert not has_function_privilege('anon', 'public._forest()', 'EXECUTE') and has_function_privilege('anon', 'public.forest()', 'EXECUTE');
end $$;
rollback;
