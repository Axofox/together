-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-forester'; k text := 'test-forester-secret'; pal text := 'test-woodpal'; k2 text := 'test-woodpal-secret';
  b public.buildings; g public.gardens; said text;
begin
  perform join_island(me, k, 'Rowan', 2::smallint, 8, 7);
  delete from island_edits where slot = 'live'; delete from cut_trees;
  insert into island_edits (slot, state) values ('live', '{"objects": [{"type": "Bench"}, {"type": "pine_A"}, {"type": "oak_C_young"}, {"type": "Boulder"}, {"type": "beech_A"}, {"type": "beech_B"}, {"type": "birch_B"}]}');
  update island_edits set state = jsonb_set(state, '{objects}', (select jsonb_agg(o || '{"x": 0, "y": 200}') from jsonb_array_elements((state -> 'objects') || (select jsonb_agg('{"type": "pine_B"}'::jsonb) from generate_series(1, 30))) o)) where slot = 'live';
  assert (select array_agg(wood order by tree) from _island_trees() where tree < 5) = array['pine', 'oak', 'apple', 'oak', 'birch'], 'objects that are not trees do not count';

  -- an oak needs an axe and pays 8
  assert not chop_tree(me, k, 1);
  assert not exists (select from cut_trees);
  assert chop_tree(me, k, 0);
  assert my_log(me, k) = 'pine' and my_log(me, k2) is null;
  assert not chop_tree(me, k, 2), 'one log at a time';
  assert deliver(me, k) = 25;
  assert my_log(me, k) is null;
  assert buy_tool(me, k, 'axe') = 17;
  assert chop_tree(me, k, 1);
  assert deliver(me, k) = 25;
  assert chop_tree(me, k, 4);
  assert deliver(me, k) = 31;

  -- homes: new prices, and half of what was really paid comes back
  update players set coins = 5000, tools = '{axe,hammer}' where id = me;
  update village set wood = 1000, stone = 120 where id = 1;
  b := build(me, k, 'home', 300, 300, 0);
  begin perform buy_robot(me, k, 'lug'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Lug needs a home of level 3', said; end;
  perform buy_seeds(me, k, 'plot', 1); perform buy_seeds(me, k, 'carrot', 3); perform buy_seeds(me, k, 'grape', 1);
  g := garden_make(me, k, 330, 330, 0);
  begin perform garden_robot(me, k); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Pip needs a home of level 2', said; end;
  for i in 2..5 loop
    update buildings set done_at = now() where id = b.id;
    b := upgrade_home(me, k, b.id);
  end loop;
  assert b.level = 5 and b.paid = 2670 and (select wood from village where id = 1) = 1000 - 290 - 5;
  update players set coins = 1000 where id = me;
  assert buy_robot(me, k, 'lug') = 700;

  -- Pip sows from your seeds; fruit has its own part of the crate
  g := garden_plant(me, k, array[0], 'carrot');
  g := garden_plant(me, k, array[6], 'grape');
  g := garden_robot(me, k);
  assert g.seeds = '{"carrot": 2}' and my_shed(me, k) = '{}', 'the seeds move to the garden';
  assert buy_seeds(me, k, 'beet', 2) = '{}';
  assert (select seeds from gardens where owner = me) = '{"carrot": 2, "beet": 2}';
  g := garden_plant(me, k, array[1, 2], 'beet');
  assert g.seeds = '{"carrot": 2}';
  begin perform garden_plant(me, k, array[3], 'beet'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You have no seeds left. The greenhouse sells them.', said; end;
  update gardens set robot_at = robot_at - 86400000, beds = (select jsonb_agg(case when jsonb_typeof(v) = 'null' then v else v || jsonb_build_object('at', (v ->> 'at')::bigint - 86400000) end order by i) from jsonb_array_elements(beds) with ordinality e(v, i)) where owner = me;
  g := _my_garden(me, k);
  assert g.crate = '{"carrot": 3, "beet": 2, "grape": 6}' and g.seeds = '{}', g.crate::text;
  assert (select count(*) from jsonb_array_elements(g.beds) v where jsonb_typeof(v) <> 'null') = 1, 'only the grapes still grow';
  perform buy_seeds(me, k, 'tomato', 4);
  perform garden_remove(me, k);
  assert my_shed(me, k) = '{"tomato": 4}', 'unused seeds come back';

  update players set coins = 0 where id = me;
  assert remove_building(me, k, b.id) = 1335;
  assert not has_column_privilege('anon', 'public.players', 'log', 'SELECT');
end $$;
rollback;
