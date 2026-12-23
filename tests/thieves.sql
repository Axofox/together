-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-gardener'; k text := 'test-gardener-secret'; thief text := 'test-magpie'; k2 text := 'test-magpie-secret';
  g public.gardens; said text; last bigint; coins_before int;
begin
  perform join_island(me, k, 'Test Fern', 2::smallint, 8, 7);
  perform join_island(thief, k2, 'Test Magpie', 2::smallint, 8, 7);
  update village set wood = 100 where id = 1;
  update players set coins = 500 where id = me;
  perform buy_seeds(me, k, 'plot', 1);
  g := garden_make(me, k, 50, 50, 0);
  perform buy_seeds(me, k, 'carrot', 3); perform buy_seeds(me, k, 'strawberry', 2);
  g := garden_plant(me, k, array[0, 1, 2], 'carrot'); g := garden_plant(me, k, array[6, 7], 'strawberry');

  begin perform garden_steal(thief, k, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  begin perform garden_steal(thief, k2, gen_random_uuid(), 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This garden is gone', said; end;
  begin perform garden_steal(me, k, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This is your own garden', said; end;
  begin perform garden_steal(thief, k2, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Not ripe yet', said; end;
  begin perform garden_steal(thief, k2, g.id, 4); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Nothing grows here', said; end;
  begin perform garden_steal(thief, k2, g.id, 77); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Nothing grows here', said; end;
  assert not exists (select from garden_thefts(me, k)), 'nothing happened yet';

  -- an hour later
  update gardens set beds = (select jsonb_agg(case when jsonb_typeof(v) = 'null' then v else v || jsonb_build_object('at', (v ->> 'at')::bigint - 3600000) end order by i) from jsonb_array_elements(beds) with ordinality e(v, i)) where owner = me;
  g := garden_steal(thief, k2, g.id, 0);
  assert jsonb_typeof(g.beds -> 0) = 'null' and jsonb_typeof(g.beds -> 1) = 'object', 'one bed is empty, the next one untouched';
  g := garden_steal(thief, k2, g.id, 6);
  assert g.beds -> 6 ->> 'crop' = 'strawberry' and g.beds -> 6 ->> 'n' = '1', 'the plant stays';
  begin perform garden_steal(thief, k2, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Nothing grows here', said; end;
  assert my_basket(thief, k2) = '{"carrot": 1, "strawberry": 1}'::jsonb and my_basket(me, k) = '{}'::jsonb;

  -- part of a crop stays with the owner: 1 ripe bed of what is cheap, 2 from 10 coins, 3 from 20 coins
  assert (select jsonb_object_agg(crop, _beds_left(pay)) from crops()) = '{"carrot":1,"beet":1,"cabbage":1,"strawberry":1,"apple":1,"tomato":2,"corn":2,"grape":2,"pumpkin":3,"burger":3}'::jsonb;
  begin perform garden_steal(thief, k2, g.id, 7); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The last ripe bed of this stays with the owner', said; end;
  update gardens set beds = (select jsonb_agg(case when i <= 6 then jsonb_build_object('crop', 'pumpkin', 'n', 0, 'at', _now_ms() - case when i <= 4 then 3600000 else 0 end) else v end order by i) from jsonb_array_elements(beds) with ordinality e(v, i)) where owner = me;
  g := garden_steal(thief, k2, g.id, 0);
  begin perform garden_steal(thief, k2, g.id, 1); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The last 3 ripe beds of this stay with the owner', said; end;
  -- back to two carrots, as before
  update gardens set beds = (select jsonb_agg(case when i in (2, 3) then jsonb_build_object('crop', 'carrot', 'n', 0, 'at', _now_ms() - 3600000) when i <= 6 then 'null'::jsonb else v end order by i) from jsonb_array_elements(beds) with ordinality e(v, i)) where owner = me;
  update players set basket = '{"carrot": 1, "strawberry": 1}' where id = thief;
  delete from island_private.garden_thefts t where t.thief = 'test-magpie' and t.crop = 'pumpkin';

  -- the owner is told, nobody else, until it has been shown
  assert (select array_agg(t.name || ' ' || t.crop order by t.id) from garden_thefts(me, k) t) = array['Test Magpie carrot', 'Test Magpie strawberry'];
  assert not exists (select from garden_thefts(me, k2)) and not exists (select from garden_thefts(thief, k2));
  select min(t.id) into last from garden_thefts(me, k) t;
  assert (select array_agg(t.crop) from garden_thefts(me, k, last) t) = array['strawberry'], 'only what was shown is forgotten';
  perform garden_thefts(thief, k2, 9223372036854775807);
  assert (select count(*) from garden_thefts(me, k)) = 1, 'nobody else can clear your list';

  -- the robot was there first: what is in its crate is safe, and what it sowed again is not ripe
  insert into buildings (owner, kind, level, x, y) values (me, 'home', 2, 400, 400);
  g := garden_robot(me, k);
  begin perform garden_steal(thief, k2, g.id, 1); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Nothing grows here', said; end;
  g := garden_empty(me, k);
  assert my_basket(me, k) = '{"carrot": 2, "strawberry": 1}'::jsonb, my_basket(me, k)::text;

  assert not has_table_privilege('anon', 'island_private.garden_thefts', 'SELECT');
  assert has_function_privilege('anon', 'public.garden_steal(text,text,uuid,integer)', 'EXECUTE');
end $$;
rollback;
