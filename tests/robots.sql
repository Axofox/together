-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-inventor'; k text := 'test-inventor-secret'; said text; wood0 int;
begin
  perform join_island(me, k, 'Ada', 2::smallint, 8, 7);
  update players set coins = 370 where id = me;
  insert into buildings (owner, kind, level, x, y) values (me, 'home', 3, 400, 400);
  select wood into wood0 from village where id = 1;
  assert my_robots(me, k) = '{}' and my_robots(me, 'wrong-secret-wrong') is null;

  -- one log without Lug
  update players set carrying = 'wood' where id = me;
  assert deliver(me, 'wrong-secret-wrong') is null;
  assert deliver(me, k) = 375;
  assert deliver(me, k) is null, 'five coins, once';
  assert (select wood from village where id = 1) = wood0 + 1;

  begin perform buy_robot(me, 'wrong-secret-wrong', 'glim'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  begin perform buy_robot(me, k, 'pip'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'The robot store does not sell that', said; end;
  assert buy_robot(me, k, 'lug') = 75;
  begin perform buy_robot(me, k, 'lug'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This robot already lives with you', said; end;
  assert buy_robot(me, k, 'glim') = 15;
  assert my_robots(me, k) = '{lug,glim}';
  update players set robots = '{}' where id = me;
  begin perform buy_robot(me, k, 'glim'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You need 60 coins', said; end;
  assert my_robots(me, k) = '{}' and (select coins from players where id = me) = 15, 'nothing taken when you cannot pay';

  -- Gust asks for a level 4 home and costs 400
  update players set coins = 410 where id = me;
  begin perform buy_robot(me, k, 'gust'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Gust needs a home of level 4', said; end;
  update buildings set level = 4 where owner = me;
  assert buy_robot(me, k, 'gust') = 10;
  assert my_robots(me, k) = '{gust}';
  update players set coins = 15 where id = me;

  -- two logs with Lug
  update players set robots = '{lug}', carrying = 'wood' where id = me;
  assert deliver(me, k) = 25;
  assert (select wood from village where id = 1) = wood0 + 3;
  assert not has_column_privilege('anon', 'public.players', 'robots', 'SELECT');

  -- a detached Lug carries nothing, and cannot be bought twice
  begin perform set_robot(me, 'wrong-secret-wrong', 'lug', false); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  begin perform set_robot(me, k, 'gust', false); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'That robot does not live with you', said; end;
  perform set_robot(me, k, 'lug', false);
  assert my_robots(me, k) = '{}' and my_parked(me, k) = '{lug}' and my_parked(me, 'wrong-secret-wrong') is null;
  begin perform buy_robot(me, k, 'lug'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This robot already lives with you', said; end;
  update players set carrying = 'wood', coins = 0 where id = me;
  assert deliver(me, k) = 5;
  perform set_robot(me, k, 'lug', true);
  assert my_robots(me, k) = '{lug}' and my_parked(me, k) = '{}';
  assert not has_column_privilege('anon', 'public.players', 'parked', 'SELECT');
end $$;
rollback;
