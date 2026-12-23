-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-gardener'; k text := 'test-gardener-secret'; other text := 'test-neighbour'; k2 text := 'test-neighbour-secret';
  g public.gardens; said text;
begin
  perform join_island(me, k, 'Fern', 2::smallint, 8, 7);
  perform join_island(other, k2, 'Moss', 2::smallint, 8, 7);
  update players set orders_day = _order_day(), orders_done = '{0,1,2}' where id = me;      -- today's orders are done: the tavern buys everything
  update village set wood = 100 where id = 1;
  update players set coins = 500 where id in (me, other);

  begin perform garden_make(me, 'wrong-secret-wrong', 50, 50, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  begin perform garden_make(me, k, 50, 50, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Buy a garden plot at the greenhouse first', said; end;
  assert buy_seeds(me, k, 'plot', 1) = '{"plot": 1}'::jsonb;
  begin perform buy_seeds(me, k, 'plot', 1); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'One garden is enough for one gardener', said; end;
  g := garden_make(me, k, 50, 50, 0);
  assert my_shed(me, k) = '{}'::jsonb and my_shed(me, k2) is null, 'the plot is used up';
  assert (select coins from players where id = me) = 480 and (select wood from village where id = 1) = 95;
  begin perform garden_make(me, k, 90, 90, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You already have a garden', said; end;
  perform buy_seeds(other, k2, 'plot', 1);
  begin perform garden_make(other, k2, 55, 52, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Too close to another garden', said; end;
  begin perform build(other, k2, 'home', 55, 52, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Too close to a garden', said; end;

  assert my_shed(other, k2) = '{"plot": 1}'::jsonb, 'a refused place does not cost the plot';
  begin perform garden_plant(me, k, array[0], 'carrot'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You have no seeds left. The greenhouse sells them.', said; end;
  begin perform buy_seeds(me, k, 'carrot', -5); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The greenhouse does not sell that', said; end;
  begin perform buy_seeds(me, k, 'gold', 1); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The greenhouse does not sell that', said; end;
  begin perform buy_seeds(me, k, 'grape', 99); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You need 2970 coins', said; end;
  perform buy_seeds(me, k, 'carrot', 2); perform buy_seeds(me, k, 'strawberry', 1); perform buy_seeds(me, k, 'beet', 2);
  g := garden_plant(me, k, array[0, 1], 'carrot');
  g := garden_plant(me, k, array[6], 'strawberry');
  assert (select coins from players where id = me) = 464 and my_shed(me, k) = '{"beet": 2}'::jsonb, 'two carrots, one strawberry, two beets still in the shed';
  begin perform garden_plant(me, k, array[2], 'apple'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'That does not grow in this bed', said; end;
  begin perform garden_plant(me, k, array[3, 3], 'beet'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Something grows here already', said; end;
  assert my_shed(me, k) = '{"beet": 2}'::jsonb, 'nothing lost when sowing fails';
  begin perform garden_pick(me, k, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Not ripe yet', said; end;
  begin perform garden_pick(me, k, 5); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Nothing grows here', said; end;

  -- an hour later
  update gardens set beds = (select jsonb_agg(case when jsonb_typeof(v) = 'null' then v else v || jsonb_build_object('at', (v ->> 'at')::bigint - 3600000) end order by i) from jsonb_array_elements(beds) with ordinality e(v, i)) where owner = me;
  g := garden_pick(me, k, 0);
  assert jsonb_typeof(g.beds -> 0) = 'null', 'a vegetable is gone after picking';
  g := garden_pick(me, k, 6);
  assert g.beds -> 6 ->> 'crop' = 'strawberry' and g.beds -> 6 ->> 'n' = '1', 'fruit stays';
  assert my_basket(me, k) = '{"carrot": 1, "strawberry": 1}'::jsonb and my_basket(me, k2) is null;
  assert sell_harvest(me, k) = 471;
  assert my_basket(me, k) = '{}'::jsonb;
  assert sell_harvest(me, k) is null;

  -- the robot: works from the moment you buy it, stops when the crate is full
  insert into buildings (owner, kind, level, x, y) values (me, 'home', 2, 400, 400);
  perform buy_seeds(me, k, 'carrot', 30); update players set coins = coins + 30 where id = me;
  g := garden_plant(me, k, array[0, 2, 3, 4], 'carrot');
  g := garden_robot(me, k);
  assert (select coins from players where id = me) = 321;
  update gardens set robot_at = robot_at - 3600000, beds = (select jsonb_agg(case when jsonb_typeof(v) = 'null' then v else v || jsonb_build_object('at', (v ->> 'at')::bigint - 3600000) end order by i) from jsonb_array_elements(beds) with ordinality e(v, i)) where owner = me;
  g := garden_empty(me, k);
  assert _count(my_basket(me, k)) = 18 and g.crate = '{}'::jsonb and (g.beds -> 1 ->> 'crop') = 'carrot';
  begin perform garden_robot(me, k); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You already have a robot', said; end;
  assert garden_remove(me, k) = 321 + 85;
  assert not exists (select from gardens where owner = me);

  assert not has_function_privilege('anon', 'public._use_shed(text,text,integer)', 'EXECUTE');
  assert not has_function_privilege('anon', 'public._save_garden(public.gardens)', 'EXECUTE') and not has_function_privilege('anon', 'public._my_garden(text,text)', 'EXECUTE');
  assert not has_table_privilege('anon', 'public.gardens', 'UPDATE') and has_table_privilege('anon', 'public.gardens', 'SELECT');
  assert not has_column_privilege('anon', 'public.players', 'basket', 'SELECT') and not has_column_privilege('anon', 'public.players', 'shed', 'SELECT');
end $$;
rollback;
