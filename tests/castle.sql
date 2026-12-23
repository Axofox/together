-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-mason'; k text := 'test-mason-secret'; pal text := 'test-pal'; r jsonb; t record; n int; s int; guard int;
begin
  perform join_island(me, k, 'Mason', 2::smallint, 8, 7); perform join_island(pal, 'test-pal-secret-1', 'Pal', 1::smallint, 8, 7);
  delete from castle_tasks; delete from castle_helpers; update castle set stage = 1; update players set coins = 100 where id = me;

  -- the draw: 10 to 35 tasks, together exactly what the stage needs, nothing smaller than one
  for s in 1..5 loop
    foreach n in array array[10, 22, 35] loop
      delete from castle_tasks; perform _castle_draw(s, n);
      assert (select count(*) from castle_tasks) = n, format('stage %s: %s tasks', s, n);
      assert not exists (select 1 from castle_needs() c where c.stage = s and c.need <> coalesce((select sum(need) from castle_tasks where item = c.item), 0)), format('stage %s adds up', s);
    end loop;
  end loop;
  assert (select sum(need) from castle_needs() where item = 'stone') = 450 and (select sum(need) from castle_needs() where item = 'wood') = 200;
  delete from castle_tasks; r := castle();
  assert (r ->> 'stage')::int = 1 and (r ->> 'count')::int between 10 and 35 and (r ->> 'done')::int = 0, r::text;
  assert jsonb_array_length(r -> 'tasks') = 3 and (select count(distinct x ->> 'item') from jsonb_array_elements(r -> 'tasks') x) = 3, 'three different things are open';
  assert (castle() ->> 'rev') = r ->> 'rev', 'asking again changes nothing';

  -- time is up: another task takes its place, what was brought stays
  delete from castle_tasks; insert into castle_tasks (stage, item, need, got, place, ends_at) values (1, 'egg', 5, 2, 1, now() - interval '1 minute'), (1, 'stone', 7, 0, 2, null), (1, 'omelette', 2, 0, 3, null), (1, 'egg', 4, 0, 4, null), (1, 'stone', 9, 0, 5, null);
  r := castle();
  assert not exists (select 1 from jsonb_array_elements(r -> 'tasks') x where (x ->> 'need')::int = 5), r::text;
  assert (select got = 2 and ends_at is null and place > 5 from castle_tasks where need = 5);
  assert r #> '{items,egg}' = '[2, 9]', r::text;

  -- tools: only up to the stage of today, once
  begin perform buy_castle_tool(me, k, 'trowel'); assert false; exception when raise_exception then assert sqlerrm like '%later stage%', sqlerrm; end;
  r := buy_castle_tool(me, k, 'shovel'); assert (r ->> 'coins')::int = 85, r::text;
  begin perform buy_castle_tool(me, k, 'shovel'); assert false; exception when raise_exception then assert sqlerrm like '%already%', sqlerrm; end;

  -- stones: into the bag, ten at most, no coins; then five at a time into the walls
  select * into t from castle_tasks where item = 'stone' and need = 7;
  begin perform castle_build(me, k, t.nr); assert false; exception when raise_exception then assert sqlerrm like '%no stones%', sqlerrm; end;
  r := break_castle_stone(me, k); assert (r ->> 'stones')::int = 1 and (r ->> 'coins')::int = 85, r::text;
  begin perform break_castle_stone(me, k); assert false; exception when raise_exception then assert sqlerrm like '%still whole%', sqlerrm; end;
  update players set stones = 10, stone_at = null where id = me;
  begin perform break_castle_stone(me, k); assert false; exception when raise_exception then assert sqlerrm like 'Ten stones%', sqlerrm; end;
  begin perform castle_give(me, k, t.nr, 5); assert false; exception when raise_exception then assert sqlerrm like '%built%', sqlerrm; end;
  r := castle_build(me, k, t.nr); assert (r ->> 'n')::int = 5 and (r ->> 'stones')::int = 5, r::text;
  begin perform castle_build(me, k, t.nr); assert false; exception when raise_exception then assert sqlerrm like 'One thing%', sqlerrm; end;
  update players set built_at = null where id = me; r := castle_build(me, k, t.nr); assert (r ->> 'n')::int = 2 and (r ->> 'stones')::int = 3, 'never more than is missing';
  begin perform castle_build(me, k, t.nr); assert false; exception when raise_exception then assert sqlerrm like '%over%', sqlerrm; end;
  assert (select stamina from players where id = me) = 100 - 3 * 4;
  begin perform castle_build(pal, 'test-pal-secret-1', (select nr from castle_tasks where item = 'stone' and need = 9)); assert false; exception when raise_exception then assert sqlerrm like '%need the tool%', sqlerrm; end;
  r := castle_stones_back(me, k); assert (r ->> 'stones')::int = 0 and (r ->> 'coins')::int = 91, r::text;

  -- bring things: from the bag, or coins instead
  update players set eggs = 3 where id = me; select * into t from castle_tasks where item = 'egg' and need = 4;
  r := castle_give(me, k, t.nr, 99); assert (r ->> 'n')::int = 3 and (r ->> 'eggs')::int = 0, r::text;
  begin perform castle_give(me, k, t.nr, 1); assert false; exception when raise_exception then assert sqlerrm like '%none%', sqlerrm; end;
  r := castle_give(me, k, t.nr, 99, true); assert (r ->> 'n')::int = 1 and (r ->> 'coins')::int = 85, r::text;
  r := castle_give(me, k, (select nr from castle_tasks where item = 'omelette'), 1); assert (r ->> 'coins')::int = 79, r::text;
  assert (select points from castle_helpers where player = me) = 12;
  begin perform castle_give(me, 'wrong', t.nr, 1); assert false; exception when raise_exception then assert sqlerrm like '%unknown%', sqlerrm; end;

  -- the cheapest go first; a special find counts as five shells; 20 coins are one point
  delete from castle_tasks; update castle set stage = 5;
  insert into castle_tasks (stage, item, need, place, ends_at) values (5, 'fish', 2, 1, now() + interval '1 hour'), (5, 'veg', 5, 2, now() + interval '1 hour'), (5, 'shell', 8, 3, now() + interval '1 hour'), (5, 'coins', 40, 4, now() + interval '1 hour'), (5, 'milk', 2, 5, now() + interval '1 hour'), (5, 'oil', 1, 6, now() + interval '1 hour');
  update players set fish = '[{"name":"pike","size":50},{"name":"perch","size":20},{"name":"trout","size":30}]', basket = '{"grape":3,"carrot":4}', finds = '{"cog":2}', shells = 9, goods = '{"milk":2,"wool":1}' where id = me;
  r := castle_give(me, k, (select nr from castle_tasks where item = 'fish'), 2); assert jsonb_array_length(r -> 'fish') = 1 and r #>> '{fish,0,name}' = 'pike', r::text;
  r := castle_give(me, k, (select nr from castle_tasks where item = 'veg'), 5); assert r -> 'basket' = '{"grape": 2}', r::text;
  r := castle_give(me, k, (select nr from castle_tasks where item = 'shell'), 1, false, 'cog'); assert (r ->> 'n')::int = 5 and r -> 'finds' = '{"cog": 1}', r::text;
  begin perform castle_give(me, k, (select nr from castle_tasks where item = 'shell'), 1, true); assert false; exception when raise_exception then assert sqlerrm like '%replace%', sqlerrm; end;
  r := castle_give(me, k, (select nr from castle_tasks where item = 'shell'), 9); assert (r ->> 'n')::int = 3 and (r ->> 'shells')::int = 6, r::text;
  n := (select points from castle_helpers where player = me); r := castle_give(me, k, (select nr from castle_tasks where item = 'coins'), 40);
  assert (select points from castle_helpers where player = me) = n + 2;
  r := castle_give(me, k, (select nr from castle_tasks where item = 'milk'), 2); assert r -> 'goods' = '{"wool": 1}', r::text;
  update players set tools = tools || 'oilcan'::text, built_at = null where id = me;
  perform castle_build(me, k, (select nr from castle_tasks where item = 'oil'));
  assert castle() ->> 'stage' = '6' and castle() -> 'tasks' = '[]', 'he is awake';
  r := castle(); assert r #>> '{helpers,0,name}' = 'Mason';

  -- shells: eight a tide, each once
  r := pick_shell(me, k, _tide(), 0); assert (r ->> 'shells')::int = 7 and r -> 'got' = '[0]', r::text;
  begin perform pick_shell(me, k, _tide(), 0); assert false; exception when raise_exception then assert sqlerrm like '%already%', sqlerrm; end;
  begin perform pick_shell(me, k, _tide(), 8); assert false; exception when raise_exception then assert sqlerrm like '%sea%', sqlerrm; end;
  begin perform pick_shell(me, k, _tide() - 1, 1); assert false; exception when raise_exception then assert sqlerrm like '%sea%', sqlerrm; end;
  n := (r ->> 'coins')::int; r := sell_shells(me, k); assert (r ->> 'coins')::int = n + 7 and (r ->> 'shells')::int = 0, r::text;

  -- the whole gate, from the first stone to the open eyes
  delete from castle_tasks; update castle set stage = 1; guard := 0;
  while (select stage from castle) < 6 loop
    perform _castle_work(); select * into t from castle_tasks where got < need and ends_at is not null order by nr limit 1;
    exit when t.nr is null; perform _castle_add(me, t.nr, t.need - t.got, 0); guard := guard + 1; assert guard < 200;
  end loop;
  assert guard between 50 and 175 and (select stage from castle) = 6, guard::text;
end $$;
set local role anon;
do $$ begin
  begin perform 1 from castle_tasks; assert false, 'anon reads the tasks table'; exception when insufficient_privilege then null; end;
  begin update castle set stage = 6; assert false, 'anon writes the castle'; exception when insufficient_privilege then null; end;
  begin perform _castle_add('x', 1, 1, 1); assert false, 'anon adds'; exception when insufficient_privilege then null; end;
  begin perform shells from players; assert false, 'anon reads shells'; exception when insufficient_privilege then null; end;
  assert castle() ->> 'stage' = '6';
end $$;
rollback;
