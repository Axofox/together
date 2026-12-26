-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  me text := 'test-ann'; k text := 'test-ann-secret-1'; pal text := 'test-bob'; k2 text := 'test-bob-secret-1';
  g public.gardens; r jsonb; said text; l bigint; was bigint;
begin
  perform join_island(me, k, 'Test Ann', 2::smallint, 8, 7);
  perform join_island(pal, k2, 'Test Bob', 2::smallint, 8, 7);
  update village set wood = 100 where id = 1;
  update players set coins = 100 where id in (me, pal);

  -- watering
  perform buy_seeds(me, k, 'plot', 1); g := garden_make(me, k, 50, 50, 0);
  perform buy_seeds(me, k, 'carrot', 2); perform buy_seeds(me, k, 'strawberry', 1);
  g := garden_plant(me, k, array[0, 1], 'carrot'); g := garden_plant(me, k, array[6], 'strawberry');
  was := (g.beds -> 0 ->> 'at')::bigint;
  begin perform garden_water(pal, k, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  begin perform garden_water(me, k, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Only a friend can water your garden', said; end;
  begin perform garden_water(pal, k2, g.id, 4); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'Nothing grows here', said; end;
  g := garden_water(pal, k2, g.id, 0);
  assert was - (g.beds -> 0 ->> 'at')::bigint = 45000, 'a quarter of three minutes';
  begin perform garden_water(pal, k2, g.id, 0); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This bed has had its water', said; end;
  g := garden_water(pal, k2, g.id, 6);
  update gardens set beds = jsonb_set(beds, '{6,at}', '0') where id = g.id;
  begin perform garden_water(pal, k2, g.id, 6); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This is ripe already', said; end;
  g := garden_pick(me, k, 6); g := garden_water(pal, k2, g.id, 6);                        -- the next harvest can be watered again
  assert (select array_agg(h.name || ' ' || h.crop order by h.id) from garden_helpers(me, k) h) = array['Test Bob carrot', 'Test Bob strawberry', 'Test Bob strawberry'];
  assert not exists (select from garden_helpers(me, k2));
  assert not exists (select from garden_helpers(me, k, 9223372036854775807)), 'told once';

  -- hearts: three beds, both see the same
  assert my_friends(me, k) -> 'friends' = jsonb_build_array(jsonb_build_object('id', pal, 'name', 'Test Bob', 'points', 3, 'today', 3)), my_friends(me, k)::text;
  assert my_friends(pal, k2) #>> '{friends,0,points}' = '3';
  assert friend_deed(me, k, pal, 'flowers') #>> '{friends,0,points}' = '4';
  assert friend_deed(me, k, pal, 'game') #>> '{friends,0,points}' = '7';
  begin perform friend_deed(me, k, pal, 'million'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'There is no such thing to do together', said; end;
  begin perform wear_scarf(me, k, pal); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You need three hearts together first', said; end;

  -- letters
  begin perform send_letter(me, k, pal, 'Hi'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'There is no mailbox any more', said; end;
  insert into buildings (owner, kind, level, x, y) values (pal, 'home', 1, 400, 400);
  begin perform send_letter(me, k, pal, '   '); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'A letter has 1 to 240 letters', said; end;
  begin perform send_letter(pal, k2, pal, 'Me'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This is your own mailbox', said; end;
  begin perform send_letter(me, k, pal, 'Hi', '{"kind": "coins", "n": 21}'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'That does not fit into a letter', said; end;
  begin perform send_letter(me, k, pal, 'Hi', '{"kind": "coins", "n": -5}'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'That does not fit into a letter', said; end;
  begin perform send_letter(me, k, pal, 'Hi', '{"kind": "coins"}'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'That does not fit into a letter', said; end;
  begin perform send_letter(me, k, pal, 'Hi', '{"kind": "crop", "item": "carrot", "n": 2}'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You don''t have that many', said; end;
  update players set coins = 50, basket = '{"carrot": 2}', shells = '{"whelk": 2, "clam": 1}' where id = me;
  update players set coins = 10, basket = '{}', shells = '{}' where id = pal;
  begin perform send_letter(me, k, pal, 'Hi', '{"kind": "shell", "item": "clam", "n": 1}'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'You have no spare one of these', said; end;
  assert my_friends(me, k) #>> '{friends,0,points}' = '7', 'letters that did not go out count nothing';
  r := send_letter(me, k, pal, ' For you ', '{"kind": "coins", "n": 20}'); assert r ->> 'coins' = '30';
  r := send_letter(me, k, pal, 'Soup?', '{"kind": "crop", "item": "carrot", "n": 2}'); assert r -> 'basket' = '{}';
  r := send_letter(me, k, pal, 'From the beach', '{"kind": "shell", "item": "whelk", "n": 1}'); assert r #>> '{shells,whelk}' = '1';
  begin perform send_letter(me, k, pal, 'One more'); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said like 'Three of your letters%', said; end;
  assert my_friends(me, k) -> 'friends' -> 0 = jsonb_build_object('id', pal, 'name', 'Test Bob', 'points', 12, 'today', 12), 'twelve a day at most';

  r := my_letters(pal, k2); assert jsonb_array_length(r) = 3 and not r #> '{0}' ? 'body' and not r #> '{0}' ? 'gift', 'closed letters only say who wrote';
  assert my_letters(me, k) = '[]';
  begin perform my_letters(pal, k); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'unknown player', said; end;
  l := (r #>> '{0,id}')::bigint;
  begin perform open_letter(me, k, l); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This letter is open already', said; end;
  perform burn_letter(pal, k2, l); assert jsonb_array_length(my_letters(pal, k2)) = 3, 'a closed letter stays';
  r := open_letter(pal, k2, l); assert r #>> '{shells,whelk}' = '1' and r ->> 'body' = 'From the beach', r::text;
  begin perform open_letter(pal, k2, l); assert false; exception when raise_exception then get stacked diagnostics said = message_text; assert said = 'This letter is open already', said; end;
  r := open_letter(pal, k2, l - 1); assert r #>> '{basket,carrot}' = '2';
  r := open_letter(pal, k2, l - 2); assert r ->> 'coins' = '30' and r ->> 'body' = 'For you', r::text;
  perform burn_letter(pal, k2, l); assert jsonb_array_length(my_letters(pal, k2)) = 2;

  -- a new day counts again; three hearts: the scarf
  update island_private.friendships set day = day - 1, points = 34 where a = me and b = pal;
  assert friend_deed(pal, k2, me, 'flowers') -> 'friends' -> 0 = jsonb_build_object('id', me, 'name', 'Test Ann', 'points', 35, 'today', 1);
  assert wear_scarf(me, k, pal) ->> 'scarf' = pal; assert wear_scarf(me, k) ->> 'scarf' is null;
  update players set updated_at = now() - interval '1 hour' where id = me;
  assert friend_deed(pal, k2, me, 'game') #>> '{friends,0,points}' = '35', 'only with a friend who is here';

  assert not has_table_privilege('anon', 'island_private.letters', 'SELECT') and not has_table_privilege('anon', 'island_private.friendships', 'SELECT');
  assert not has_function_privilege('anon', 'public._befriend(text,text,integer)', 'EXECUTE');
  assert has_function_privilege('anon', 'public.send_letter(text,text,text,text,jsonb)', 'EXECUTE');
end $$;
rollback;
