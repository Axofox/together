-- Chat history: what was said on the island since your last login. Messages are deleted after 30 days.
-- Both tables are private; the game reaches them only through the two functions below, which check the player's secret.

create table island_private.chat (
  id bigint generated always as identity primary key,
  player_id text not null references public.players(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 300),
  sent_at timestamptz not null default now()
);
create index chat_sent_at on island_private.chat (sent_at);
create index chat_player on island_private.chat (player_id, sent_at);

create table island_private.logins (
  player_id text primary key references public.players(id) on delete cascade,
  this_login timestamptz not null default now(),
  last_login timestamptz not null default now()
);

alter table island_private.chat enable row level security;
alter table island_private.logins enable row level security;
revoke all on island_private.chat, island_private.logins from public, anon, authenticated;

create function public.save_chat(p_id text, p_secret text, p_text text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare message text := left(btrim(p_text), 300);
begin
  if coalesce(message, '') = '' then return false; end if;
  perform 1 from public.players p where p.id = p_id and p.secret = p_secret for update;
  if not found then return false; end if;
  -- at most 20 messages a minute from one player
  if (select count(*) from island_private.chat c where c.player_id = p_id and c.sent_at > now() - interval '1 minute') >= 20 then return false; end if;
  delete from island_private.chat c where c.sent_at < now() - interval '30 days';
  insert into island_private.chat (player_id, body) values (p_id, message);
  return true;
end $$;

-- Called once when you enter the island. Opening the page again within 30 minutes counts as the same login,
-- so a reload keeps the history.
create function public.chat_since_login(p_id text, p_secret text)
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
  return query
    select r.name, r.body, r.mine, r.sent_at from (
      select c.id, p.name, c.body, c.player_id = p_id as mine, c.sent_at
      from island_private.chat c join public.players p on p.id = c.player_id
      where c.sent_at >= greatest(since, now() - interval '30 days')
      order by c.id desc limit 150
    ) r order by r.id;
end $$;

revoke all on function public.save_chat, public.chat_since_login from public;
grant execute on function public.save_chat, public.chat_since_login to anon, authenticated;
