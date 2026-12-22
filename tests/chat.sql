-- Run in an isolated database after migrations, as a role that can read island_private. Test data rolls back.
begin;
do $$
declare
  a text := 'test-chat-anna'; b text := 'test-chat-ben'; key text := 'test-chat-credential'; n int;
begin
  perform public.join_island(a, key, 'Anna', 1::smallint, 0, 0);
  perform public.join_island(b, key, 'Ben', 1::smallint, 0, 0);
  perform public.chat_since_login(a, key);
  assert not public.save_chat(b, 'someone-elses-secret', 'Hi'), 'a wrong secret must not write';
  assert not public.save_chat(b, key, '   ');
  -- Anna logged in two days ago. Ben wrote before and after that.
  update island_private.logins set this_login = now() - interval '2 days', last_login = now() - interval '5 days' where player_id = a;
  insert into island_private.chat (player_id, body, sent_at) values (b, 'too old', now() - interval '3 days'), (b, 'while you were away', now() - interval '1 day');
  assert public.save_chat(b, key, 'Anybody there?');
  assert (select array_agg(body) from public.chat_since_login(a, key)) = array['while you were away', 'Anybody there?'];
  assert (select count(*) from public.chat_since_login(a, key)) = 2, 'a reload keeps the history';
  assert (select bool_or(mine) from public.chat_since_login(a, key)) = false;
  assert (select count(*) from public.chat_since_login(a, 'someone-elses-secret')) = 0, 'a wrong secret must not read';
  for i in 1..30 loop perform public.save_chat(b, key, 'spam ' || i); end loop;
  select count(*) into n from island_private.chat where player_id = b and sent_at > now() - interval '1 minute';
  assert n = 20, 'at most 20 a minute';
  -- messages stay only while someone still needs them: Anna was here an hour ago, Ben has been away for five days
  delete from island_private.chat;
  update island_private.logins set this_login = now() - interval '1 hour', last_login = now() - interval '2 days' where player_id = a;
  insert into island_private.logins values (b, now() - interval '5 days', now() - interval '6 days');
  insert into island_private.chat (player_id, body, sent_at) values (a, 'ancient', now() - interval '8 days'), (a, 'for Ben', now() - interval '3 days');
  perform public.save_chat(a, key, 'new');
  assert (select array_agg(body order by id) from island_private.chat) = array['for Ben', 'new'], 'nothing is older than 7 days, Ben still needs the rest';
  assert (select array_agg(body) from public.chat_since_login(b, key)) = array['for Ben', 'new'];
  assert (select array_agg(body) from public.chat_since_login(b, key)) = array['for Ben', 'new'], 'a reload keeps the history';
  update island_private.logins set this_login = now() - interval '1 hour' where player_id = b;
  perform public.save_chat(a, key, 'after');
  assert (select array_agg(body order by id) from island_private.chat) = array['new', 'after'], 'everyone has seen it: gone';
  update island_private.logins set this_login = now() - interval '9 days', last_login = now() - interval '10 days' where player_id = b;
  update island_private.chat set sent_at = now() - interval '2 hours' where body = 'new';
  perform public.save_chat(a, key, 'later');
  assert not exists (select from island_private.chat where body = 'new'), 'someone away for over 7 days does not hold messages back';
  assert not has_function_privilege('anon', 'island_private.tidy_chat()', 'EXECUTE');
  assert not has_schema_privilege('anon', 'island_private', 'USAGE');
  assert has_function_privilege('anon', 'public.save_chat(text,text,text)', 'EXECUTE');
end $$;
rollback;
