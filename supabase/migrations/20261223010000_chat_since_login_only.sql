-- Tina, 2026-12-22: no 30 days, only what was said since your last login. Replaces that rule in 20261222140000_chat_history.sql.
-- A message is kept only while somebody still needs it: until everyone who was here in the last 7 days has logged in again,
-- 7 days at most. Nothing runs in the background: old messages go when someone enters or writes.

-- Your next login shows what was said after this one. A reload within 30 minutes still counts as this login and shows it again.
create function island_private.tidy_chat() returns void
language sql security definer set search_path = '' as $$
  delete from island_private.chat where sent_at < greatest(now() - interval '7 days', (
    select min(case when l.this_login > now() - interval '30 minutes' then l.last_login else l.this_login end)
    from island_private.logins l where l.this_login > now() - interval '7 days'));
$$;
revoke all on function island_private.tidy_chat from public;

create or replace function public.save_chat(p_id text, p_secret text, p_text text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare message text := left(btrim(p_text), 300);
begin
  if coalesce(message, '') = '' then return false; end if;
  perform 1 from public.players p where p.id = p_id and p.secret = p_secret for update;
  if not found then return false; end if;
  -- at most 20 messages a minute from one player
  if (select count(*) from island_private.chat c where c.player_id = p_id and c.sent_at > now() - interval '1 minute') >= 20 then return false; end if;
  perform island_private.tidy_chat();
  insert into island_private.chat (player_id, body) values (p_id, message);
  return true;
end $$;

-- Called once when you enter the island. Opening the page again within 30 minutes counts as the same login,
-- so a reload keeps the history.
create or replace function public.chat_since_login(p_id text, p_secret text)
returns table (name text, body text, mine boolean, sent_at timestamptz)
language plpgsql security definer set search_path = '' as $$
declare since timestamptz;
begin
  if not exists (select from public.players p where p.id = p_id and p.secret = p_secret) then return; end if;
  insert into island_private.logins as l (player_id) values (p_id)
  on conflict (player_id) do update set
    last_login = case when l.this_login < now() - interval '30 minutes' then l.this_login else l.last_login end,
    this_login = case when l.this_login < now() - interval '30 minutes' then now() else l.this_login end
  returning l.last_login into since;
  perform island_private.tidy_chat();
  return query
    select r.name, r.body, r.mine, r.sent_at from (
      select c.id, p.name, c.body, c.player_id = p_id as mine, c.sent_at
      from island_private.chat c join public.players p on p.id = c.player_id
      where c.sent_at >= since
      order by c.id desc limit 150
    ) r order by r.id;
end $$;
